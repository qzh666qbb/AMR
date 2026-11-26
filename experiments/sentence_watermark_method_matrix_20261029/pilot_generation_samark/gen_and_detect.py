#!/usr/bin/env python3
"""E3 second layer: SAMark watermarked generation + detection smoke.

Qwen2.5-3B-Instruct (HF) + SAMark official encoder (all-mpnet-base-v2).
Generation follows SAMark/samark_gen.py: per-sentence candidate pool, diversity
filter, visible-flag signed cosine selection. Only the sampling backend is
swapped (vLLM -> HF transformers); 8 candidates (paper: 64), 6 target sentences.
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
from sentence_transformers import SentenceTransformer
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = "/root/swan_pilot/SAMark"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from samark_gen import (  # noqa: E402
    extract_first_new_sentence, filter_candidates_by_diversity, get_doc_random_flags,
    select_best_sentence, set_random_seed,
)
from samark_detect import detect_sentence_level  # noqa: E402

QWEN = "/root/swan_pilot/models/qwen2.5-3b-instruct"
EMB = "/root/swan_pilot/models/all-mpnet-base-v2"
DATA = "/root/swan_pilot/pilot_generation/prompts"
OUT = "/root/swan_pilot/pilot_generation/l2/samark"
MSIG = 8
NUM_CANDIDATES = 8
MAX_TOKENS = 128
MAX_NEW_TOKENS_DOC = 96
MAX_SENTS = 10
TARGET_SENTS = 6
SEED = 20261029
N_DOCS = int(os.environ.get("L2_NDOCS", "10"))


def generate_candidates_hf(model, tokenizer, prompt, num_samples):
    """HF replacement of samark_gen.generate_candidates_vllm (same cleaning)."""
    ids = tokenizer.encode(prompt, return_tensors="pt").to(model.device)
    attn = torch.ones_like(ids)
    out = model.generate(
        ids, attention_mask=attn, do_sample=True, num_return_sequences=num_samples,
        max_new_tokens=MAX_TOKENS, temperature=0.7, top_p=0.95,
        repetition_penalty=1.0, pad_token_id=tokenizer.pad_token_id,
    )
    conts = [tokenizer.decode(seq[ids.size(1):], skip_special_tokens=True) for seq in out]
    candidates = []
    for cont in conts:
        full_text = prompt + cont
        new_sen = extract_first_new_sentence(full_text, prompt)
        if new_sen:
            candidates.append(new_sen)
    return list(set(candidates))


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


def generate_document(model, tokenizer, embedder, source, doc_idx, pivot_seed):
    set_random_seed(pivot_seed)
    rand_flags = torch.tensor(get_doc_random_flags(MSIG, pivot_seed, doc_idx), dtype=torch.bool)
    prompt = sent_tokenize(source)[0]
    generated_text = ""
    prev_embeddings = []
    context_vocab = set(prompt.lower().split())
    log = {"doc_idx": doc_idx, "prompt": prompt, "rand_flags": rand_flags.tolist(),
           "flag_scope": "document", "log": [], "generated_text": ""}
    it = 0
    while it < MAX_SENTS:
        it += 1
        candidates = generate_candidates_hf(model, tokenizer, prompt, NUM_CANDIDATES)
        if not candidates:
            break
        prev_emb = torch.stack(prev_embeddings) if prev_embeddings else None
        filtered = filter_candidates_by_diversity(
            candidates, generated_text, prev_emb, embedder,
            ngram_overlap_thresh=0.5, semantic_sim_thresh=0.85,
        )
        sample = select_best_sentence(
            filtered, embedder, MSIG, rand_flags, epsilon=80.0,
            prev_embeddings=prev_emb, diversity_weight=0.3, novelty_weight=0.15,
            context_vocab=context_vocab, cossim_transform="tanh",
            cossim_transform_param=30.0, pivot_seed=pivot_seed,
        )
        if sample is None:
            break
        next_sentence = sample["text"]
        prev_embeddings.append(sample.pop("embedding"))
        log["log"].append(sample)
        context_vocab.update(next_sentence.lower().split())
        prompt = prompt + " " + next_sentence
        generated_text = generated_text + " " + next_sentence
        log["generated_text"] = generated_text
        gen_ids = tokenizer(generated_text, return_tensors="pt")["input_ids"]
        if gen_ids.shape[1] > MAX_NEW_TOKENS_DOC and it >= TARGET_SENTS:
            break
    log["text"] = (log["prompt"] + log["generated_text"]).strip()
    return log


def main():
    os.makedirs(OUT, exist_ok=True)
    tokenizer = AutoTokenizer.from_pretrained(QWEN)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(QWEN, torch_dtype=torch.float16).to("cuda").eval()
    embedder = SentenceTransformer(EMB, device="cuda")

    ds = load_from_disk(DATA)
    docs = []
    for i in range(min(N_DOCS, len(ds))):
        out_path = Path(OUT) / f"{i}.json"
        if out_path.exists():
            docs.append(json.load(open(out_path, encoding="utf-8")))
            continue
        rec = generate_document(model, tokenizer, embedder, ds[i]["text"], i, 42)
        rec["source_id"] = ds[i].get("source_id")
        json.dump(rec, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        docs.append(rec)
        print(f"[gen] {i}: {len(sent_tokenize(rec['text']))} sents, "
              f"channels_satisfied={[s['channels_satisfied'] for s in rec['log']]}", flush=True)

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
            res = detect_sentence_level(sents, embedder, MSIG, transform="tanh", transform_k=30.0)
            rows.append({"index": rec["index"] if "index" in rec else rec["doc_idx"], "condition": cond,
                         "n": len(sents), "z": res["z_score"], "mean_score": res["mean_score"],
                         "guessed_flags": res["guessed_flags"]})

    summary = {}
    for cond in ["clean", "reorder", "merge", "split"]:
        sel = [r for r in rows if r["condition"] == cond]
        summary[cond] = {
            "texts": len(sel),
            "mean_n": statistics.mean(r["n"] for r in sel) if sel else None,
            "mean_z": statistics.mean(r["z"] for r in sel) if sel else None,
            "mean_score": statistics.mean(r["mean_score"] for r in sel) if sel else None,
            "z_ge_2_33": sum(1 for r in sel if r["z"] >= 2.33),
        }
    json.dump({"config": {"model": QWEN, "embedder": EMB, "msig": MSIG,
                          "num_candidates": NUM_CANDIDATES, "max_tokens": MAX_TOKENS,
                          "target_sents": TARGET_SENTS, "flag_scope": "document",
                          "pivot_seed": 42, "shuffle_seed": SEED},
               "docs": docs, "rows": rows, "summary": summary},
              open(Path(OUT) / "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
