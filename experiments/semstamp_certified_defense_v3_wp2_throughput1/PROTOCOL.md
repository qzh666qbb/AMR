# SemStamp Certified Defense v3 WP2 Feature Throughput Protocol

Version: 1.0  
Date: 2026-10-08  
Status: **Frozen before any new model load or GPU feature measurement.**

## 1. Purpose

The v2 resource preflight remains terminal at
`WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP`. The compiled v3
variable-`N` core has separately passed correctness and a
`133,713,262`-pair maximum-scale test. This stage does not amend either
result.

This stage measures whether changing only the frozen SemStamp embedding batch
size improves feature throughput on the same RTX 3090. It does not compute a
detector score, threshold, certificate, FPR, TPR, or generated text.

## 2. Frozen Inputs

- SemStamp code revision:
  `97db73d11fd80f376a02b0a604d500627622f7e6`;
- SemStamp data revision:
  `bd6e948de2a6fc30f7670dfad347c2b79e252687`;
- SemStamp model revision:
  `a77dce8530e100ac1101981e4be390546c1cb282`;
- model weight SHA256:
  `f23f44b44fcad45f2f6178c3936ac7c7d8b16b09b3b70a0043b61c4a6a2e9dee`;
- v5 selection SHA256:
  `413bdd37780b9c3e9e41807fcf80b2e8843951fb26af4570d81312544649e399`;
- Linux v6 topology core SHA256:
  `d724a038f72d766b477cb1bd95c8318bc0032c3718e067005bd05921944847fc`;
- v6 `nearest_300` reference SHA256:
  `ce78538db90d8a8950148e0326cd815a36c62042b3ef50ab3bad42a2387e1f0f`;
- v6 `maximum_remaining` reference SHA256:
  `4ce54d590fbe350ce7bb082d59036a095b32c718ba477992de3f05d07a7fe83c`.

The contract binds the exact protocol, runner, selection, topology core, and
two reference artifacts before execution.

## 3. Workload

Screening uses only frozen SemStamp `nearest_300`:

- row index `701`;
- `301` atoms and `16` detector units;
- `17,912` query spans;
- `17,801` deduplicated feature texts;
- `887,447` deduplicated input tokens;
- reference region-byte SHA256
  `218d1ed9f5683e0053953a3d429f57c0cf4d282e78775a326ddd3808871684dc`.

After selecting a winner, confirmation uses only frozen
`maximum_remaining`:

- row index `576`;
- `3,213` atoms and `163` detector units;
- `242,106` query spans;
- `239,534` deduplicated feature texts;
- `13,781,770` deduplicated input tokens;
- reference region-byte SHA256
  `704a4724b48f6d49faaad8e21592524568c619c85cda93abaf2b5f32f5518f43`.

The runner reconstructs query spans and native 512-token legality from the
frozen structural document. It records a raw-text-free query-sequence digest.
No sealed text may appear in a public artifact or log.

## 4. Fixed Sweep

The candidate sequence is exactly:

```text
64, 128, 256, 512
```

Each candidate runs in a fresh process and loads the model once. The process
performs exactly two complete `SBERTLSHModel.get_hash` replays over the same
ordered deduplicated text list. Both replay times are charged in full. The
candidate is valid only if:

1. selection identity and all topology counts match the frozen reference;
2. both region arrays are byte-exact with each other;
3. both region arrays match the frozen batch-64 reference SHA256;
4. every region is in `[0,7]`;
5. CUDA peak reserved memory is at most 80% of device memory;
6. process peak RSS is at most 16 GiB;
7. execution is offline and deterministic.

An OOM, timeout, nonzero exit, incomplete artifact, identity mismatch, or
failed gate eliminates that candidate without replacing it. Batch 64 must
pass. Among passing candidates, minimize:

```text
two replay seconds / deduplicated input tokens
```

Candidates within 0.5% of the minimum are tied; the smaller batch wins.
There is no post-hoc minimum speedup gate. The selected winner must pass the
same two-replay gates on `maximum_remaining`.

## 5. Runtime Environment

Hardware is one RTX 3090 on CUDA device 0. Before every candidate there must
be no active compute process. The fresh process must start with:

```text
CUBLAS_WORKSPACE_CONFIG=:4096:8
CUDA_DEVICE_ORDER=PCI_BUS_ID
CUDA_VISIBLE_DEVICES=0
HF_HUB_OFFLINE=1
PYTHONHASHSEED=0
TOKENIZERS_PARALLELISM=false
TRANSFORMERS_OFFLINE=1
```

PyTorch deterministic algorithms are enabled, cuDNN benchmark and TF32 are
disabled, and CPU/CUDA/NumPy seeds are zero. `nvidia-smi dmon` telemetry is
captured for every attempt. Probe timeout is 900 seconds per candidate;
maximum confirmation timeout is 1,800 seconds.

The sum of measured feature replay seconds over all attempts must be at most
3,600 GPU-seconds. Topology reconstruction, model SHA verification, model
loading, process startup, and telemetry are reported separately and may not
be used to make feature throughput look faster.

## 6. Decision

`THROUGHPUT_GO_FOR_VARIABLE_N_PROFILE` requires:

- batch 64 passes;
- at least one passing candidate is selected by the frozen rule;
- every passing probe has exact reference region bytes;
- every passing probe has the same query-sequence digest;
- the winner passes `maximum_remaining`;
- measured feature replay time remains within 3,600 GPU-seconds.

Otherwise the stage is `THROUGHPUT_STOP`.

Even a Go authorizes only score-blind variable-`N` topology and runtime
profiling over the full 3,000-row denominator. It does not authorize WP5
certificate execution by itself.

## 7. Prohibited Operations

- detector score or threshold read/compute;
- certificate computation;
- generation or network provider call;
- changing model, precision, tokenizer, text order, threat set, or native
  512-token legality;
- deleting slow samples, adding a new batch candidate, or rerunning only a
  favorable timing;
- reusing a loaded model across candidate processes;
- rewriting v2 Stop evidence or v3 compiled-core evidence.
