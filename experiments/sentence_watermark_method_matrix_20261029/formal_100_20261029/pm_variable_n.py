#!/usr/bin/env python3
"""PMark variable-N detection: full positives + length-paired human nulls.

Per-row cache for resume (PMark re-samples 64 candidates per sentence).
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
OUT = "/root/swan_pilot/pilot_generation/l3/variable_n/pmark"
MSIG = 4
NUM_SAMPLES = 64
N_DOCS = int(os.environ.get("VN_DOCS", "100"))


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

    def cached(name, sents):
        p = f"{OUT}/{name}.json"
        if os.path.exists(p):
            return json.load(open(p, encoding="utf-8"))["z"]
        z = detect(sents)
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"n": len(sents), "z": z}, f)
        return z

    pos_rows, null_rows = [], []
    for i in range(N_DOCS):
        log = json.load(open(f"{GEN}/{i}.json", encoding="utf-8"))
        sents = sent_tokenize((log["prompt"] + log["generated_text"]).strip())
        z = cached(f"pos_{i}", sents)
        if z is not None:
            pos_rows.append({"index": i, "n": len(sents), "z": z})
        null_sents = sent_tokenize(ds[100 + i]["text"])[:len(sents)]
        zn = cached(f"null_{i}", null_sents)
        if zn is not None:
            null_rows.append({"index": i, "n": len(null_sents), "z": zn})
        print(f"[vn] {i}: pos z={z} null z={zn}", flush=True)

    pos_z = np.array([r["z"] for r in pos_rows])
    null_z = np.array([r["z"] for r in null_rows])
    thr5 = float(np.quantile(null_z, 0.95, method="higher"))
    thr1 = float(np.quantile(null_z, 0.99, method="higher"))
    from sklearn.metrics import roc_auc_score
    labels = np.concatenate([np.ones(len(pos_z)), np.zeros(len(null_z))])
    auroc = float(roc_auc_score(labels, np.concatenate([pos_z, null_z])))
    ns = [r["n"] for r in pos_rows]

    summary = {
        "pos": len(pos_z), "null": len(null_z),
        "n_min": int(min(ns)), "n_median": float(np.median(ns)), "n_max": int(max(ns)),
        "mean_n": float(np.mean(ns)),
        "thr_5pct": thr5, "thr_1pct": thr1,
        "fpr_emp_5pct": float(np.mean(null_z > thr5)),
        "fpr_emp_1pct": float(np.mean(null_z > thr1)),
        "tpr_5pct": float(np.mean(pos_z > thr5)),
        "tpr_1pct": float(np.mean(pos_z > thr1)),
        "auroc": auroc,
        "degenerate_docs": int(sum(1 for r in pos_rows if r["n"] < 3)),
        "mean_pos": float(pos_z.mean()), "mean_null": float(null_z.mean()),
    }
    with open(f"{OUT}/result.json", "w", encoding="utf-8") as f:
        json.dump({"method": "pmark", "rule": "variable-N (length-paired null)",
                   "pos_rows": pos_rows, "null_rows": null_rows, "summary": summary},
                  f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
