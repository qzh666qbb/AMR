# SemStamp Certified Defense v2 - WP3 Detector Smoke Protocol

Version: v1.0  
Date: 2026-10-08  
Stage: WP3 detector smoke  
Status: **Frozen design; execution is not authorized.**

## 1. Purpose

This stage will answer one question only:

> On the 96 score-blind rows frozen by v2 WP3 P0, does the refined renderer
> preserve the original SemStamp detector behavior exactly, including regions,
> hits, direct score, and official `detect_lsh` score?

The smoke is an execution gate for a later 3,000-row detector-health replay. It
does not establish detector health, FPR, TPR, threshold validity, certificate
correctness, or defense effectiveness.

## 2. Current Authorization Boundary

This document freezes a runnable design but does not authorize execution.
Before any detector import, model load, CUDA initialization, embedding, region,
hit, or score computation, the runner must require a separate
`EXECUTION_AUTHORIZATION.json` with exact bindings to:

- this protocol SHA256;
- the frozen contract SHA256;
- the frozen runner SHA256;
- the frozen 96-row smoke-plan SHA256;
- exactly two smoke replays;
- `full_replay_authorized=false`;
- `wp4_authorized=false`.

The authorization file must be absent during design audit. Creating it and
running the smoke require a separate user decision after this design is
reviewed.

The runner exposes only one execution phase, `smoke`. It contains no full
3,000-row or WP4 execution entry point.

## 3. Frozen Parent Evidence

The smoke binds:

- v2 WP3 P0 terminal:
  `WP3_P0_GO_FOR_SMOKE_DESIGN`;
- P0 final result SHA256:
  `6a03448655d0084fe5e55505490c9018dedf79c66609dfd504183eeea9c3d6fe`;
- P0 readiness SHA256:
  `eb4da58d35be349a53aa4580884d23e6ecbb9d534a34c4f19d09769378b7a8f9`;
- P0 independent audit SHA256:
  `af21e2c408bbb5936c1c646b84ac8ddc2dafba8cb53f3f47ac592755e0041d78`;
- P0 renderer rows SHA256:
  `8625f6b074150d4ec099b9e57da00d6b08167b42f25ad95d34b975682e5a7474`;
- P0 smoke plan SHA256:
  `f4354914023a62927931e1423fa4db119cc202b6c002e765b3a79a1bd80509bf`;
- v17 B0 audited detector-health Go and its frozen 3,000 reference rows.

No parent artifact may be modified or regenerated in this stage.

## 4. Frozen Smoke Cohort

`SMOKE_PLAN.jsonl` contains exactly 96 unique rows:

| cohort | rows |
|---|---:|
| `calibration_null` | 32 |
| `independent_test_null` | 32 |
| `positive` | 32 |

The plan contains all 42 mandatory refined-renderer risk rows and all 59
zero-byte gaps. The remaining 54 rows are the P0 structural midpoint
quantiles. Row order and all plan bytes are frozen.

The smoke must not resample, reorder, replace, exclude, or supplement rows.
Selection was completed before score access and must remain score-blind.

## 5. Frozen Detector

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
- offline model access only

## 6. Pre-Model Transaction

After authorization validation but before model import, the runner must:

1. validate protocol, contract, runner, renderer, tests, input manifest, and
   every frozen input byte/size/mode;
2. validate SemStamp and semstamp-data revisions;
3. validate the P0 Go terminal and independent audit;
4. independently rebuild the score-blind smoke plan from P0 renderer rows and
   require byte equality with `SMOKE_PLAN.jsonl`;
5. rematerialize all frozen inputs and require the v17 plan bytes to match;
6. for each selected row, rerun NLTK and the refined renderer;
7. require the resulting P0 structural row to match the frozen P0 row exactly;
8. require all public artifacts to contain no raw text.

Any failure occurs before detector import and terminates as
`WP3_SMOKE_INVALID_OR_INCOMPLETE`.

## 7. Detector Transaction

After all pre-model gates pass:

1. load the frozen model exactly once;
2. derive the frozen 8x8 relation from official code and verify its SHA;
3. for each selected document, embed the original NLTK units in one batch;
4. require all regions to be integers in `[0, 7]`;
5. call official `detect_lsh` through a read-only replay model;
6. require exact consumption of all regions;
7. compute the direct relation-table score;
8. require official/direct Python float equality;
9. require the public score row to equal the corresponding v17 reference row;
10. atomically commit the public row plus sealed regions checkpoint.

The complete 96-row transaction runs twice. Replay 1 must match replay 0
byte-for-byte, including sealed regions.

## 8. Smoke Hard Gates

Smoke Go requires all of:

1. exact authorization and all frozen SHA/size/mode bindings;
2. exactly 96 unique rows, balanced 32/32/32;
3. all 42 mandatory risk rows and 59 zero-byte gaps retained;
4. refined P0 structure exact for 96/96 rows;
5. original NLTK unit bytes exact for 96/96 rows;
6. official/direct score error exactly zero for 192/192 evaluations;
7. v17 regions, hits, hit count, official score, and direct score exact for
   192/192 evaluations;
8. no non-finite score;
9. two public replays byte-identical;
10. two sealed region replays byte-identical;
11. no exclusion, supplementation, generation, or certificate call;
12. one model load and exactly 192 score computations;
13. peak allocated VRAM below 80 percent;
14. model load plus both replays at most 900 seconds;
15. all public artifacts contain no raw text;
16. full replay and WP4 remain not started.

Any failed gate produces `WP3_SMOKE_STOP` and does not authorize a full replay.

## 9. Outputs

An authorized execution may create only:

```text
SMOKE_ROWS_REPLAY0.jsonl
SMOKE_ROWS_REPLAY1.jsonl
sealed/SMOKE_CHECKPOINT.json
HEARTBEAT.json
SMOKE_RESULT.json
LAST_FAILURE.json
```

All JSON/JSONL outputs are canonical and mode `0600`. The checkpoint may
contain regions but never raw text.

## 10. Terminal Semantics

Allowed execution terminals:

- `WP3_SMOKE_GO_FOR_FULL_REPLAY_DESIGN`
- `WP3_SMOKE_STOP`
- `WP3_SMOKE_INVALID_OR_INCOMPLETE`

Smoke Go authorizes only a separate full-replay protocol design. It does not
authorize the 3,000-row detector replay, WP4, or any certificate execution.
