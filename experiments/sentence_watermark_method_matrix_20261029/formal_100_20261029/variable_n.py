#!/usr/bin/env python3
"""Variable-N formal scoring: natural document length + length-paired nulls.

Positives keep their full generated text (natural N). Each positive i is
paired with human document 100+i truncated to the same N, so a single 5%
quantile threshold still applies. See PROTOCOL_VARIABLE_N.md.

Usage: python variable_n.py <swordstamp|semstamp|samark|alimark>
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
from datasets import load_from_disk
from nltk.tokenize import sent_tokenize

METHOD = sys.argv[1] if len(sys.argv) > 1 else "swordstamp"
L3 = "/root/swan_pilot/pilot_generation/l3/formal"
OUTDIR = f"/root/swan_pilot/pilot_generation/l3/variable_n/{METHOD}"
DATA = "/root/swan_pilot/SAMark/data/c4-val-500"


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
        embedder = SentenceTransformer("/root/swan_pilot/models/all-mpnet-base-v2", device="cuda")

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
    os.makedirs(OUTDIR, exist_ok=True)
    score = build_scorer(METHOD)
    ds = load_from_disk(DATA)

    pos_rows, null_rows = [], []
    for i in range(100):
        doc = json.load(open(f"{L3}/{METHOD}/{i}.json", encoding="utf-8"))
        sents = sent_tokenize(doc["text"])
        n = len(sents)
        z = score(sents)
        if z is not None:
            pos_rows.append({"index": i, "n": n, "z": z})
        null_sents = sent_tokenize(ds[100 + i]["text"])[:n]
        zn = score(null_sents)
        if zn is not None:
            null_rows.append({"index": i, "n": len(null_sents), "z": zn})

    pos_z = np.array([r["z"] for r in pos_rows])
    null_z = np.array([r["z"] for r in null_rows])
    thr5 = float(np.quantile(null_z, 0.95, method="higher"))
    thr1 = float(np.quantile(null_z, 0.99, method="higher"))
    from sklearn.metrics import roc_auc_score
    labels = np.concatenate([np.ones(len(pos_z)), np.zeros(len(null_z))])
    auroc = float(roc_auc_score(labels, np.concatenate([pos_z, null_z])))
    ns = [r["n"] for r in pos_rows]

    summary = {
        "pos": len(pos_z), "null": len(null_z),
        "n_min": int(min(ns)), "n_median": float(np.median(ns)), "n_max": int(max(ns)),
        "mean_n": float(np.mean(ns)),
        "thr_5pct": thr5, "thr_1pct": thr1,
        "fpr_emp_5pct": float(np.mean(null_z > thr5)),
        "fpr_emp_1pct": float(np.mean(null_z > thr1)),
        "tpr_5pct": float(np.mean(pos_z > thr5)),
        "tpr_1pct": float(np.mean(pos_z > thr1)),
        "auroc": auroc,
        "degenerate_docs": int(sum(1 for r in pos_rows if r["n"] < 3)),
        "mean_pos": float(pos_z.mean()), "mean_null": float(null_z.mean()),
    }
    with open(f"{OUTDIR}/result.json", "w", encoding="utf-8") as f:
        json.dump({"method": METHOD, "rule": "variable-N (length-paired null)",
                   "pos_rows": pos_rows, "null_rows": null_rows, "summary": summary},
                  f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
