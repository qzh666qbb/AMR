#!/usr/bin/env python3
"""SemStamp 8-bit LSH diagnostic (same protocol as formal_100, lsh_dim=8).

Only the LSH dimensionality changes: 256 bins instead of 8. This tests whether
the low acceptance rate of the 3-bit run is a dimensionality/occupancy effect
(hash concentration on chat-model C4 continuations) or a real weakness.

pos = c4-val-500[0:100] watermarked; null = c4-val-500[100:200] human.
Documents standardised to the first 10 sentence units.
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

ROOT = "/root/swan_pilot/SemStamp"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

from sampling_utils import extract_prompt_from_text  # noqa: E402
from sampling_lsh_utils import get_mask_from_seed, reject_close_generation  # noqa: E402
from sbert_lsh_model import SBERTLSHModel  # noqa: E402
from gen_and_detect_v2 import encode_rendered, first_sentence_cont  # noqa: E402

QWEN = "/root/swan_pilot/models/qwen2.5-3b-instruct"
EMB = "/root/swan_pilot/models/semstamp-c4-sbert"
DATA = "/root/swan_pilot/SAMark/data/c4-val-500"
OUT = "/root/swan_pilot/pilot_generation/l3/formal/semstamp_8bit"
LSH_DIM = 8
LMBD = 0.25
MARGIN = 0.0
MAX_NEW_TOKENS = 60
DOC_BUDGET = 205
MAX_TRIALS = 200
BATCH = 64
UNIT_TRUNC = 10
N_POS = int(os.environ.get("F_POS", "100"))
NULL_START = int(os.environ.get("F_NULL_START", "100"))
N_NULL = int(os.environ.get("F_NULL", "100"))


def sample_sentences(model, tokenizer, text, device, n):
    ids = encode_rendered(tokenizer, text, device)
    out = model.generate(ids, attention_mask=torch.ones_like(ids), do_sample=True,
                         num_return_sequences=n, max_new_tokens=MAX_NEW_TOKENS,
                         temperature=0.7, top_k=0, repetition_penalty=1.05,
                         pad_token_id=tokenizer.pad_token_id)
    conts = [tokenizer.decode(seq[ids.size(1):], skip_special_tokens=True) for seq in out]
    return [c for c in (first_sentence_cont(x) for x in conts) if c.strip()]


def generate_doc(prompt, model, tokenizer, lsh_model, device):
    lsh_seed = lsh_model.get_hash([prompt])[0]
    accept_mask = get_mask_from_seed(LSH_DIM, LMBD, lsh_seed)
    text = prompt
    prompt_length = encode_rendered(tokenizer, prompt, device).size(1)
    stats = {"total_trials": 0, "success_trials": 0, "maxedout_trials": 0}
    current_trials = 0
    while True:
        cands = sample_sentences(model, tokenizer, text, device, BATCH)
        if not cands:
            break
        picked = None
        for cand in cands:
            stats["total_trials"] += 1
            current_trials += 1
            accepted, _ = reject_close_generation(lsh_model, [cand], margin=MARGIN, cutoff=None)
            if len(accepted) == 0 and current_trials < MAX_TRIALS:
                continue
            cand_hash = lsh_model.get_hash([cand])[0]
            if cand_hash not in accept_mask:
                continue
            picked = (cand, int(cand_hash))
            break
        if picked is None:
            if current_trials < MAX_TRIALS:
                continue
            stats["maxedout_trials"] += 1
            fallback = cands[0]
            picked = (fallback, int(lsh_model.get_hash([fallback])[0]))
        cand, cand_hash = picked
        stats["success_trials"] += 1
        current_trials = 0
        lsh_seed = cand_hash
        accept_mask = get_mask_from_seed(LSH_DIM, LMBD, lsh_seed)
        text += cand
        grown = encode_rendered(tokenizer, text, device).size(1)
        if (grown - prompt_length) >= DOC_BUDGET:
            break
    cut = max(text.rfind(c) for c in '.!?"')
    if cut > 0:
        text = text[:cut + 1]
    return text, stats


def score_lsh(sents, lsh_model):
    if len(sents) < 2:
        return None, None
    hits = 0
    seed = lsh_model.get_hash([sents[0]])[0]
    mask = get_mask_from_seed(LSH_DIM, LMBD, seed)
    for i in range(1, len(sents)):
        cand = lsh_model.get_hash([sents[i]])[0]
        if cand in mask:
            hits += 1
        seed = cand
        mask = get_mask_from_seed(LSH_DIM, LMBD, seed)
    n_test = len(sents) - 1
    z = (hits - LMBD * n_test) / (n_test * LMBD * (1 - LMBD)) ** 0.5
    return z, len(sents)


def main():
    os.makedirs(OUT, exist_ok=True)
    device = "cuda"
    tokenizer = AutoTokenizer.from_pretrained(QWEN)
    model = AutoModelForCausalLM.from_pretrained(QWEN, torch_dtype=torch.float16).to(device).eval()
    lsh_model = SBERTLSHModel(lsh_model_path=EMB, device=device, batch_size=1,
                              lsh_dim=LSH_DIM, sbert_type="base")
    ds = load_from_disk(DATA)

    pos = []
    for i in range(N_POS):
        p = Path(OUT) / f"{i}.json"
        if p.exists():
            pos.append(json.load(open(p, encoding="utf-8")))
            continue
        prompt = extract_prompt_from_text(ds[i]["text"], 48)
        text, stats = generate_doc(prompt, model, tokenizer, lsh_model, device)
        rec = {"index": i, "prompt": prompt, "text": text, "stats": stats}
        with open(p, "w", encoding="utf-8") as f:
            json.dump(rec, f, ensure_ascii=False, indent=2)
        pos.append(rec)
        print(f"[gen] {i}: {len(sent_tokenize(text))} sents, "
              f"{stats['success_trials']}/{stats['total_trials']} accepted, "
              f"maxed={stats['maxedout_trials']}", flush=True)

    null_rows = []
    for j in range(NULL_START, NULL_START + N_NULL):
        z, n = score_lsh(sent_tokenize(ds[j]["text"])[:UNIT_TRUNC], lsh_model)
        if z is not None:
            null_rows.append({"index": j, "n": n, "z": z})

    pos_rows = []
    for rec in pos:
        z, n = score_lsh(sent_tokenize(rec["text"])[:UNIT_TRUNC], lsh_model)
        if z is not None:
            pos_rows.append({"index": rec["index"], "n": n, "z": z,
                             "maxed_out": rec["stats"]["maxedout_trials"]})

    pos_z = np.array([r["z"] for r in pos_rows])
    null_z = np.array([r["z"] for r in null_rows])
    thr5 = float(np.quantile(null_z, 0.95, method="higher"))
    thr1 = float(np.quantile(null_z, 0.99, method="higher"))
    from sklearn.metrics import roc_auc_score
    labels = np.concatenate([np.ones(len(pos_z)), np.zeros(len(null_z))])
    auroc = float(roc_auc_score(labels, np.concatenate([pos_z, null_z])))

    trials = sum(d["stats"]["total_trials"] for d in pos)
    accepted = sum(d["stats"]["success_trials"] for d in pos)
    summary = {
        "lsh_dim": LSH_DIM,
        "pos": len(pos_z), "null": len(null_z),
        "mean_n_pos": float(np.mean([r["n"] for r in pos_rows])),
        "acceptance_rate": accepted / trials if trials else None,
        "maxed_out_units": int(sum(d["stats"]["maxedout_trials"] for d in pos)),
        "units_total": int(accepted),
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
                              "unit_trunc": UNIT_TRUNC, "lsh_dim": LSH_DIM,
                              "lmbd": LMBD, "batch": BATCH, "max_trials": MAX_TRIALS},
                   "pos_rows": pos_rows, "null_rows": null_rows, "summary": summary},
                  f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
