#!/usr/bin/env python3
"""E1 second layer: SemStamp watermarked generation + LSH detection smoke.

Qwen2.5-3B-Instruct (HF) + SemStamp official encoder (AbeHou/SemStamp-c4-sbert).
10 prompts, 8-candidate-equivalent best-of-n rejection sampling is NOT SemStamp's
mechanism: SemStamp samples one sentence and rejects until the LSH bin is in the
accept mask (MAX_TRIALS=100). Weakly reduced budget: 96 new tokens per document.
No human-null calibration; these z values are NOT FPR/TPR.
"""
from __future__ import annotations

import json
import os
import random
import re
import statistics
import sys
from pathlib import Path

import torch
from datasets import load_from_disk
from nltk.tokenize import sent_tokenize
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig, StoppingCriteriaList

ROOT = "/root/swan_pilot/SemStamp"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from sampling_utils import SentenceEndCriteria, extract_prompt_from_text, gen_sent  # noqa: E402
from sampling_lsh_utils import get_mask_from_seed, reject_close_generation  # noqa: E402
from sbert_lsh_model import SBERTLSHModel  # noqa: E402

QWEN = "/root/swan_pilot/models/qwen2.5-3b-instruct"
EMB = "/root/swan_pilot/models/semstamp-c4-sbert"
DATA = "/root/swan_pilot/pilot_generation/prompts"
OUT = "/root/swan_pilot/pilot_generation/l2/semstamp"
LSH_DIM = 3
LMBD = 0.25
MARGIN = 0.002
MAX_NEW_TOKENS = 96
MAX_TRIALS = 100
SEED = 20261029
N_DOCS = int(os.environ.get("L2_NDOCS", "10"))


def lsh_reject_completion_generic(prompt, model, tokenizer, gen_config, lsh_model,
                                  lsh_dim, lmbd=1.0, device="cuda", margin=0.002):
    """Faithful copy of sampling_lsh_utils.lsh_reject_completion with the
    `if "opt" in model.config._name_or_path` guard removed so a Qwen model can
    drive the same acceptance loop. Logic, masks, seeds and statistics unchanged."""
    sent_end_criteria = SentenceEndCriteria(tokenizer)
    lsh_seed = lsh_model.get_hash([prompt])[0]
    accept_mask = get_mask_from_seed(lsh_dim, lmbd, lsh_seed)

    text = prompt
    text_ids = tokenizer.encode(prompt, return_tensors="pt").to(device)
    prompt_length = len(text_ids[0])
    sent_end_criteria.update(text)

    stats = {"total_trials": 0, "success_trials": 0, "maxedout_trials": 0, "sentences": []}
    current_trials = 0
    while True:
        stopping_criteria = StoppingCriteriaList([sent_end_criteria])
        new_text, new_text_ids = gen_sent(model=model, tokenizer=tokenizer, text_ids=text_ids,
                                          gen_config=gen_config,
                                          stopping_criteria=stopping_criteria)
        if new_text == "":
            break
        stats["total_trials"] += 1
        current_trials += 1
        accepted_text, _ = reject_close_generation(lsh_model, [new_text], margin=margin, cutoff=None)
        if len(accepted_text) == 0 and current_trials < MAX_TRIALS:
            continue
        lsh_candidate = lsh_model.get_hash([new_text])[0]
        if lsh_candidate not in accept_mask:
            continue
        if current_trials >= MAX_TRIALS:
            stats["maxedout_trials"] += 1
        stats["sentences"].append({
            "sentence": new_text,
            "candidate_hash": int(lsh_candidate),
            "accepted_mask": bool(lsh_candidate in accept_mask),
            "trials": current_trials,
            "maxed_out": current_trials >= MAX_TRIALS,
        })
        current_trials = 0
        stats["success_trials"] += 1
        lsh_seed = lsh_candidate
        accept_mask = get_mask_from_seed(lsh_dim, lmbd, lsh_seed)
        text += new_text
        text_ids = new_text_ids
        sent_end_criteria.update(text)
        if (len(text_ids[0]) - prompt_length) >= gen_config.max_new_tokens - 1:
            break
    return text, stats


def strip_terminal(t):
    return re.sub(r"[.!?;:]+$", "", t.strip())


def merge_first(sents):
    if len(sents) < 2:
        return None
    return f"{strip_terminal(sents[0])}, " + " ".join(sents[1:])


def split_longest(sents):
    if not sents:
        return None
    i = max(range(len(sents)), key=lambda k: len(sents[k].split()))
    words = sents[i].split()
    if len(words) < 4:
        return None
    mid = len(words) // 2
    return " ".join(sents[:i] + [" ".join(words[:mid]) + ".", " ".join(words[mid:])] + sents[i + 1:])


def score_lsh(sents, lsh_model):
    """detect_lsh (official) plus the explicit hit count G."""
    n_sent = len(sents)
    if n_sent < 2:
        return {"n": n_sent, "n_test": 0, "hits": 0, "z": None}
    hits = 0
    seed = lsh_model.get_hash([sents[0]])[0]
    mask = get_mask_from_seed(LSH_DIM, LMBD, seed)
    for i in range(1, n_sent):
        cand = lsh_model.get_hash([sents[i]])[0]
        if cand in mask:
            hits += 1
        seed = cand
        mask = get_mask_from_seed(LSH_DIM, LMBD, seed)
    n_test = n_sent - 1
    z = (hits - LMBD * n_test) / (n_test * LMBD * (1 - LMBD)) ** 0.5
    return {"n": n_sent, "n_test": n_test, "hits": hits, "z": z}


def main():
    os.makedirs(OUT, exist_ok=True)
    device = "cuda"
    tokenizer = AutoTokenizer.from_pretrained(QWEN)
    model = AutoModelForCausalLM.from_pretrained(QWEN, torch_dtype=torch.float16).to(device).eval()
    gen_config = GenerationConfig(
        max_new_tokens=MAX_NEW_TOKENS, min_new_tokens=1, do_sample=True,
        temperature=0.7, top_k=0, repetition_penalty=1.05,
    )
    lsh_model = SBERTLSHModel(lsh_model_path=EMB, device=device, batch_size=1,
                              lsh_dim=LSH_DIM, sbert_type="base")

    ds = load_from_disk(DATA)
    docs = []
    for i in range(min(N_DOCS, len(ds))):
        out_path = Path(OUT) / f"{i}.json"
        source = ds[i]["text"]
        prompt = extract_prompt_from_text(source, 48)
        if out_path.exists():
            docs.append(json.load(open(out_path, encoding="utf-8")))
            continue
        text, stats = lsh_reject_completion_generic(
            prompt, model, tokenizer, gen_config, lsh_model,
            LSH_DIM, lmbd=LMBD, device=device, margin=MARGIN,
        )
        rec = {"index": i, "source_id": ds[i].get("source_id"), "prompt": prompt,
               "text": text, "stats": stats}
        json.dump(rec, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        docs.append(rec)
        print(f"[gen] {i}: {len(sent_tokenize(text))} sents, "
              f"{stats['success_trials']}/{stats['total_trials']} accepted", flush=True)

    rng = random.Random(SEED)
    rows = []
    for rec in docs:
        clean = sent_tokenize(rec["text"])
        reorder = list(clean)
        rng.shuffle(reorder)
        merged = merge_first(clean)
        split = split_longest(clean)
        conds = {
            "clean": clean,
            "reorder": reorder,
            "merge": sent_tokenize(merged) if merged else [],
            "split": sent_tokenize(split) if split else [],
        }
        for cond, sents in conds.items():
            if not sents:
                continue
            rows.append({"index": rec["index"], "condition": cond, **score_lsh(sents, lsh_model)})

    summary = {}
    for cond in ["clean", "reorder", "merge", "split"]:
        sel = [r for r in rows if r["condition"] == cond]
        valid = [r for r in sel if r["z"] is not None]
        summary[cond] = {
            "texts": len(sel),
            "valid_z": len(valid),
            "mean_n": statistics.mean(r["n"] for r in sel) if sel else None,
            "mean_hits": statistics.mean(r["hits"] for r in sel) if sel else None,
            "mean_z": statistics.mean(r["z"] for r in valid) if valid else None,
            "z_ge_2_33": sum(1 for r in valid if r["z"] >= 2.33),
        }
    # consistency of clean z with the official detect_lsh
    json.dump({"config": {"model": QWEN, "embedder": EMB, "lsh_dim": LSH_DIM, "lmbd": LMBD,
                          "margin": MARGIN, "max_new_tokens": MAX_NEW_TOKENS, "seed": SEED},
               "docs": docs, "rows": rows, "summary": summary},
              open(Path(OUT) / "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
