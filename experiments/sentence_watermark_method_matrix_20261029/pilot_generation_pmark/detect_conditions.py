#!/usr/bin/env python3
"""E2 second layer: PMark online multi-bit detection on generated texts.

Generation itself is run with the official PMark/pmark.py --backend hf.
This script only applies the clean / reorder / merge / split interventions and
runs PMark's official detect_paragraph (HF backend, msig=4, online medians).
No human-null calibration; z is not FPR/TPR.
"""
from __future__ import annotations

import json
import os
import random
import re
import statistics
import sys
from pathlib import Path

import torch
from nltk.tokenize import sent_tokenize
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = "/root/swan_pilot/PMark"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

# utils/sample.py (imported by utils/detect.py) imports vLLM at module scope;
# vLLM is not installed. The stub is never exercised on the HF path (llm=None).
import types  # noqa: E402

_vllm_stub = types.ModuleType("vllm")
_vllm_stub.LLM = object
_vllm_stub.SamplingParams = object
sys.modules.setdefault("vllm", _vllm_stub)

from sentence_transformers import SentenceTransformer  # noqa: E402
import utils.detect as _ud  # noqa: E402
from utils.detect import detect_paragraph  # noqa: E402
from utils.rand import secret_mbit  # noqa: E402
from fast_gen import generate_next_sentences_hf as _fast_gen  # noqa: E402

_ud.generate_next_sentences_hf = _fast_gen

QWEN = "/root/swan_pilot/models/qwen2.5-3b-instruct"
EMB = "/root/swan_pilot/models/all-mpnet-base-v2"
GEN_DIR = "/root/swan_pilot/pilot_generation/l2/pmark/gen"
OUT = "/root/swan_pilot/pilot_generation/l2/pmark/detect"
MSIG = 4
NUM_SAMPLES = 8
SEED = 20261029


def strip_terminal(t):
    return re.sub(r"[.!?;:]+$", "", t.strip())


def merge_first(sents):
    if len(sents) < 2:
        return None
    return f"{strip_terminal(sents[0])}, " + " ".join(sents[1:])


def split_longest(sents):
    if not sents:
        return None
    i = max(range(len(sents)), key=lambda k: len(sents[k].split()))
    words = sents[i].split()
    if len(words) < 4:
        return None
    mid = len(words) // 2
    return " ".join(sents[:i] + [" ".join(words[:mid]) + ".", " ".join(words[mid:])] + sents[i + 1:])


def main():
    os.makedirs(OUT, exist_ok=True)
    secret_mbit.set_signum(MSIG)
    tokenizer = AutoTokenizer.from_pretrained(QWEN)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(QWEN, torch_dtype=torch.float16).to("cuda").eval()
    embedder = SentenceTransformer(EMB, device="cuda")

    docs = []
    for f in sorted(os.listdir(GEN_DIR)):
        stem, ext = os.path.splitext(f)
        if ext != ".json" or not stem.isdigit():
            continue
        log = json.load(open(os.path.join(GEN_DIR, f), encoding="utf-8"))
        docs.append({"index": int(stem), "text": (log["prompt"] + log["generated_text"]).strip()})
    docs.sort(key=lambda d: d["index"])

    rows = []
    for rec in docs:
        clean = sent_tokenize(rec["text"])
        reorder = list(clean)
        random.Random(SEED + rec["index"]).shuffle(reorder)
        merged = merge_first(clean)
        split = split_longest(clean)
        conds = {
            "clean": clean,
            "reorder": reorder,
            "merge": sent_tokenize(merged) if merged else [],
            "split": sent_tokenize(split) if split else [],
        }
        for cond, sents in conds.items():
            if len(sents) < 2:
                continue
            res = detect_paragraph(
                sents, num_samples=NUM_SAMPLES, api_base=None, model_name=QWEN,
                llm=None, embedder=embedder, pivot="rand", median_method="torch",
                debug=False, dedup=False, msig=MSIG, model=model, tokenizer=tokenizer,
                soft_k=150, soft_delta=0.001, temperature=0.9, top_p=0.9,
                repetition_penalty=1.05,
            )
            rows.append({"index": rec["index"], "condition": cond, "n": len(sents),
                         "z": res["z_score"], "is_watermarked": res["is_watermarked"],
                         "soft_sum": float(sum(res["within_greens"]))})
            print(f"[det] {rec['index']} {cond}: n={len(sents)} z={res['z_score']:.3f}", flush=True)

    summary = {}
    for cond in ["clean", "reorder", "merge", "split"]:
        sel = [r for r in rows if r["condition"] == cond]
        summary[cond] = {
            "texts": len(sel),
            "mean_n": statistics.mean(r["n"] for r in sel) if sel else None,
            "mean_z": statistics.mean(r["z"] for r in sel) if sel else None,
            "z_ge_2_33": sum(1 for r in sel if r["z"] >= 2.33),
        }
    json.dump({"config": {"model": QWEN, "embedder": EMB, "msig": MSIG,
                          "num_samples": NUM_SAMPLES, "median_method": "torch",
                          "pivot": "rand", "soft_k": 150, "soft_delta": 0.001},
               "rows": rows, "summary": summary},
              open(Path(OUT) / "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
