#!/usr/bin/env python3
"""Launcher for PMark/pmark.py with the HF backend.

pmark.py imports vLLM at module scope even when --backend hf is selected.
vLLM cannot be installed against torch 2.9 here, so this launcher injects an
unused stub for `vllm`, patches utils.sample/utils.detect to a batched HF
generator (see fast_gen.py), and then runs the unmodified official pmark.py.
"""
import os
import runpy
import sys
import types

ROOT = "/root/swan_pilot/PMark"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

stub = types.ModuleType("vllm")
stub.LLM = object
stub.SamplingParams = object
sys.modules.setdefault("vllm", stub)

import utils.detect  # noqa: E402
import utils.sample  # noqa: E402
from fast_gen import generate_next_sentences_hf  # noqa: E402

utils.sample.generate_next_sentences_hf = generate_next_sentences_hf
utils.detect.generate_next_sentences_hf = generate_next_sentences_hf

QWEN = "/root/swan_pilot/models/qwen2.5-3b-instruct"
EMB = "/root/swan_pilot/models/all-mpnet-base-v2"
DATA = "/root/swan_pilot/pilot_generation/prompts"
LOG = "/root/swan_pilot/pilot_generation/l2/pmark/gen"
START, END = sys.argv[1], sys.argv[2]

sys.argv = [
    "pmark.py",
    "--backend", "hf",
    "--model_path", QWEN,
    "--tokenizer_path", QWEN,
    "--embedder_path", EMB,
    "--num_samples", "8",
    "--msig", "4",
    "--pivot", "rand",
    "--median_method", "torch",
    "--data_path", DATA,
    "--log_dir", LOG,
    "--start", START,
    "--end", END,
    "--max_new_sentences", "6",
    "--temperature", "0.9",
    "--top_p", "0.9",
    "--repetition_penalty", "1.05",
]
runpy.run_path("/root/swan_pilot/PMark/pmark.py", run_name="__main__")
