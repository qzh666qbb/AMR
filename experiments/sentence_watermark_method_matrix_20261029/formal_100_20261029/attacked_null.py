#!/usr/bin/env python3
"""Attacked-null / attacked-positive check (conditional FPR and TPR).

Applies the same four boundary interventions (clean / reorder / merge-first /
split-longest) to the 100 positives and 100 human nulls, and evaluates them
against the CLEAN 5% threshold from the formal run. This answers whether a
score drop on attacked positives is "watermark removal" or "threshold drift".

Usage: python attacked_null.py <swordstamp|semstamp|samark|alimark>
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
from datasets import load_from_disk
from nltk.tokenize import sent_tokenize

METHOD = sys.argv[1] if len(sys.argv) > 1 else "swordstamp"
L3 = "/root/swan_pilot/pilot_generation/l3/formal"
DATA = "/root/swan_pilot/SAMark/data/c4-val-500"
OUT = f"{L3}/{METHOD}/attacked_null.json"
UNIT_TRUNC = 10
SEED = 20261029


def strip_terminal(t):
    return re.sub(r"[.!?;:]+$", "", t.strip())


def merge_first(sents):
    if len(sents) < 2:
        return None
    return f"{strip_terminal(sents[0])}, " + " ".join(sents[1:])


def split_longest(sents):
    if len(sents) < 4:
        return None
    i = max(range(len(sents)), key=lambda k: len(sents[k].split()))
    words = sents[i].split()
    if len(words) < 4:
        return None
    mid = len(words) // 2
    return " ".join(sents[:i] + [" ".join(words[:mid]) + ".", " ".join(words[mid:])] + sents[i + 1:])


def conditions(text, rng):
    sents = sent_tokenize(text)[:UNIT_TRUNC]
    reorder = list(sents)
    rng.shuffle(reorder)
    merged = merge_first(sents)
    split = split_longest(sents)
    return {
        "clean": sents,
        "reorder": reorder,
        "merge": sent_tokenize(merged) if merged else [],
        "split": sent_tokenize(split) if split else [],
    }


def build_scorer(method):
    if method == "swordstamp":
        sys.path.insert(0, "/root/swan_pilot/SwordStamp")
        sys.path.insert(0, f"{L3}/swordstamp")
        os.chdir("/root/swan_pilot/SwordStamp")
        import gen_and_detect_v2 as v2
        from segmentation import segment
        from watermarking.primitives import SBERTLSHModel, hash_key
        model = SBERTLSHModel("cuda", 32, v2.LSH_DIM, lsh_model_path=v2.EMB)

        def score(sents):
            units = segment(" ".join(sents), type="sentence", backend="nltk")
            hits, n = v2.count_lsh_watermark_hits(units, model, v2.LMBD, v2.LSH_DIM,
                                                  secret_message=v2.SECRET, key=hash_key)
            return v2.compute_zscore(hits, n, v2.LMBD) if n else None
        return score

    if method == "semstamp":
        sys.path.insert(0, "/root/swan_pilot/SemStamp")
        sys.path.insert(0, f"{L3}/semstamp")
        os.chdir("/root/swan_pilot/SemStamp")
        from sampling_lsh_utils import get_mask_from_seed
        from sbert_lsh_model import SBERTLSHModel
        from formal_100 import LSH_DIM, LMBD
        EMB = "/root/swan_pilot/models/semstamp-c4-sbert"
        model = SBERTLSHModel(lsh_model_path=EMB, device="cuda", batch_size=1,
                              lsh_dim=LSH_DIM, sbert_type="base")

        def score(sents):
            if len(sents) < 2:
                return None
            hits = 0
            seed = model.get_hash([sents[0]])[0]
            mask = get_mask_from_seed(LSH_DIM, LMBD, seed)
            for i in range(1, len(sents)):
                cand = model.get_hash([sents[i]])[0]
                if cand in mask:
                    hits += 1
                seed = cand
                mask = get_mask_from_seed(LSH_DIM, LMBD, seed)
            n_test = len(sents) - 1
            return (hits - LMBD * n_test) / (n_test * LMBD * (1 - LMBD)) ** 0.5
        return score

    if method == "samark":
        sys.path.insert(0, "/root/swan_pilot/SAMark")
        sys.path.insert(0, f"{L3}/samark")
        os.chdir("/root/swan_pilot/SAMark")
        from samark_detect import detect_sentence_level
        from sentence_transformers import SentenceTransformer
        EMB = "/root/swan_pilot/models/all-mpnet-base-v2"
        embedder = SentenceTransformer(EMB, device="cuda")

        def score(sents):
            if len(sents) < 2:
                return None
            return detect_sentence_level(sents, embedder, 8, transform="tanh",
                                         transform_k=30.0)["z_score"]
        return score

    if method == "alimark":
        sys.path.insert(0, "/root/swan_pilot/AliMark")
        sys.path.insert(0, f"{L3}/alimark")
        os.chdir("/root/swan_pilot/AliMark")
        from types import SimpleNamespace
        import gen_and_detect_v2 as v2
        args = SimpleNamespace(
            seed=v2.SEED, watermark_block_size=v2.BLOCK, watermark_embedding_dim=v2.EMB_DIM,
            watermark_model=v2.QWEN, watermark_embedder=v2.EMB,
            watermark_num_next_sentence_candidates=v2.NUM_CANDIDATES,
            min_new_sentences=v2.TARGET_SENTS, device="cuda", watermark_rs_dropout=0.0,
        )
        ali = v2.HFAliMark(args)

        def score(sents):
            if not sents:
                return None
            res = ali.detect_watermark(
                " ".join(sents),
                rs_args={"rs_enable_merge": True, "rs_enable_split": True,
                         "rs_dropout": 0.0, "rs_multistep": False},
                absa_args={"absa_lower_ratio": 0.5, "absa_upper_ratio": 1.5,
                           "absa_criterion": "block_edit_distance"},
            )
            return res["score"]
        return score

    raise SystemExit(f"unknown method {method}")


def main():
    score = build_scorer(METHOD)
    thr = json.load(open(f"{L3}/{METHOD}/result.json", encoding="utf-8"))["summary"]["thr_5pct"]
    ds = load_from_disk(DATA)

    pos_docs = []
    for i in range(100):
        p = Path(f"{L3}/{METHOD}/{i}.json")
        if p.exists():
            pos_docs.append(json.load(open(p, encoding="utf-8")))
    null_docs = [{"index": j, "text": " ".join(sent_tokenize(ds[j]["text"])[:UNIT_TRUNC])}
                 for j in range(100, 200)]

    rows = {}
    for cond in ["clean", "reorder", "merge", "split"]:
        pos_rows, null_rows = [], []
        for doc in pos_docs:
            idx = doc.get("index", doc.get("doc_idx", 0))
            rng = random.Random(SEED + idx)
            conds = conditions(doc["text"], rng)
            s = score(conds[cond])
            if s is not None:
                pos_rows.append({"index": idx, "n": len(conds[cond]), "score": float(s)})
        for doc in null_docs:
            rng = random.Random(SEED + doc["index"])
            conds = conditions(doc["text"], rng)
            s = score(conds[cond])
            if s is not None:
                null_rows.append({"index": doc["index"], "n": len(conds[cond]), "score": float(s)})
        pos_scores = np.array([r["score"] for r in pos_rows])
        null_scores = np.array([r["score"] for r in null_rows])
        rows[cond] = {
            "n_pos": int(len(pos_scores)), "n_null": int(len(null_scores)),
            "tpr_vs_clean_thr": float(np.mean(pos_scores > thr)),
            "fpr_vs_clean_thr": float(np.mean(null_scores > thr)),
            "mean_pos": float(np.mean(pos_scores)),
            "mean_null": float(np.mean(null_scores)),
            "pos": pos_rows,
            "null": null_rows,
        }
        print(f"[{METHOD}] {cond}: TPR={rows[cond]['tpr_vs_clean_thr']:.3f} "
              f"FPR={rows[cond]['fpr_vs_clean_thr']:.3f} "
              f"pos={rows[cond]['mean_pos']:.2f} null={rows[cond]['mean_null']:.2f}", flush=True)

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"method": METHOD, "clean_thr_5pct": thr, "unit_trunc": UNIT_TRUNC,
                   "seed": SEED, "rows": rows}, f, ensure_ascii=False, indent=2)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
