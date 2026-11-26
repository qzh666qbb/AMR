#!/usr/bin/env python3
"""PMark AUC=1.0 sanity check.

Checks whether the perfect separation is an artifact of the detector's
default-pass path: utils.detect.within_green_msig returns all-True soft counts
when `generate_next_sentences_hf` yields no samples after 3 retries. Here we
instrument that path and report, for 10 positives and 10 nulls:
  * how often candidate generation returns nothing (default-pass risk),
  * the mean soft count fraction (p_hat) and z.

If nulls show p_hat ~0.5 and no default-pass events, the separation is genuine.
"""
from __future__ import annotations

import json
import os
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
OUT = "/root/swan_pilot/pilot_generation/l3/formal/pmark/sanity.json"
MSIG = 4
NUM_SAMPLES = 64

EMPTY = {"count": 0, "calls": 0}


def counting_gen(model, tokenizer, prompt, num_sentences, **kw):
    out = fg.generate_next_sentences_hf(model, tokenizer, prompt, num_sentences, **kw)
    EMPTY["calls"] += 1
    if not out:
        EMPTY["count"] += 1
    return out


def main():
    secret_mbit.set_signum(MSIG)
    tokenizer = AutoTokenizer.from_pretrained(QWEN)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(QWEN, torch_dtype=torch.float16).to("cuda").eval()
    embedder = SentenceTransformer(EMB, device="cuda")
    ud.generate_next_sentences_hf = counting_gen
    ds = load_from_disk(DATA)

    def run(sents):
        EMPTY["count"] = 0
        EMPTY["calls"] = 0
        res = ud.detect_paragraph(
            sents, num_samples=NUM_SAMPLES, api_base=None, model_name=QWEN, llm=None,
            embedder=embedder, pivot="rand", median_method="torch", debug=False,
            dedup=False, msig=MSIG, model=model, tokenizer=tokenizer,
            soft_k=150, soft_delta=0.001, temperature=0.9, top_p=0.9,
            repetition_penalty=1.05,
        )
        wg = np.array(res["within_greens"], dtype=float)
        return {"z": res["z_score"], "p_hat": float(wg.mean()) if len(wg) else None,
                "n_soft": int(len(wg)), "empty_calls": EMPTY["count"],
                "gen_calls": EMPTY["calls"],
                "all_true": bool(len(wg) and np.all(wg == 1.0))}

    rows = {"pos": [], "null": []}
    for i in range(10):
        log = json.load(open(f"{GEN}/{i}.json", encoding="utf-8"))
        text = (log["prompt"] + log["generated_text"]).strip()
        rows["pos"].append({"index": i, **run(sent_tokenize(text)[:10])})
    for j in range(100, 110):
        rows["null"].append({"index": j,
                             **run(sent_tokenize(ds[j]["text"])[:10])})

    summary = {}
    for k in ["pos", "null"]:
        z = [r["z"] for r in rows[k]]
        summary[k] = {
            "mean_z": float(np.mean(z)), "min_z": float(np.min(z)), "max_z": float(np.max(z)),
            "mean_p_hat": float(np.mean([r["p_hat"] for r in rows[k]])),
            "default_pass_docs": int(sum(1 for r in rows[k] if r["all_true"])),
            "empty_generation_calls": int(sum(r["empty_calls"] for r in rows[k])),
            "generation_calls": int(sum(r["gen_calls"] for r in rows[k])),
        }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"rows": rows, "summary": summary}, f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
