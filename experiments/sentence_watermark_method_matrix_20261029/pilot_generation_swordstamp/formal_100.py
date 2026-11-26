#!/usr/bin/env python3
"""Formal 100-doc SwordStamp run with human-null calibration (frozen protocol).

pos = c4-val-500[0:100] watermarked; null = c4-val-500[100:200] human.
Documents standardised to the first 10 sentence units.
Threshold = 95th percentile of null z; TPR read only on positives.

Docs 0-9 from the v2 run (identical generation config) are reused.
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
from transformers import GenerationConfig

ROOT = "/root/swan_pilot/SwordStamp"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

import gen_and_detect_v2 as v2  # noqa: E402
from config.schema import GenConfig, WatermarkConfig  # noqa: E402
from segmentation import Segmenter, segment  # noqa: E402
from watermarking.primitives import SBERTLSHModel, extract_prompt_from_text, hash_key  # noqa: E402
from watermarking.scoring import setup_score_factory  # noqa: E402

OUT = "/root/swan_pilot/pilot_generation/l3/formal/swordstamp"
DATA = v2.DATA
V2_DOCS = "/root/swan_pilot/pilot_generation/l2v2/swordstamp/docs.json"
UNIT_TRUNC = 10
N_POS = int(os.environ.get("F_POS", "100"))
NULL_START = int(os.environ.get("F_NULL_START", "100"))
N_NULL = int(os.environ.get("F_NULL", "100"))


def main():
    os.makedirs(OUT, exist_ok=True)
    device = "cuda"
    wm = WatermarkConfig(mode="lsh_fixed", sp_dim=v2.LSH_DIM, lmbd=v2.LMBD, margin=0.0,
                         secret_message=v2.SECRET, embedder=v2.EMB, hash_key=hash_key)
    gen = GenConfig(model=v2.QWEN, backend="hf", sampling_method="best-of-n",
                    num_candidates=v2.NUM_CANDIDATES, max_new_tokens=v2.MAX_NEW_TOKENS,
                    len_prompt=v2.LEN_PROMPT, chunk_tokens=v2.CHUNK_TOKENS,
                    temperature=0.7, top_p=0.95, top_k=0, rep_p=1.05)
    score_factory = setup_score_factory(wm, device, batch_size=v2.NUM_CANDIDATES)
    sampler = v2.ChatHFSampler(
        gen.model, num_candidates=v2.NUM_CANDIDATES, device=device, batch_size=32,
        dtype=torch.float16, chunk_tokens=v2.CHUNK_TOKENS,
        segmentation_type="sentence", segmentation_backend="nltk",
        segmenter=Segmenter("sentence", "nltk"),
    )
    ds = load_from_disk(DATA)

    reused = {}
    if os.path.exists(V2_DOCS):
        for doc in json.load(open(V2_DOCS, encoding="utf-8")):
            reused[doc["index"]] = doc

    pos = []
    pending = []
    for i in range(N_POS):
        p = Path(OUT) / f"{i}.json"
        if p.exists():
            pos.append(json.load(open(p, encoding="utf-8")))
        elif i in reused:
            rec = {"index": i, "prompt": reused[i]["prompt"], "text": reused[i]["text"],
                   "unit_count": reused[i]["unit_count"],
                   "accepted_count": reused[i]["accepted_count"],
                   "scores": reused[i]["scores"], "reused_from_v2": True}
            with open(p, "w", encoding="utf-8") as f:
                json.dump(rec, f, ensure_ascii=False, indent=2)
            pos.append(rec)
        else:
            pending.append(i)

    if pending:
        prompts = [extract_prompt_from_text(ds[i]["text"], v2.LEN_PROMPT) for i in pending]
        gen_config = GenerationConfig(
            max_new_tokens=v2.MAX_NEW_TOKENS, do_sample=True, temperature=0.7,
            top_k=0, top_p=0.95, repetition_penalty=1.05,
            pad_token_id=sampler.tokenizer.pad_token_id,
        )
        results = sampler.generate_batched_continuation(
            prompts, gen_config, score_factory(), selection_mode="best-of-n",
            margin=0.0, max_tokens=v2.MAX_NEW_TOKENS, progress=True,
        )
        for i, prompt, (text, info) in zip(pending, prompts, results):
            rec = {"index": i, "prompt": prompt, "text": text,
                   "unit_count": info["unit_count"], "accepted_count": info["accepted_count"]}
            with open(Path(OUT) / f"{i}.json", "w", encoding="utf-8") as f:
                json.dump(rec, f, ensure_ascii=False, indent=2)
            pos.append(rec)
            print(f"[gen] {i}: {info['accepted_count']}/{info['unit_count']} green, "
                  f"{len(sent_tokenize(text))} sents", flush=True)

    det_model = SBERTLSHModel(device, 32, v2.LSH_DIM, lsh_model_path=v2.EMB)

    def score_units(units):
        hits, n = v2.count_lsh_watermark_hits(units, det_model, v2.LMBD, v2.LSH_DIM,
                                              secret_message=v2.SECRET, key=hash_key)
        z = v2.compute_zscore(hits, n, v2.LMBD) if n else None
        return z, len(units)

    null_rows = []
    for j in range(NULL_START, NULL_START + N_NULL):
        units = segment(" ".join(sent_tokenize(ds[j]["text"])[:UNIT_TRUNC]),
                        type="sentence", backend="nltk")
        z, n = score_units(units)
        if z is not None:
            null_rows.append({"index": j, "n": n, "z": z})

    pos_rows = []
    for rec in pos:
        units = segment(rec["text"], type="sentence", backend="nltk")[:UNIT_TRUNC]
        z, n = score_units(units)
        if z is not None:
            pos_rows.append({"index": rec["index"], "n": n, "z": z})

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
                              "unit_trunc": UNIT_TRUNC, "num_candidates": v2.NUM_CANDIDATES,
                              "max_new_tokens": v2.MAX_NEW_TOKENS},
                   "pos_rows": pos_rows, "null_rows": null_rows, "summary": summary},
                  f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
