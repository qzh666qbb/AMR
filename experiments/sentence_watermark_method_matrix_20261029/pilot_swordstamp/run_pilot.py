#!/usr/bin/env python3
"""SwordStamp contract pilot: unitization and fixed-key scoring.

This is a mechanics pilot, not a watermark detection experiment.
It does not generate watermarked text and produces no FPR/TPR.
"""
from __future__ import annotations

import json
import os
import random
import re
import sys
from pathlib import Path

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

SWORDSTAMP_ROOT = os.environ.get("SWORDSTAMP_ROOT", "/root/swan_pilot/SwordStamp")
sys.path.insert(0, SWORDSTAMP_ROOT)

from segmentation import Segmenter, segment  # noqa: E402
from watermarking.detect import count_lsh_watermark_hits, compute_zscore  # noqa: E402
from watermarking.primitives import SBERTLSHModel, hash_key  # noqa: E402

MODEL_DIR = "/root/swan_pilot/models/minilm"
LSH_DIM = 8
LMBD = 0.25
SECRET = "PILOT_SECRET_20261029"
SEED = 20261029


def strip_terminal(text: str) -> str:
    return re.sub(r"[.!?;:]+$", "", text.strip())


def merge_first_pair(units):
    if len(units) < 2:
        return None
    head = strip_terminal(units[0].display)
    tail = " ".join(u.display for u in units[1:])
    return f"{head}, {tail}"


def split_longest(units):
    if not units:
        return None
    idx = max(range(len(units)), key=lambda i: len(units[i].display.split()))
    words = units[idx].display.split()
    if len(words) < 4:
        return None
    mid = len(words) // 2
    head = " ".join(words[:mid])
    tail = " ".join(words[mid:])
    head = strip_terminal(head) + "."
    new_units = [u.display for u in units]
    new_units[idx] = f"{head} {tail}"
    return " ".join(new_units)


def score(units, lsh_model, fixed: bool):
    n_hits, n_test = count_lsh_watermark_hits(
        units, lsh_model, LMBD, LSH_DIM,
        secret_message=SECRET if fixed else None,
        key=hash_key,
    )
    z = compute_zscore(n_hits, n_test, LMBD) if n_test else float("nan")
    return {"n_units": len(units), "n_test": n_test, "n_hits": n_hits, "z": z}


def main():
    here = Path(__file__).resolve().parent
    texts = json.load(open(here / "texts.json", encoding="utf-8"))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    embedder = SentenceTransformer(MODEL_DIR).to(device).eval()
    lsh_model = SBERTLSHModel(
        device, batch_size=32, lsh_dim=LSH_DIM, lsh_model_path=MODEL_DIR,
    )
    semspan = Segmenter.from_sentence_transformer(
        "semspan", "nltk", embedder, "minilm-l6-v2", batch_size=32,
    )

    rng = random.Random(SEED)
    rows = []
    for item in texts:
        text = item["text"]
        sent_units = segment(text, type="sentence", backend="nltk")
        span_units = semspan.segment(text)

        conditions = {
            "clean_sentence": sent_units,
            "clean_semspan": span_units,
            "reorder_sentence": list(sent_units),
            "reorder_semspan": list(span_units),
        }
        rng.shuffle(conditions["reorder_sentence"])
        rng.shuffle(conditions["reorder_semspan"])

        merged_text = merge_first_pair(sent_units)
        split_text = split_longest(sent_units)
        if merged_text:
            conditions["merge_sentence"] = segment(merged_text, type="sentence", backend="nltk")
            conditions["merge_semspan"] = semspan.segment(merged_text)
        if split_text:
            conditions["split_sentence"] = segment(split_text, type="sentence", backend="nltk")
            conditions["split_semspan"] = semspan.segment(split_text)

        for cond, units in conditions.items():
            fixed = cond.startswith(("clean", "reorder", "merge", "split"))
            # Fixed-key detector for all conditions; context detector is added
            # only for clean/reorder to show the dependency contrast.
            fixed_score = score(units, lsh_model, fixed=True)
            context_score = score(units, lsh_model, fixed=False)
            rows.append({
                "source_id": item["source_id"],
                "word_count": item["word_count"],
                "condition": cond,
                "fixed": fixed_score,
                "context": context_score,
            })

    out = here / "pilot/result.json"
    out.parent.mkdir(exist_ok=True)
    json.dump({
        "model": "sentence-transformers/all-MiniLM-L6-v2",
        "lsh_dim": LSH_DIM,
        "lambda": LMBD,
        "fixed_secret": SECRET,
        "hash_key": hash_key,
        "seed": SEED,
        "device": device,
        "rows": rows,
    }, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("wrote", out, "rows", len(rows))


if __name__ == "__main__":
    main()
