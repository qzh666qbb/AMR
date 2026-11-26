#!/usr/bin/env python3
"""AliMark contract pilot: block-bit extraction, RS search, and ABSA score."""
from __future__ import annotations

import json
import os
import random
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import torch
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer

ALIMARK_ROOT = os.environ.get("ALIMARK_ROOT", "/root/swan_pilot/AliMark")
sys.path.insert(0, ALIMARK_ROOT)

from watermark.adaptive_bit_sequence_alignment import AdaptiveBitSequenceAlignment  # noqa: E402
from watermark.restructurer import ReStructurer  # noqa: E402
from watermark.utils import Utils  # noqa: E402

MODEL_DIR = "/root/swan_pilot/models/minilm"
BLOCK = 4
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
    os.chdir(ALIMARK_ROOT)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    embedder = SentenceTransformer(MODEL_DIR, device=device).eval()

    args = SimpleNamespace(
        seed=SEED, watermark_block_size=BLOCK, watermark_embedding_dim=384,
        watermark_model="none", watermark_embedder=MODEL_DIR,
        watermark_num_next_sentence_candidates=1, min_new_sentences=1,
        device=device, watermark_rs_dropout=0.0,
    )
    utils = Utils(args)
    secret_bits = utils.secret_bit_sequence
    secret_vectors = utils._gen_secret_vectors().to(device=device, dtype=torch.float32)
    rs = ReStructurer()
    absa = AdaptiveBitSequenceAlignment(args)

    def bits(sents):
        emb = embedder.encode(sents, convert_to_tensor=True, show_progress_bar=False)
        emb = emb.to(device=secret_vectors.device, dtype=secret_vectors.dtype)
        dot = torch.matmul(emb, secret_vectors.T)
        return (dot > 0).int().tolist()

    def detect(sents):
        candidates = []
        if len(sents) > 1:
            candidates.extend(rs.gen_re_merge_candidates(sents))
        candidates.extend(rs.gen_re_split_candidates(sents))
        candidates.append(sents)
        unique, seen = [], set()
        for c in candidates:
            key = tuple(c)
            if key not in seen:
                seen.add(key)
                unique.append(c)
        sent_list = [s for s in dict.fromkeys(s for c in unique for s in c) if s.strip()]
        bit_map = dict(zip(sent_list, bits(sent_list)))
        best = -float("inf")
        for c in unique:
            seq = [bit_map[s] for s in c]
            score = absa.compute_score(
                seq, secret_bits, lower_ratio=0.5, upper_ratio=1.5,
                criterion="block_edit_distance",
            )
            best = max(best, score)
        return {"n_sent": len(sents), "n_candidates": len(unique), "score": float(best)}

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
            if not sents:
                continue
            rows.append({
                "source_id": item["source_id"],
                "word_count": item["word_count"],
                "condition": cond,
                **detect(sents),
            })

    out = here / "pilot/result.json"
    out.parent.mkdir(exist_ok=True)
    json.dump({
        "model": "sentence-transformers/all-MiniLM-L6-v2",
        "block_size": BLOCK,
        "device": device,
        "rows": rows,
    }, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("wrote", out, "rows", len(rows))


if __name__ == "__main__":
    main()
