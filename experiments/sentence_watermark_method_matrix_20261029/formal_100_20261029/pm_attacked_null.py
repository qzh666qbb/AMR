#!/usr/bin/env python3
"""PMark attacked-null / attacked-positive check (conditional FPR and TPR).

Applies reorder / merge-first / split-longest to PMark positives and human
nulls, then evaluates against the clean 5% threshold. Detection is expensive
(each sentence re-samples 64 candidates), so results are cached per
(condition, split, index) and the script is resume-safe.

Usage: python pm_attacked_null.py <n_docs> [conditions...]
"""
from __future__ import annotations

import json
import os
import random
import re
import sys

import numpy as np
import torch
from datasets import load_from_disk
from nltk.tokenize import sent_tokenize
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = "/root/swan_pilot/PMark"
sys.path.insert(0, ROOT)
sys.path.insert(0, "/root/swan_pilot/pilot_generation/l3/formal/pmark")
os.chdir(ROOT)

import types  # noqa: E402

stub = types.ModuleType("vllm")
stub.LLM = object
stub.SamplingParams = object
sys.modules.setdefault("vllm", stub)

from sentence_transformers import SentenceTransformer  # noqa: E402
import utils.detect as ud  # noqa: E402
from utils.rand import secret_mbit  # noqa: E402
import fast_gen_v2 as fg  # noqa: E402

QWEN = "/root/swan_pilot/models/qwen2.5-3b-instruct"
EMB = "/root/swan_pilot/models/all-mpnet-base-v2"
DATA = "/root/swan_pilot/PMark/data/c4-val-500"
GEN = "/root/swan_pilot/pilot_generation/l3/formal/pmark/gen"
RESULT = "/root/swan_pilot/pilot_generation/l3/formal/pmark/detect/result.json"
OUT = "/root/swan_pilot/pilot_generation/l3/formal/pmark/attacked_null"
MSIG = 4
NUM_SAMPLES = 64
UNIT_TRUNC = 10
SEED = 20261029

N_DOCS = int(sys.argv[1]) if len(sys.argv) > 1 else 100
CONDS = sys.argv[2:] if len(sys.argv) > 2 else ["reorder", "merge", "split"]


def strip_terminal(t):
    return re.sub(r"[.!?;:]+$", "", t.strip())


def merge_first(sents):
    if len(sents) < 2:
        return None
    return f"{strip_terminal(sents[0])}, " + " ".join(sents[1:])


def split_longest(sents):
    if len(sents) < 4:
        return None
    i = max(range(len(sents)), key=lambda k: len(sents[k].split()))
    words = sents[i].split()
    if len(words) < 4:
        return None
    mid = len(words) // 2
    return " ".join(sents[:i] + [" ".join(words[:mid]) + ".", " ".join(words[mid:])] + sents[i + 1:])


def apply_cond(sents, cond, idx):
    if cond == "clean":
        return sents
    if cond == "reorder":
        out = list(sents)
        random.Random(SEED + idx).shuffle(out)
        return out
    if cond == "merge":
        m = merge_first(sents)
        return sent_tokenize(m) if m else []
    if cond == "split":
        s = split_longest(sents)
        return sent_tokenize(s) if s else []
    raise SystemExit(cond)


def main():
    os.makedirs(OUT, exist_ok=True)
    secret_mbit.set_signum(MSIG)
    tokenizer = AutoTokenizer.from_pretrained(QWEN)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(QWEN, torch_dtype=torch.float16).to("cuda").eval()
    embedder = SentenceTransformer(EMB, device="cuda")
    ud.generate_next_sentences_hf = fg.generate_next_sentences_hf
    ds = load_from_disk(DATA)
    thr = json.load(open(RESULT, encoding="utf-8"))["summary"]["thr_5pct"]

    def detect(sents):
        if len(sents) < 2:
            return None
        res = ud.detect_paragraph(
            sents, num_samples=NUM_SAMPLES, api_base=None, model_name=QWEN, llm=None,
            embedder=embedder, pivot="rand", median_method="torch", debug=False,
            dedup=False, msig=MSIG, model=model, tokenizer=tokenizer,
            soft_k=150, soft_delta=0.001, temperature=0.9, top_p=0.9,
            repetition_penalty=1.05,
        )
        return res["z_score"]

    def cached(cond, split, idx, sents):
        p = f"{OUT}/{cond}_{split}_{idx}.json"
        if os.path.exists(p):
            return json.load(open(p, encoding="utf-8"))["z"]
        z = detect(sents)
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"n": len(sents), "z": z}, f)
        return z

    out = {"thr_5pct": thr, "n_docs": N_DOCS, "rows": {}}
    for cond in CONDS:
        pos_z, null_z = [], []
        for i in range(N_DOCS):
            log = json.load(open(f"{GEN}/{i}.json", encoding="utf-8"))
            sents = sent_tokenize((log["prompt"] + log["generated_text"]).strip())[:UNIT_TRUNC]
            z = cached(cond, "pos", i, apply_cond(sents, cond, i))
            if z is not None:
                pos_z.append(z)
            print(f"[{cond}] pos {i}: z={z}", flush=True)
        for j in range(100, 100 + N_DOCS):
            sents = sent_tokenize(ds[j]["text"])[:UNIT_TRUNC]
            z = cached(cond, "null", j, apply_cond(sents, cond, j))
            if z is not None:
                null_z.append(z)
            print(f"[{cond}] null {j}: z={z}", flush=True)
        pos_z, null_z = np.array(pos_z), np.array(null_z)
        out["rows"][cond] = {
            "n_pos": int(len(pos_z)), "n_null": int(len(null_z)),
            "tpr_vs_clean_thr": float(np.mean(pos_z > thr)),
            "fpr_vs_clean_thr": float(np.mean(null_z > thr)),
            "mean_pos": float(pos_z.mean()), "mean_null": float(null_z.mean()),
        }
        print(f"[{cond}] TPR={out['rows'][cond]['tpr_vs_clean_thr']:.3f} "
              f"FPR={out['rows'][cond]['fpr_vs_clean_thr']:.3f}", flush=True)
        with open(f"{OUT}/result.json", "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)

    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
