#!/usr/bin/env python3
"""Formal 100-doc AliMark run with human-null calibration (frozen protocol).

pos = c4-val-500[0:100] watermarked; null = c4-val-500[100:200] human.
Documents standardised to the first 10 sentence units.
Threshold = 95th percentile of null ABSA scores; TPR read only on positives.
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
from types import SimpleNamespace

ROOT = "/root/swan_pilot/AliMark"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

import gen_and_detect_v2 as v2  # noqa: E402

OUT = "/root/swan_pilot/pilot_generation/l3/formal/alimark"
DATA = v2.DATA
UNIT_TRUNC = 10
N_POS = int(os.environ.get("F_POS", "100"))
NULL_START = int(os.environ.get("F_NULL_START", "100"))
N_NULL = int(os.environ.get("F_NULL", "100"))


def main():
    os.makedirs(OUT, exist_ok=True)
    args = SimpleNamespace(
        seed=v2.SEED, watermark_block_size=v2.BLOCK, watermark_embedding_dim=v2.EMB_DIM,
        watermark_model=v2.QWEN, watermark_embedder=v2.EMB,
        watermark_num_next_sentence_candidates=v2.NUM_CANDIDATES,
        min_new_sentences=v2.TARGET_SENTS, device="cuda", watermark_rs_dropout=0.0,
    )
    ali = v2.HFAliMark(args)
    ds = load_from_disk(DATA)

    pos = []
    for i in range(N_POS):
        p = Path(OUT) / f"{i}.json"
        if p.exists():
            pos.append(json.load(open(p, encoding="utf-8")))
            continue
        prompt = sent_tokenize(ds[i]["text"])[0]
        body = ali.generate_watermarked_text(prompt)
        text = (prompt + " " + body).strip()
        rec = {"index": i, "prompt": prompt, "text": text}
        with open(p, "w", encoding="utf-8") as f:
            json.dump(rec, f, ensure_ascii=False, indent=2)
        pos.append(rec)
        print(f"[gen] {i}: {len(sent_tokenize(text))} sents", flush=True)

    def detect(text):
        return ali.detect_watermark(
            text,
            rs_args={"rs_enable_merge": True, "rs_enable_split": True,
                     "rs_dropout": 0.0, "rs_multistep": False},
            absa_args={"absa_lower_ratio": 0.5, "absa_upper_ratio": 1.5,
                       "absa_criterion": "block_edit_distance"},
        )

    null_rows = []
    for j in range(NULL_START, NULL_START + N_NULL):
        sents = sent_tokenize(ds[j]["text"])[:UNIT_TRUNC]
        res = detect(" ".join(sents))
        null_rows.append({"index": j, "n": res["num_sentences_original"], "score": res["score"]})

    pos_rows = []
    for rec in pos:
        sents = sent_tokenize(rec["text"])[:UNIT_TRUNC]
        res = detect(" ".join(sents))
        pos_rows.append({"index": rec["index"], "n": res["num_sentences_original"],
                         "score": res["score"]})

    pos_s = np.array([r["score"] for r in pos_rows])
    null_s = np.array([r["score"] for r in null_rows])
    thr5 = float(np.quantile(null_s, 0.95, method="higher"))
    thr1 = float(np.quantile(null_s, 0.99, method="higher"))
    from sklearn.metrics import roc_auc_score
    labels = np.concatenate([np.ones(len(pos_s)), np.zeros(len(null_s))])
    auroc = float(roc_auc_score(labels, np.concatenate([pos_s, null_s])))

    summary = {
        "pos": len(pos_s), "null": len(null_s),
        "mean_n_pos": float(np.mean([r["n"] for r in pos_rows])),
        "mean_n_null": float(np.mean([r["n"] for r in null_rows])),
        "thr_5pct": thr5, "thr_1pct": thr1,
        "fpr_emp_5pct": float(np.mean(null_s > thr5)),
        "fpr_emp_1pct": float(np.mean(null_s > thr1)),
        "tpr_5pct": float(np.mean(pos_s > thr5)),
        "tpr_1pct": float(np.mean(pos_s > thr1)),
        "auroc": auroc,
        "degenerate_docs": int(sum(1 for r in pos_rows if r["n"] < 3)),
        "mean_score_pos": float(np.mean(pos_s)), "mean_score_null": float(np.mean(null_s)),
    }
    with open(Path(OUT) / "result.json", "w", encoding="utf-8") as f:
        json.dump({"config": {"data": DATA, "pos": [0, N_POS],
                              "null": [NULL_START, NULL_START + N_NULL],
                              "unit_trunc": UNIT_TRUNC, "block_size": v2.BLOCK,
                              "num_candidates": v2.NUM_CANDIDATES},
                   "pos_rows": pos_rows, "null_rows": null_rows, "summary": summary},
                  f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
