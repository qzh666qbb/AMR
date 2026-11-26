#!/usr/bin/env python3
"""E4 second layer v2: SwordStamp with chat-templated Qwen + C4 + 64 candidates.

Aligns SwordStamp with the other four methods' v2 configuration:
  * Qwen2.5-3B-Instruct prompted through its chat template with a strict
    "plain-text continuation" system prompt (removes Q&A/list style);
  * source documents are C4 validation passages (normal length);
  * 64 candidates per unit, 205-token continuation budget per document.

Only the token engine is subclassed (chat rendering + batch sampling). The
official best-of-n LSH scoring/selection, segmentation and detection code are
used unchanged.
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
from transformers import GenerationConfig

ROOT = "/root/swan_pilot/SwordStamp"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from config.schema import GenConfig, SegmentationConfig, WatermarkConfig  # noqa: E402
from sampling.base_sampler import resolve_gen_params  # noqa: E402
from sampling.hf_sampler import HFSampler  # noqa: E402
from segmentation import Segmenter, segment  # noqa: E402
from watermarking.detect import count_lsh_watermark_hits, compute_zscore  # noqa: E402
from watermarking.primitives import SBERTLSHModel, extract_prompt_from_text, hash_key  # noqa: E402
from watermarking.scoring import setup_score_factory  # noqa: E402

QWEN = "/root/swan_pilot/models/qwen2.5-3b-instruct"
EMB = "/root/swan_pilot/models/bge-base-en-v1.5"
DATA = "/root/swan_pilot/SAMark/data/c4-val-500"
OUT = "/root/swan_pilot/pilot_generation/l2v2/swordstamp"
SECRET = "The magic words are squeamish ossifrage."
LSH_DIM = 3
LMBD = 0.25
NUM_CANDIDATES = 64
CHUNK_TOKENS = 60
MAX_NEW_TOKENS = 205
LEN_PROMPT = 48
SEED = 20261029
N_DOCS = int(os.environ.get("L2_NDOCS", "10"))

SYSTEM = ("You are a plain-text continuation engine. Continue the user text in the "
          "same style and register. Output ONLY the continuation. Never ask questions, "
          "never answer questions, never use lists, headings, Q/A pairs, or meta-commentary.")


class ChatHFSampler(HFSampler):
    """HFSampler whose token engine renders prompts through the chat template."""

    def render(self, text):
        msgs = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": "Continue the following text seamlessly:\n\n" + text}]
        return self.tokenizer.apply_chat_template(msgs, tokenize=False,
                                                  add_generation_prompt=True)

    def generate_raw(self, prompts, n, max_tokens, gen_config):
        params = resolve_gen_params(gen_config)
        batch_gen_config = GenerationConfig(
            max_new_tokens=max_tokens,
            do_sample=params["do_sample"],
            temperature=params["temperature"],
            top_k=params["top_k"],
            top_p=params["top_p"],
            repetition_penalty=params["repetition_penalty"],
            pad_token_id=self.tokenizer.pad_token_id,
            num_return_sequences=1,
        )
        eos_id = self.tokenizer.eos_token_id
        work = [p_idx for p_idx in range(len(prompts)) for _ in range(n)]
        results = [[] for _ in prompts]
        prev_side = self.tokenizer.padding_side
        self.tokenizer.padding_side = "left"
        try:
            for start in range(0, len(work), self.batch_size):
                row_prompt_idxs = work[start:start + self.batch_size]
                pass_prompts = [self.render(prompts[i]) for i in row_prompt_idxs]
                enc = self.tokenizer(pass_prompts, return_tensors="pt",
                                     padding=True).to(self.device)
                with torch.no_grad():
                    outputs = self.model.generate(**enc, generation_config=batch_gen_config)
                gen_only = outputs[:, enc["input_ids"].shape[1]:]
                for row, p_idx in enumerate(row_prompt_idxs):
                    seq = gen_only[row]
                    finished = bool((seq == eos_id).any().item()) if eos_id is not None else False
                    text = self.tokenizer.decode(seq, skip_special_tokens=True)
                    results[p_idx].append((text, finished))
        finally:
            self.tokenizer.padding_side = prev_side
        return results


def strip_terminal(t):
    return re.sub(r"[.!?;:]+$", "", t.strip())


def merge_first(units):
    if len(units) < 2:
        return None
    return f"{strip_terminal(units[0].display)}, " + " ".join(u.display for u in units[1:])


def split_longest(units):
    if not units:
        return None
    i = max(range(len(units)), key=lambda k: len(units[k].display.split()))
    words = units[i].display.split()
    if len(words) < 4:
        return None
    mid = len(words) // 2
    return " ".join(u.display for u in units[:i]) + " " + " ".join(words[:mid]) + ". " + \
        " ".join(words[mid:]) + " " + " ".join(u.display for u in units[i + 1:])


def score_units(units, model):
    hits, n = count_lsh_watermark_hits(units, model, LMBD, LSH_DIM,
                                       secret_message=SECRET, key=hash_key)
    z = compute_zscore(hits, n, LMBD) if n else None
    return {"n": len(units), "n_test": n, "hits": hits, "z": z}


def main():
    os.makedirs(OUT, exist_ok=True)
    device = "cuda"
    wm = WatermarkConfig(mode="lsh_fixed", sp_dim=LSH_DIM, lmbd=LMBD, margin=0.0,
                         secret_message=SECRET, embedder=EMB, hash_key=hash_key)
    gen = GenConfig(model=QWEN, backend="hf", sampling_method="best-of-n",
                    num_candidates=NUM_CANDIDATES, max_new_tokens=MAX_NEW_TOKENS,
                    len_prompt=LEN_PROMPT, chunk_tokens=CHUNK_TOKENS,
                    temperature=0.7, top_p=0.95, top_k=0, rep_p=1.05)
    seg = SegmentationConfig(type="sentence", backend="nltk")

    score_factory = setup_score_factory(wm, device, batch_size=NUM_CANDIDATES)
    sampler = ChatHFSampler(
        gen.model, num_candidates=NUM_CANDIDATES, device=device,
        batch_size=32, dtype=torch.float16, chunk_tokens=CHUNK_TOKENS,
        segmentation_type=seg.type, segmentation_backend=seg.backend,
        segmenter=Segmenter(seg.type, seg.backend),
    )
    ds = load_from_disk(DATA)
    n_docs = min(N_DOCS, len(ds))
    docs_path = Path(OUT) / "docs.json"
    if docs_path.exists():
        docs = json.load(open(docs_path, encoding="utf-8"))
    else:
        prompts = [extract_prompt_from_text(ds[i]["text"], LEN_PROMPT) for i in range(n_docs)]
        gen_config = GenerationConfig(
            max_new_tokens=MAX_NEW_TOKENS, do_sample=True, temperature=0.7,
            top_k=0, top_p=0.95, repetition_penalty=1.05,
            pad_token_id=sampler.tokenizer.pad_token_id,
        )
        results = sampler.generate_batched_continuation(
            prompts, gen_config, score_factory(), selection_mode="best-of-n",
            margin=0.0, max_tokens=MAX_NEW_TOKENS, progress=True,
        )
        docs = []
        for i, (prompt, (text, info)) in enumerate(zip(prompts, results)):
            docs.append({
                "index": i, "prompt": prompt, "text": text,
                "unit_count": info["unit_count"],
                "accepted_count": info["accepted_count"],
                "scores": [{"region": s.region.value, "depth": s.depth} for s in info["scores"]],
                "accepted": info["accepted"],
            })
            print(f"[gen] {i}: {info['accepted_count']}/{info['unit_count']} units green, "
                  f"{len(sent_tokenize(text))} sentences", flush=True)
        with open(docs_path, "w", encoding="utf-8") as f:
            json.dump(docs, f, ensure_ascii=False, indent=2)

    det_model = SBERTLSHModel(device, 32, LSH_DIM, lsh_model_path=EMB)
    rng = random.Random(SEED)
    rows = []
    for doc in docs:
        clean = segment(doc["text"], type="sentence", backend="nltk")
        reorder = list(clean)
        rng.shuffle(reorder)
        merged = merge_first(clean)
        split = split_longest(clean)
        conds = {
            "clean": clean,
            "reorder": reorder,
            "merge": segment(merged, type="sentence", backend="nltk") if merged else [],
            "split": segment(split, type="sentence", backend="nltk") if split else [],
        }
        for cond, units in conds.items():
            if not units:
                continue
            rows.append({"index": doc["index"], "condition": cond, **score_units(units, det_model)})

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
    with open(Path(OUT) / "result.json", "w", encoding="utf-8") as f:
        json.dump({"config": {"model": QWEN, "embedder": EMB, "data": DATA,
                              "mode": "lsh_fixed", "sp_dim": LSH_DIM, "lmbd": LMBD,
                              "num_candidates": NUM_CANDIDATES, "max_new_tokens": MAX_NEW_TOKENS,
                              "chunk_tokens": CHUNK_TOKENS, "len_prompt": LEN_PROMPT,
                              "chat_template": True, "seed": SEED},
                   "docs": docs, "rows": rows, "summary": summary},
                  f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
