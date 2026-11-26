#!/usr/bin/env python3
"""E1 second layer v2: normal-length C4 prompts, chat-templated continuation,
64-candidate/205-token paper budget, official c4-sbert encoder.

Fixes vs v1:
  * Qwen2.5-3B-Instruct is driven through its chat template with a strict
    "plain-text continuation" system prompt, which removes the Q&A/list style.
  * Source documents are C4 validation passages (normal length) instead of
    42-61 word SWAN prompts.
  * Paper-scale generation budget: 205 tokens per document (was 96).
No human-null calibration; z is not FPR/TPR.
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
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

ROOT = "/root/swan_pilot/SemStamp"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from sampling_utils import extract_prompt_from_text, gen_sent  # noqa: E402
from sampling_lsh_utils import get_mask_from_seed, reject_close_generation  # noqa: E402
from sbert_lsh_model import SBERTLSHModel  # noqa: E402

QWEN = "/root/swan_pilot/models/qwen2.5-3b-instruct"
EMB = "/root/swan_pilot/models/semstamp-c4-sbert"
DATA = "/root/swan_pilot/SAMark/data/c4-val-500"
OUT = "/root/swan_pilot/pilot_generation/l2v2/semstamp"
LSH_DIM = 3
LMBD = 0.25
MARGIN = 0.0            # official sampling default (--delta 0)
MAX_NEW_TOKENS = 60     # per sampling call: enough for one sentence
DOC_BUDGET = 205        # paper-scale continuation budget per document
MAX_TRIALS = 100
SEED = 20261029
N_DOCS = int(os.environ.get("L2_NDOCS", "10"))

SYSTEM = ("You are a plain-text continuation engine. Continue the user text in the "
          "same style and register. Output ONLY the continuation. Never ask questions, "
          "never answer questions, never use lists, headings, Q/A pairs, or meta-commentary.")


def render(tokenizer, text):
    msgs = [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": "Continue the following text seamlessly:\n\n" + text}]
    return tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


def first_sentence_cont(raw):
    """Cut the raw continuation at its first sentence boundary."""
    parts = sent_tokenize(raw.strip())
    if not parts:
        return ""
    s = parts[0].strip()
    if not s.endswith(('.', '?', '!', '"')):
        s += "."
    return " " + s


def encode_rendered(tokenizer, text, device):
    enc = tokenizer(render(tokenizer, text), return_tensors="pt", add_special_tokens=False)
    return enc["input_ids"].to(device)


def sample_sentences(model, tokenizer, text, device, n):
    """Draw n independent one-sentence continuations in a single batch."""
    ids = encode_rendered(tokenizer, text, device)
    out = model.generate(ids, attention_mask=torch.ones_like(ids), do_sample=True,
                         num_return_sequences=n, max_new_tokens=MAX_NEW_TOKENS,
                         temperature=0.7, top_k=0, repetition_penalty=1.05,
                         pad_token_id=tokenizer.pad_token_id)
    conts = [tokenizer.decode(seq[ids.size(1):], skip_special_tokens=True) for seq in out]
    return [c for c in (first_sentence_cont(x) for x in conts) if c.strip()]


def lsh_reject_completion_chat(prompt, model, tokenizer, lsh_model, lsh_dim, lmbd,
                               device, margin, batch=16):
    """SemStamp rejection sampling, batched for throughput.

    Each step draws `batch` independent sentences and takes the first whose LSH
    bin falls in the current accept mask. Statistically identical to the official
    one-at-a-time loop (same mask, same seed chain, same MAX_TRIALS budget).
    """
    lsh_seed = lsh_model.get_hash([prompt])[0]
    accept_mask = get_mask_from_seed(lsh_dim, lmbd, lsh_seed)
    text = prompt
    prompt_length = encode_rendered(tokenizer, prompt, device).size(1)

    stats = {"total_trials": 0, "success_trials": 0, "maxedout_trials": 0, "sentences": []}
    current_trials = 0
    while True:
        cands = sample_sentences(model, tokenizer, text, device, batch)
        if not cands:
            break
        picked = None
        for cand in cands:
            stats["total_trials"] += 1
            current_trials += 1
            accepted, _ = reject_close_generation(lsh_model, [cand], margin=margin, cutoff=None)
            if len(accepted) == 0 and current_trials < MAX_TRIALS:
                continue
            cand_hash = lsh_model.get_hash([cand])[0]
            if cand_hash not in accept_mask:
                continue
            picked = (cand, int(cand_hash), False)
            break
        if picked is None:
            if current_trials < MAX_TRIALS:
                continue
            # official fallback: after MAX_TRIALS, use the unfiltered continuation
            stats["maxedout_trials"] += 1
            fallback = cands[0]
            picked = (fallback, int(lsh_model.get_hash([fallback])[0]), True)
        cand, cand_hash, maxed = picked
        stats["sentences"].append({"sentence": cand, "candidate_hash": cand_hash,
                                   "trials": current_trials, "maxed_out": maxed})
        stats["success_trials"] += 1
        current_trials = 0
        lsh_seed = cand_hash
        accept_mask = get_mask_from_seed(lsh_dim, lmbd, lsh_seed)
        text += cand
        grown = encode_rendered(tokenizer, text, device).size(1)
        if (grown - prompt_length) >= DOC_BUDGET:
            break
    cut = max(text.rfind(c) for c in '.!?"')
    if cut > 0:
        text = text[:cut + 1]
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
    if len(sents) < 2:
        return {"n": len(sents), "n_test": 0, "hits": 0, "z": None}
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
    return {"n": len(sents), "n_test": n_test, "hits": hits, "z": z}


def main():
    os.makedirs(OUT, exist_ok=True)
    device = "cuda"
    tokenizer = AutoTokenizer.from_pretrained(QWEN)
    model = AutoModelForCausalLM.from_pretrained(QWEN, torch_dtype=torch.float16).to(device).eval()
    lsh_model = SBERTLSHModel(lsh_model_path=EMB, device=device, batch_size=1,
                              lsh_dim=LSH_DIM, sbert_type="base")

    ds = load_from_disk(DATA)
    docs = []
    for i in range(min(N_DOCS, len(ds))):
        out_path = Path(OUT) / f"{i}.json"
        if out_path.exists():
            docs.append(json.load(open(out_path, encoding="utf-8")))
            continue
        prompt = extract_prompt_from_text(ds[i]["text"], 48)
        text, stats = lsh_reject_completion_chat(prompt, model, tokenizer,
                                                 lsh_model, LSH_DIM, LMBD, device, MARGIN)
        rec = {"index": i, "prompt": prompt, "text": text, "stats": stats}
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
        conds = {"clean": clean, "reorder": reorder,
                 "merge": sent_tokenize(merged) if merged else [],
                 "split": sent_tokenize(split) if split else []}
        for cond, sents in conds.items():
            if not sents:
                continue
            rows.append({"index": rec["index"], "condition": cond, **score_lsh(sents, lsh_model)})

    summary = {}
    for cond in ["clean", "reorder", "merge", "split"]:
        sel = [r for r in rows if r["condition"] == cond]
        valid = [r for r in sel if r["z"] is not None]
        summary[cond] = {
            "texts": len(sel), "valid_z": len(valid),
            "mean_n": statistics.mean(r["n"] for r in sel) if sel else None,
            "mean_hits": statistics.mean(r["hits"] for r in sel) if sel else None,
            "mean_z": statistics.mean(r["z"] for r in valid) if valid else None,
            "z_ge_2_33": sum(1 for r in valid if r["z"] >= 2.33),
        }
    json.dump({"config": {"model": QWEN, "embedder": EMB, "data": DATA, "lsh_dim": LSH_DIM,
                          "lmbd": LMBD, "margin": MARGIN, "max_new_tokens": MAX_NEW_TOKENS,
                          "chat_template": True, "seed": SEED},
               "docs": docs, "rows": rows, "summary": summary},
              open(Path(OUT) / "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
