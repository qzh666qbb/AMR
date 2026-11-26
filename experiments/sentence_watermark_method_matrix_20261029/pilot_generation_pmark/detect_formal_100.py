#!/usr/bin/env python3
"""Formal 100-doc PMark detection with human-null calibration.

pos = generated docs 0-99 (l3/formal/pmark/gen); null = c4-val-500[100:200] human.
Documents standardised to the first 10 sentence units.
Threshold = 95th percentile of null z; TPR read only on positives.
Per-document detection results are cached for atomic resume.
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
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = "/root/swan_pilot/PMark"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

import types  # noqa: E402

_vllm_stub = types.ModuleType("vllm")
_vllm_stub.LLM = object
_vllm_stub.SamplingParams = object
sys.modules.setdefault("vllm", _vllm_stub)

from sentence_transformers import SentenceTransformer  # noqa: E402
import utils.detect as _ud  # noqa: E402
from utils.detect import detect_paragraph  # noqa: E402
from utils.rand import secret_mbit  # noqa: E402
from fast_gen_v2 import generate_next_sentences_hf as _fast_gen  # noqa: E402

_ud.generate_next_sentences_hf = _fast_gen

QWEN = "/root/swan_pilot/models/qwen2.5-3b-instruct"
EMB = "/root/swan_pilot/models/all-mpnet-base-v2"
DATA = "/root/swan_pilot/PMark/data/c4-val-500"
GEN = "/root/swan_pilot/pilot_generation/l3/formal/pmark/gen"
OUT = "/root/swan_pilot/pilot_generation/l3/formal/pmark/detect"
MSIG = 4
NUM_SAMPLES = 64
UNIT_TRUNC = 10
N_POS = int(os.environ.get("F_POS", "100"))
NULL_START = int(os.environ.get("F_NULL_START", "100"))
N_NULL = int(os.environ.get("F_NULL", "100"))


def main():
    os.makedirs(OUT, exist_ok=True)
    secret_mbit.set_signum(MSIG)
    tokenizer = AutoTokenizer.from_pretrained(QWEN)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(QWEN, torch_dtype=torch.float16).to("cuda").eval()
    embedder = SentenceTransformer(EMB, device="cuda")
    ds = load_from_disk(DATA)

    def detect(sents):
        res = detect_paragraph(
            sents, num_samples=NUM_SAMPLES, api_base=None, model_name=QWEN,
            llm=None, embedder=embedder, pivot="rand", median_method="torch",
            debug=False, dedup=False, msig=MSIG, model=model, tokenizer=tokenizer,
            soft_k=150, soft_delta=0.001, temperature=0.9, top_p=0.9,
            repetition_penalty=1.05,
        )
        return res["z_score"]

    def cached(path, sents):
        p = Path(path)
        if p.exists():
            return json.load(open(p, encoding="utf-8"))
        z = detect(sents) if len(sents) >= 2 else None
        rec = {"n": len(sents), "z": z}
        with open(p, "w", encoding="utf-8") as f:
            json.dump(rec, f)
        return rec

    pos_rows, null_rows = [], []
    for i in range(N_POS):
        p = Path(GEN) / f"{i}.json"
        if not p.exists():
            print(f"[skip] missing generated doc {i}", flush=True)
            continue
        log = json.load(open(p, encoding="utf-8"))
        text = (log["prompt"] + log["generated_text"]).strip()
        sents = sent_tokenize(text)[:UNIT_TRUNC]
        rec = cached(Path(OUT) / f"pos_{i}.json", sents)
        if rec["z"] is not None:
            pos_rows.append({"index": i, "n": rec["n"], "z": rec["z"]})
        print(f"[det] pos {i}: n={rec['n']} z={rec['z']}", flush=True)

    for j in range(NULL_START, NULL_START + N_NULL):
        sents = sent_tokenize(ds[j]["text"])[:UNIT_TRUNC]
        rec = cached(Path(OUT) / f"null_{j}.json", sents)
        if rec["z"] is not None:
            null_rows.append({"index": j, "n": rec["n"], "z": rec["z"]})
        print(f"[det] null {j}: n={rec['n']} z={rec['z']}", flush=True)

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
                              "unit_trunc": UNIT_TRUNC, "msig": MSIG,
                              "num_samples": NUM_SAMPLES},
                   "pos_rows": pos_rows, "null_rows": null_rows, "summary": summary},
                  f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
