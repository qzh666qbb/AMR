#!/usr/bin/env python3
"""PMark offline/prior contract pilot.

Uses PMark's prior median (zero) path: no continuation sampling, no generation.
This is not the online detector and produces no FPR/TPR.
"""
from __future__ import annotations

import json
import math
import os
import random
import re
import sys
from pathlib import Path

import torch
import torch.nn.functional as F
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer

PMARK_ROOT = os.environ.get("PMARK_ROOT", "/root/swan_pilot/PMark")
sys.path.insert(0, PMARK_ROOT)

from utils.rand import get_random_vectors, secret_mbit  # noqa: E402

MODEL_DIR = "/root/swan_pilot/models/minilm"
MSIG = 4
SOFT_K = 150
SOFT_DELTA = 0.001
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


def soft_counts(sentence, flags, embedder):
    emb = embedder.encode([sentence], convert_to_tensor=True).cpu()
    pivot = get_random_vectors(emb.shape[1], len(flags)).to(emb.device)
    cossim = F.cosine_similarity(emb[:, None, :], pivot[None, :, :], dim=-1)[0]
    out = []
    for bit, cs in zip(flags, cossim):
        if bit and cs >= 0 - SOFT_DELTA:
            out.append(1.0)
        elif (not bit) and cs <= 0 + SOFT_DELTA:
            out.append(1.0)
        else:
            out.append(math.exp(-SOFT_K * abs(float(cs))))
    return out


def detect(sents, embedder):
    if len(sents) < 2:
        return {"n_sent": len(sents), "n_tests": 0, "z": float("nan")}
    greens = []
    for i in range(1, len(sents)):
        flags = secret_mbit[i % len(secret_mbit)]
        greens.extend(soft_counts(sents[i], flags, embedder))
    n = len(greens)
    if n < 2:
        return {"n_sent": len(sents), "n_tests": n, "z": float("nan")}
    p_hat = sum(greens) / n
    z = (p_hat - 0.5) / math.sqrt(0.25 / n)
    return {"n_sent": len(sents), "n_tests": n, "z": float(z)}


def main():
    here = Path(__file__).resolve().parent
    os.chdir(here)  # utils.rand loads secret_mbit.json from cwd
    texts = json.load(open(here / "texts.json", encoding="utf-8"))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    embedder = SentenceTransformer(MODEL_DIR).to(device).eval()
    secret_mbit.set_signum(MSIG)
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
            rows.append({
                "source_id": item["source_id"],
                "word_count": item["word_count"],
                "condition": cond,
                **detect(sents, embedder),
            })

    out = here / "pilot/result.json"
    out.parent.mkdir(exist_ok=True)
    json.dump({
        "model": "sentence-transformers/all-MiniLM-L6-v2",
        "mode": "offline_prior_median",
        "msig": MSIG,
        "soft_k": SOFT_K,
        "soft_delta": SOFT_DELTA,
        "device": device,
        "rows": rows,
    }, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("wrote", out, "rows", len(rows))


if __name__ == "__main__":
    main()
