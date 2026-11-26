#!/usr/bin/env python3
"""SemStamp contract pilot: context-keyed LSH under unitization changes.

Mechanics only: no watermarked generation, no threshold calibration, no FPR/TPR.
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
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer

SEMSTAMP_ROOT = os.environ.get("SEMSTAMP_ROOT", "/root/swan_pilot/SemStamp")
sys.path.insert(0, SEMSTAMP_ROOT)

from sbert_lsh_model import SBERTLSHModel  # noqa: E402
from sampling_lsh_utils import get_mask_from_seed  # noqa: E402

MODEL_DIR = "/root/swan_pilot/models/minilm"
LSH_DIM = 3
LMBD = 0.25
SEED = 20261029


def strip_terminal(text: str) -> str:
    return re.sub(r"[.!?;:]+$", "", text.strip())


def merge_first_pair(sents):
    if len(sents) < 2:
        return None
    return f"{strip_terminal(sents[0])}, " + " ".join(sents[1:])


def split_longest(sents):
    if not sents:
        return None
    idx = max(range(len(sents)), key=lambda i: len(sents[i].split()))
    words = sents[idx].split()
    if len(words) < 4:
        return None
    mid = len(words) // 2
    return " ".join(sents[:idx] + [" ".join(words[:mid]) + ".", " ".join(words[mid:])] + sents[idx + 1:])


def detect(sents, lsh_model):
    if len(sents) < 2:
        return {"n": len(sents), "hits": 0, "z": float("nan")}
    n_sent = len(sents)
    seed = lsh_model.get_hash([sents[0]])[0]
    mask = get_mask_from_seed(LSH_DIM, LMBD, seed)
    hits = 0
    for i in range(1, n_sent):
        cand = lsh_model.get_hash([sents[i]])[0]
        if cand in mask:
            hits += 1
        seed = cand
        mask = get_mask_from_seed(LSH_DIM, LMBD, seed)
    n_test = n_sent - 1
    z = (hits - LMBD * n_test) / np.sqrt(n_test * LMBD * (1 - LMBD))
    return {"n": n_sent, "n_test": n_test, "hits": hits, "z": float(z)}


def main():
    here = Path(__file__).resolve().parent
    texts = json.load(open(here / "texts.json", encoding="utf-8"))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    embedder = SentenceTransformer(MODEL_DIR).to(device).eval()
    lsh_model = SBERTLSHModel(
        device, batch_size=32, lsh_dim=LSH_DIM, lsh_model_path=MODEL_DIR,
    )

    rng = random.Random(SEED)
    rows = []
    for item in texts:
        text = item["text"]
        clean = sent_tokenize(text)
        reorder = list(clean)
        rng.shuffle(reorder)
        merged = merge_first_pair(clean)
        split = split_longest(clean)
        conditions = {
            "clean": clean,
            "reorder": reorder,
            "merge": sent_tokenize(merged) if merged else [],
            "split": sent_tokenize(split) if split else [],
        }
        for cond, sents in conditions.items():
            rows.append({
                "source_id": item["source_id"],
                "word_count": item["word_count"],
                "condition": cond,
                **detect(sents, lsh_model),
            })

    out = here / "pilot/result.json"
    out.parent.mkdir(exist_ok=True)
    json.dump({
        "model": "sentence-transformers/all-MiniLM-L6-v2",
        "lsh_dim": LSH_DIM,
        "lambda": LMBD,
        "device": device,
        "rows": rows,
    }, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("wrote", out, "rows", len(rows))


if __name__ == "__main__":
    main()
