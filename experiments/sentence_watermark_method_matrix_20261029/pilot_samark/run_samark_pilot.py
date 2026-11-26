#!/usr/bin/env python3
"""SAMark contract pilot: self-anchored aggregation under unitization changes."""
from __future__ import annotations

import json
import os
import random
import re
import sys
from pathlib import Path

import torch
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer

SAMARK_ROOT = os.environ.get("SAMARK_ROOT", "/root/swan_pilot/SAMark")
sys.path.insert(0, SAMARK_ROOT)

from samark_detect import detect_sentence_level  # noqa: E402

MODEL_DIR = "/root/swan_pilot/models/minilm"
MSIG = 8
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


def main():
    here = Path(__file__).resolve().parent
    texts = json.load(open(here / "texts.json", encoding="utf-8"))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    embedder = SentenceTransformer(MODEL_DIR).to(device).eval()
    rng = random.Random(SEED)

    rows = []
    for item in texts:
        clean = sent_tokenize(item["text"])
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
            res = detect_sentence_level(
                sents, embedder, msig=MSIG, transform="tanh", transform_k=30.0,
            )
            rows.append({
                "source_id": item["source_id"],
                "word_count": item["word_count"],
                "condition": cond,
                "n": len(sents),
                "z": res["z_score"],
                "mean_score": res["mean_score"],
                "flags": res["guessed_flags"],
                "aligned_channels": res["aligned_channels"],
            })

    out = here / "pilot/result.json"
    out.parent.mkdir(exist_ok=True)
    json.dump({
        "model": "sentence-transformers/all-MiniLM-L6-v2",
        "msig": MSIG,
        "transform": "tanh",
        "device": device,
        "rows": rows,
    }, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("wrote", out, "rows", len(rows))


if __name__ == "__main__":
    main()
