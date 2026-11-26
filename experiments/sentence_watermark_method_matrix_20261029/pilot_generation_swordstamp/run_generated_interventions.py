#!/usr/bin/env python3
"""E4 second layer: fixed-key detection on generated SwordStamp texts.

Requires a generated HF dataset with a 'text' column. Reports z for clean,
reorder, merge, split. No null calibration; these are not TPR/FPR.
"""
from __future__ import annotations

import json
import os
import random
import re
import sys
from pathlib import Path

import torch
from datasets import load_from_disk
from sentence_transformers import SentenceTransformer

ROOT = os.environ.get("SWORDSTAMP_ROOT", "/root/swan_pilot/SwordStamp")
sys.path.insert(0, ROOT)
from segmentation import segment  # noqa: E402
from watermarking.detect import count_lsh_watermark_hits, compute_zscore  # noqa: E402
from watermarking.primitives import SBERTLSHModel, hash_key  # noqa: E402

EMB = "/root/swan_pilot/models/bge-base-en-v1.5"
DATA = "/root/swan_pilot/pilot_generation/out_smoke"
LSH_DIM = 3
LMBD = 0.25
SECRET = "The magic words are squeamish ossifrage."
SEED = 20261029


def strip_terminal(text):
    return re.sub(r"[.!?;:]+$", "", text.strip())


def merge_first(units):
    if len(units) < 2:
        return None
    return f"{strip_terminal(units[0].display)}, " + " ".join(u.display for u in units[1:])


def split_longest(units):
    if not units:
        return None
    i = max(range(len(units)), key=lambda k: len(units[k].display.split()))
    words = units[i].display.split()
    if len(words) < 4:
        return None
    mid = len(words) // 2
    return " ".join(u.display for u in units[:i]) + " " + " ".join(words[:mid]) + ". " + " ".join(words[mid:]) + " " + " ".join(u.display for u in units[i + 1:])


def score(units, model):
    hits, n = count_lsh_watermark_hits(units, model, LMBD, LSH_DIM, secret_message=SECRET, key=hash_key)
    z = compute_zscore(hits, n, LMBD) if n else float("nan")
    return {"n": len(units), "n_test": n, "hits": hits, "z": z}


def main():
    here = Path(__file__).resolve().parent
    ds = load_from_disk(DATA)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = SBERTLSHModel(device, 32, LSH_DIM, lsh_model_path=EMB)
    rng = random.Random(SEED)
    rows = []
    for i, text in enumerate(ds["text"]):
        clean = segment(text, type="sentence", backend="nltk")
        reorder = list(clean)
        rng.shuffle(reorder)
        merged = merge_first(clean)
        split = split_longest(clean)
        conds = {
            "clean": clean,
            "reorder": reorder,
            "merge": segment(merged, type="sentence", backend="nltk") if merged else [],
            "split": segment(split, type="sentence", backend="nltk") if split else [],
        }
        for c, units in conds.items():
            if not units:
                continue
            rows.append({"index": i, "condition": c, **score(units, model)})
    out = here / "generated_result.json"
    json.dump({"data": DATA, "embedder": EMB, "secret": SECRET, "rows": rows}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("wrote", out, "rows", len(rows))


if __name__ == "__main__":
    main()
