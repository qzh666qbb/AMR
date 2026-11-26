#!/usr/bin/env python3
"""Formal 100-doc SAMark run with human-null calibration (frozen protocol).

pos = c4-val-500[0:100] watermarked; null = c4-val-500[100:200] human.
Documents standardised to the first 10 sentence units.
Threshold = 95th percentile of null scores; TPR read only on positives.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import torch
from datasets import load_from_disk
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer

ROOT = "/root/swan_pilot/SAMark"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

import gen_and_detect_v2 as v2  # noqa: E402
from samark_detect import detect_sentence_level  # noqa: E402
from transformers import AutoModelForCausalLM, AutoTokenizer  # noqa: E402

OUT = "/root/swan_pilot/pilot_generation/l3/formal/samark"
DATA = v2.DATA
MSIG = 8
UNIT_TRUNC = 10
N_POS = int(os.environ.get("F_POS", "100"))
NULL_START = int(os.environ.get("F_NULL_START", "100"))
N_NULL = int(os.environ.get("F_NULL", "100"))


def main():
    os.makedirs(OUT, exist_ok=True)
    tokenizer = AutoTokenizer.from_pretrained(v2.QWEN)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(v2.QWEN, torch_dtype=torch.float16).to("cuda").eval()
    embedder = SentenceTransformer(v2.EMB, device="cuda")
    ds = load_from_disk(DATA)

    pos = []
    for i in range(N_POS):
        p = Path(OUT) / f"{i}.json"
        if p.exists():
            pos.append(json.load(open(p, encoding="utf-8")))
            continue
        rec = v2.generate_document(model, tokenizer, embedder, ds[i]["text"], i, 42)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(rec, f, ensure_ascii=False, indent=2)
        pos.append(rec)
        print(f"[gen] {i}: {len(sent_tokenize(rec['text']))} sents", flush=True)

    null_rows = []
    for j in range(NULL_START, NULL_START + N_NULL):
        sents = sent_tokenize(ds[j]["text"])[:UNIT_TRUNC]
        res = detect_sentence_level(sents, embedder, MSIG, transform="tanh", transform_k=30.0)
        null_rows.append({"index": j, "n": len(sents), "z": res["z_score"]})

    pos_rows = []
    for rec in pos:
        sents = sent_tokenize(rec["text"])[:UNIT_TRUNC]
        res = detect_sentence_level(sents, embedder, MSIG, transform="tanh", transform_k=30.0)
        pos_rows.append({"index": rec["doc_idx"], "n": len(sents), "z": res["z_score"]})

    pos_z = np.array([r["z"] for r in pos_rows])
    null_z = np.array([r["z"] for r in null_rows])
    thr5 = float(np.quantile(null_z, 0.95, method="higher"))
    thr1 = float(np.quantile(null_z, 0.99, method="higher"))
    from sklearn.metrics import roc_auc_score
    labels = np.concatenate([np.ones(len(pos_z)), np.zeros(len(null_z))])
    auroc = float(roc_auc_score(labels, np.concatenate([pos_z, null_z])))

    summary = {
        "pos": len(pos_z), "null": len(null_z),
        "mean_n_pos": float(np.mean([r["n"] for r in pos_rows])),
        "mean_n_null": float(np.mean([r["n"] for r in null_rows])),
        "thr_5pct": thr5, "thr_1pct": thr1,
        "fpr_emp_5pct": float(np.mean(null_z > thr5)),
        "fpr_emp_1pct": float(np.mean(null_z > thr1)),
        "tpr_5pct": float(np.mean(pos_z > thr5)),
        "tpr_1pct": float(np.mean(pos_z > thr1)),
        "auroc": auroc,
        "degenerate_docs": int(sum(1 for r in pos_rows if r["n"] < 3)),
        "mean_z_pos": float(np.mean(pos_z)), "mean_z_null": float(np.mean(null_z)),
    }
    with open(Path(OUT) / "result.json", "w", encoding="utf-8") as f:
        json.dump({"config": {"data": DATA, "pos": [0, N_POS],
                              "null": [NULL_START, NULL_START + N_NULL],
                              "unit_trunc": UNIT_TRUNC, "msig": MSIG},
                   "pos_rows": pos_rows, "null_rows": null_rows, "summary": summary},
                  f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
