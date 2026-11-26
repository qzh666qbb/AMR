# SemStamp Certified Defense v2 - WP3 Full Detector Replay Protocol

Version: v1.0
Date: 2026-10-08
Stage: WP3 full detector replay
Status: **Frozen design; execution is not authorized.**

## 1. Purpose

This stage will answer one question only:

> Across the complete frozen 3,000-row denominator, does the v2 refined
> renderer preserve the original SemStamp v17 detector result exactly while
> retaining the independently calibrated detector-health operating point?

The run is a detector-health replay, not a resegmentation search. It does not
compute a certificate, alter a detector threshold, generate text, or start
WP4.

## 2. Authorization Boundary

This document freezes a runnable design but does not authorize execution.
Before any detector import, model load, CUDA initialization, embedding,
region, hit, or score computation, the runner must require a separate
`EXECUTION_AUTHORIZATION.json` with exact bindings to:

- this protocol SHA256;
- the frozen contract and runner SHA256;
- the confirmed smoke terminal SHA256;
- exactly two replays of exactly 3,000 rows each;
- the deterministic and offline environment contract;
- `wp4_authorized=false`;
- `certificate_authorized=false`.

`EXECUTION_AUTHORIZATION.json` must be absent during design audit.

An interrupted invocation may not restart merely because the original
authorization exists. Every restart must additionally present a new
`RESUME_AUTHORIZATION.json` bound to the exact checkpoint SHA256, its replay
prefix lengths, the prior failure or heartbeat evidence SHA256, and the next
attempt index. A resume authorization cannot change any experiment binding.

## 3. Frozen Parent Evidence

The full replay binds:

- smoke terminal: `WP3_SMOKE_GO_FOR_FULL_REPLAY_DESIGN`;
- smoke final result SHA256:
  `64e509330781183057c7c479dacc3ae5862a39923f18dbfa3401c53236baa637`;
- smoke result SHA256:
  `b604c5ce22be68a1fb08d0774b39f37aa19007c5d5d9b9bc998594aa696b0fe8`;
- smoke execution audit SHA256:
  `163933e86d171fe5f289441580606d7bce66cfe6867baf59553438579f9badf5`;
- successful smoke replay SHA256:
  `a4b7403bae9095be1a5235b447a57bfc722f19c6c20556c6aae0df867dc2cc7b`;
- v2 P0 renderer rows SHA256:
  `8625f6b074150d4ec099b9e57da00d6b08167b42f25ad95d34b975682e5a7474`;
- v17 reference rows SHA256:
  `75d0fe012215958727da715a0e916240837dd2ef0daac6b02c78c6500410824f`;
- v17 detector-health result SHA256:
  `c17a382d6946fe93e09df34f420b2ff07a9ccc9daad184b55c71d23118cf9e9e`.

The smoke's first process failed before its first completed embedding or
score because the deterministic CuBLAS workspace variable was absent. Its
0-row/0-score evidence remains separately disclosed. This design therefore
makes the variable an explicit pre-model hard gate.

No parent artifact may be modified or regenerated in this stage.

## 4. Frozen Denominator

The row order is exactly the v17 B0 order:

| cohort | rows | plan indices |
|---|---:|---:|
| `calibration_null` | 1,000 | `0..999` |
| `independent_test_null` | 1,000 | `1000..1999` |
| `positive` | 1,000 | `2000..2999` |

Both replays must contain all 3,000 rows in this order. The runner may not
resample, reorder, replace, exclude, supplement, or short-circuit a cohort.
All 42 historical refinement-risk rows and all 59 zero-byte refined gaps
remain inside this denominator.

## 5. Frozen Detector and Environment

- SemStamp revision:
  `97db73d11fd80f376a02b0a604d500627622f7e6`
- semstamp-data revision:
  `bd6e948de2a6fc30f7670dfad347c2b79e252687`
- SBERT model revision:
  `a77dce8530e100ac1101981e4be390546c1cb282`
- relation SHA256:
  `4a8c517498d800a398414485a7e218e871a24d79a72238920b0c3f4ca29c53f1`
- NLTK `3.8.1`
- English Punkt payload SHA256:
  `5cad3758596392364e3be9803dbd7ebeda384b68937b488a01365f5551bb942c`
- MPNet native limit `512`
- `lsh_dim=3`, lambda `0.25`, seed `1234`
- `cuda:0`, FP32, batch size `64`
- TF32 disabled; deterministic algorithms enabled

The following environment must be exact before detector import:

```text
CUBLAS_WORKSPACE_CONFIG=:4096:8
CUDA_VISIBLE_DEVICES=0
HF_HUB_OFFLINE=1
TRANSFORMERS_OFFLINE=1
TOKENIZERS_PARALLELISM=false
```

No runner code may silently fill a missing value. A mismatch is an
`INVALID_OR_INCOMPLETE` pre-model failure.

## 6. Pre-Model Transaction

After authorization validation but before detector import, the runner must:

1. validate protocol, contract, runner, renderer, tests, auditor, input
   manifest, and every frozen input byte/size/mode;
2. validate SemStamp and semstamp-data revisions;
3. validate the confirmed smoke Go terminal and its independent audit;
4. validate the v2 P0 and v17 parent rows as exactly 3,000 ordered rows;
5. rematerialize all frozen texts and require byte equality with the v17 plan;
6. rerun NLTK and the refined renderer for every row;
7. require every structural row to match the frozen v2 P0 row exactly;
8. require all public artifacts to contain no raw text;
9. validate a new empty checkpoint, or validate an existing prefix plus an
   exact separate resume authorization;
10. acquire a single-writer process lock.

Any failure in this transaction occurs before model import and terminates as
`WP3_FULL_REPLAY_INVALID_OR_INCOMPLETE`.

## 7. Detector Transaction

Each separately authorized process invocation:

1. records one model-load attempt in the sealed checkpoint before loading;
2. loads the frozen model exactly once;
3. derives and verifies the frozen relation;
4. resumes only at the exact next row of the frozen prefix;
5. embeds each document's original NLTK units in one batch;
6. calls official `detect_lsh` through a read-only region replay model;
7. independently computes the direct relation-table score;
8. requires official/direct Python float equality;
9. requires the complete v17 public reference row to match exactly;
10. binds the corresponding v2 P0 structural row;
11. atomically commits the public row and sealed regions before advancing.

Replay 1 may begin only after replay 0 has all 3,000 rows. Every replay-1
checkpoint entry must be byte-identical to replay 0, including sealed
regions.

The runner may inspect an existing checkpoint only to validate and resume its
frozen prefix. It must not compute threshold, FPR, TPR, distributions, or a
terminal decision before both 3,000-row replays are complete.

## 8. Checkpoint and Resume Semantics

The sealed checkpoint binds the protocol, contract, initial execution
authorization, P0 rows, v17 rows, replay prefixes, and an append-only process
attempt ledger.

For attempt 0, no resume authorization may exist. For attempt `n>0`, the
runner requires a new resume authorization containing:

- `next_attempt_index=n`;
- exact current checkpoint SHA256;
- exact completed prefix lengths `[r0, r1]`;
- exact prior `LAST_FAILURE.json` or `HEARTBEAT.json` SHA256 and path;
- `no_score_based_retry=true`;
- unchanged full-replay, WP4, and certificate scope.

A mismatch, an unauthorized restart, a non-prefix checkpoint, concurrent
execution, or replay-1 progress before replay 0 completion fails closed.
Completed rows are never deleted or recomputed.

## 9. Full-Replay Hard Gates

Detector-health Go requires all of:

1. exact authorization, deterministic environment, and frozen bindings;
2. exactly 3,000 unique ordered rows, with 1,000 per cohort;
3. all 42 refinement-risk rows and all 59 zero-byte gaps retained;
4. v2 P0 structure exact for all 3,000 rows;
5. official/direct score error exactly zero for 6,000 evaluations;
6. v17 regions, hits, hit count, official score, and direct score exact for
   6,000 evaluations;
7. no non-finite score;
8. two public replay files byte-identical;
9. two sealed region replays byte-identical;
10. no exclusion, supplementation, generation, certificate, or WP4 call;
11. exactly one model-load attempt in the terminal successful invocation;
12. all process attempts and resumptions disclosed;
13. peak allocated VRAM below 80 percent;
14. terminal successful invocation at most 1,800 seconds;
15. public artifacts contain no raw text;
16. calibration threshold and independent FPR/positive TPR statistics exactly
    match the frozen v17 result;
17. v17 health gates remain satisfied.

Resource failure or any detector/reference/replay mismatch produces
`WP3_FULL_REPLAY_STOP`. Missing or invalid authorization, environment,
checkpoint, resume evidence, or infrastructure completion produces
`WP3_FULL_REPLAY_INVALID_OR_INCOMPLETE`.

## 10. Outputs

An authorized execution may create only:

```text
EXECUTION.lock
FULL_REPLAY_ROWS_REPLAY0.jsonl
FULL_REPLAY_ROWS_REPLAY1.jsonl
sealed/FULL_REPLAY_CHECKPOINT.json
HEARTBEAT.json
FULL_REPLAY_RESULT.json
LAST_FAILURE.json
```

`EXECUTION_AUTHORIZATION.json` and any `RESUME_AUTHORIZATION.json` are
separately authorized inputs, not runner-generated outputs. JSON/JSONL outputs
are canonical and mode `0600`. The checkpoint may contain regions but never
raw text.

## 11. Terminal Semantics

Allowed execution terminals:

- `WP3_FULL_REPLAY_GO_FOR_WP4_DESIGN`
- `WP3_FULL_REPLAY_STOP`
- `WP3_FULL_REPLAY_INVALID_OR_INCOMPLETE`

A Go authorizes only a separate WP4 protocol design. It does not authorize
WP4 execution or any certificate.
