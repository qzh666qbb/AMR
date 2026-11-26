#!/usr/bin/env python3
"""E5 second layer v2: normal-length C4 prompts, chat-templated continuation,
64 candidates / 12 sentences (paper budget), official mpnet encoder.

Fixes vs v1:
  * Qwen2.5-3B-Instruct is driven through its chat template with a strict
    "plain-text continuation" system prompt (removes Q&A/list style).
  * Source documents are C4 validation passages (normal length).
  * Paper-scale: 64 candidates per sentence, 12 target sentences.
No null calibration; ABSA scores are not FPR/TPR.
"""
from __future__ import annotations

import json
import os
import re
import statistics
import sys
from pathlib import Path
from types import SimpleNamespace

import torch
from datasets import load_from_disk
from nltk.tokenize import sent_tokenize
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = "/root/swan_pilot/AliMark"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import types  # noqa: E402

_vllm_stub = types.ModuleType("vllm")
_vllm_stub.LLM = object
_vllm_stub.SamplingParams = object
sys.modules.setdefault("vllm", _vllm_stub)

from watermark.alimark import AliMark  # noqa: E402

QWEN = "/root/swan_pilot/models/qwen2.5-3b-instruct"
EMB = "/root/swan_pilot/models/all-mpnet-base-v2"
DATA = "/root/swan_pilot/SAMark/data/c4-val-500"
OUT = "/root/swan_pilot/pilot_generation/l2v2/alimark"
BLOCK = 4
EMB_DIM = 768
NUM_CANDIDATES = 64
MAX_TOKENS = 60
TARGET_SENTS = 12
SEED = 20261029
N_DOCS = int(os.environ.get("L2_NDOCS", "10"))

SYSTEM = ("You are a plain-text continuation engine. Continue the user text in the "
          "same style and register. Output ONLY the continuation. Never ask questions, "
          "never answer questions, never use lists, headings, Q/A pairs, or meta-commentary.")


def render(tokenizer, text):
    msgs = [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": "Continue the following text seamlessly:\n\n" + text}]
    return tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


class HFAliMark(AliMark):
    """AliMark with the HF transformers backend in place of vLLM."""

    def __init__(self, args):
        super().__init__(args, load_llm=False)
        self._tokenizer = AutoTokenizer.from_pretrained(QWEN)
        if self._tokenizer.pad_token is None:
            self._tokenizer.pad_token = self._tokenizer.eos_token
        self._hf_model = AutoModelForCausalLM.from_pretrained(
            QWEN, torch_dtype=torch.float16).to(self._device).eval()
        self._max_model_len = 4096

    def _model_generate_vllm(self, curr_prompt, n=1):
        enc = self._tokenizer(render(self._tokenizer, curr_prompt),
                              return_tensors="pt", add_special_tokens=False)
        ids = enc["input_ids"].to(self._device)
        out = self._hf_model.generate(
            ids, attention_mask=torch.ones_like(ids), do_sample=True,
            num_return_sequences=n, max_new_tokens=MAX_TOKENS,
            temperature=AliMark._TEMPERATURE, top_p=AliMark._TOP_P,
            repetition_penalty=AliMark._REPEATION_PENALTY,
            pad_token_id=self._tokenizer.pad_token_id,
        )
        return [self._tokenizer.decode(seq[ids.size(1):], skip_special_tokens=True).strip()
                for seq in out]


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


def main():
    os.makedirs(OUT, exist_ok=True)
    args = SimpleNamespace(
        seed=SEED, watermark_block_size=BLOCK, watermark_embedding_dim=EMB_DIM,
        watermark_model=QWEN, watermark_embedder=EMB,
        watermark_num_next_sentence_candidates=NUM_CANDIDATES,
        min_new_sentences=TARGET_SENTS, device="cuda",
        watermark_rs_dropout=0.0,
    )
    ali = HFAliMark(args)

    ds = load_from_disk(DATA)
    docs = []
    for i in range(min(N_DOCS, len(ds))):
        out_path = Path(OUT) / f"{i}.json"
        if out_path.exists():
            docs.append(json.load(open(out_path, encoding="utf-8")))
            continue
        prompt = sent_tokenize(ds[i]["text"])[0]
        body = ali.generate_watermarked_text(prompt)
        text = (prompt + " " + body).strip()
        rec = {"index": i, "prompt": prompt, "text": text}
        json.dump(rec, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        docs.append(rec)
        print(f"[gen] {i}: {len(sent_tokenize(text))} sents", flush=True)

    rows = []
    for rec in docs:
        clean = sent_tokenize(rec["text"])
        reorder = list(clean)
        import random as _random
        _random.Random(SEED + rec["index"]).shuffle(reorder)
        merged = merge_first(clean)
        split = split_longest(clean)
        conds = {"clean": rec["text"], "reorder": " ".join(reorder),
                 "merge": merged, "split": split}
        for cond, text in conds.items():
            if not text:
                continue
            res = ali.detect_watermark(
                text,
                rs_args={"rs_enable_merge": True, "rs_enable_split": True,
                         "rs_dropout": 0.0, "rs_multistep": False},
                absa_args={"absa_lower_ratio": 0.5, "absa_upper_ratio": 1.5,
                           "absa_criterion": "block_edit_distance"},
            )
            rows.append({"index": rec["index"], "condition": cond,
                         "n": res["num_sentences_original"],
                         "variants": res["num_variants_evaluated"],
                         "score": res["score"]})

    summary = {}
    for cond in ["clean", "reorder", "merge", "split"]:
        sel = [r for r in rows if r["condition"] == cond]
        summary[cond] = {
            "texts": len(sel),
            "mean_n": statistics.mean(r["n"] for r in sel) if sel else None,
            "mean_variants": statistics.mean(r["variants"] for r in sel) if sel else None,
            "mean_score": statistics.mean(r["score"] for r in sel) if sel else None,
            "score_range": [min(r["score"] for r in sel), max(r["score"] for r in sel)] if sel else None,
        }
    json.dump({"config": {"model": QWEN, "embedder": EMB, "data": DATA, "block_size": BLOCK,
                          "embedding_dim": EMB_DIM, "num_candidates": NUM_CANDIDATES,
                          "max_tokens": MAX_TOKENS, "target_sents": TARGET_SENTS,
                          "seed": SEED, "chat_template": True},
               "docs": docs, "rows": rows, "summary": summary},
              open(Path(OUT) / "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
