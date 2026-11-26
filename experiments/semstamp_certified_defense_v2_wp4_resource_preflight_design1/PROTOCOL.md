# SemStamp Certified Defense v2 - WP4 Resource Preflight Protocol

Version: v1.0
Date: 2026-10-08
Stage: WP4 score-blind resource preflight
Status: **Frozen design; execution is not authorized.**

## 1. Purpose

WP4 answers one engineering question only:

> Can the complete frozen 3,000-row refined-atom workload for radii 0 through
> 3 remain inside the already validated factorized-core, storage, and
> two-replay RTX 3090 budget?

WP4 is not a certificate run. It does not load SBERT weights, compute LSH
regions, relation hits, detector scores, thresholds, FPR, TPR, witnesses, or
generation outputs.

## 2. Authorization Boundary

This design does not authorize execution. Before importing the tokenizer,
NLTK, NumPy, the refined renderer, or any topology implementation, the runner
must require a separate `EXECUTION_AUTHORIZATION.json` bound exactly to:

- this protocol, contract, runner, and input-manifest SHA256;
- the terminal WP3 full-replay result SHA256;
- exactly 3,000 ordered rows and radii `0,1,2,3`;
- exactly one score-blind topology pass used to project two future replays;
- RTX 3090, driver `595.80`, CUDA device `0`, and the frozen budget;
- `sbert_load_authorized=false`;
- `detector_score_authorized=false`;
- `certificate_authorized=false`;
- `wp5_authorized=false`.

`EXECUTION_AUTHORIZATION.json` must be absent during design audit. An
interrupted execution may resume only with a separate
`RESUME_AUTHORIZATION.json` bound to the exact completed row-file SHA256,
completed prefix length, original authorization SHA256, and next attempt
index.

## 3. Frozen Parent Evidence

The design binds the terminal:

```text
WP3_FULL_REPLAY_GO_FOR_WP4_DESIGN
```

and the following primary evidence:

- WP3 final result SHA256:
  `b51733c497713389ca91c7e14b4313f44c9ae94d19e40d5be88e9292be0a0951`;
- WP3 execution audit SHA256:
  `1ced8396070eabdac75f40ebac1d34d5a38229e7bf93f44a916e23eeb1dc91a2`;
- v2 P0 renderer rows SHA256:
  `8625f6b074150d4ec099b9e57da00d6b08167b42f25ad95d34b975682e5a7474`;
- v6 SemStamp workload profile SHA256:
  `4701a4b6d77f2d0c20e189853ec896d70ac205df05659ee38e576b5010119f6d`;
- v18 P0 readiness SHA256:
  `bee8324acf47e7772f7628127082159d73d6d0040f9b0c7f1a95fe64efdf0d56`.

The v18 terminal remains `b1_readiness_stop`. WP4 may cite it as historical
resource evidence but may not relabel it as a successful run.

## 4. Frozen Denominator and Topology

The denominator is exactly:

| cohort | rows | plan indices |
|---|---:|---:|
| `calibration_null` | 1,000 | `0..999` |
| `independent_test_null` | 1,000 | `1000..1999` |
| `positive` | 1,000 | `2000..2999` |

Every row must reproduce its frozen raw SHA256, NLTK unit count, refined atom
count, original boundaries, topology SHA256, and byte reconstruction SHA256.
All 42 refinement-risk rows and all 59 zero-byte gaps remain present.

For each row, construct all-allowed topology for effective radii
`min(b, |B0|)`, `b=0,1,2,3`. Candidate spans are the exact query set emitted
by the frozen v6 factorized core. Native legality is then computed for every
maximum-radius candidate span using the frozen MPNet tokenizer:

```text
add_special_tokens=True
truncation=False
return_attention_mask=False
return_token_type_ids=False
native_token_count <= 512
```

The tokenizer input is exactly `render_unit(start, end)`. No normalization,
trimming, alternate segmenter, or score-derived pruning is allowed. Pruned
topology is recomputed from this mechanical legality table.

## 5. Resource Projection

The runner reads the 12 frozen SemStamp RTX 3090 provider profiles. For each
document and each rate field, it selects the slower adjacent atom-count
anchor, including endpoint extrapolation. The projected components are:

```text
feature_seconds = maximum_radius_legal_input_tokens
                  * feature_seconds_per_input_token
sidecar_seconds = sum(distinct_radius_pruned_spans)
                  * sidecar_seconds_per_span
core_seconds    = sum(distinct_radius_pruned_pairs)
                  * core_seconds_per_pair
```

The conservative two-replay projection is:

```text
2 * (measured_score_blind_topology_seconds
     + feature_seconds
     + sidecar_seconds
     + core_seconds)
+ maximum_historical_model_load_seconds
```

The model-load term is arithmetic inherited evidence only. WP4 does not load
the model.

Mode-5 sidecar bytes are projected exactly as:

```text
92 + 9 * pruned_span_count + legal_span_count
```

Peak scratch projection is:

```text
maximum_sidecar_bytes
+ maximum_all_allowed_topology_dump_bytes
+ 1 GiB safety reserve
```

where topology dump bytes are `92 + 10 * all_allowed_span_count`.

## 6. Hard Gates

WP4 Go requires all of:

1. 3,000/3,000 rows completed in frozen order;
2. exact cohort counts and no exclusion, supplementation, or reordering;
3. 42/42 refinement-risk rows and 59/59 zero-byte gaps retained;
4. every frozen P0 structural identity reproduced exactly;
5. all candidate spans checked for native legality;
6. per-document all-allowed and pruned spans each `<=2,000,000`;
7. per-document all-allowed and pruned pairs each `<=50,000,000`;
8. maximum projected sidecar `<=50 GiB`;
9. projected peak scratch `<=15 GiB`;
10. observed free disk at execution start is at least projected peak scratch
    plus a `5 GiB` reserve;
11. conservative two-replay projection `<=72 GPU-hours`;
12. selected device is exactly one `NVIDIA GeForce RTX 3090`, driver
    `595.80`, with at least `24,576 MiB`;
13. no SBERT weight read/load, CUDA initialization, region, hit, detector
    score, threshold, certificate, generation, or WP5 call;
14. public outputs contain no raw text.

The historical 5M external-pair line remains diagnostic only. The validated
factorized-core hard limits remain 2M spans and 50M pairs.

If either 50M pair gate fails, the result is a core-cap Readiness Stop.
Raising 50M requires a separate new-core correctness and maximum-scale
validation before any new WP4 design. This runner cannot override the cap.

## 7. Failure Semantics

Allowed execution terminals are:

- `WP4_RESOURCE_PREFLIGHT_GO_FOR_WP5_DESIGN`;
- `WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP`;
- `WP4_RESOURCE_PREFLIGHT_READINESS_STOP_BUDGET`;
- `WP4_RESOURCE_PREFLIGHT_INVALID_OR_INCOMPLETE`.

A Go authorizes only a separate WP5 design. It does not authorize WP5,
SBERT, detector scoring, or certificate execution.

Any missing authorization, binding mismatch, non-prefix resume, input drift,
unknown count, incomplete denominator, non-finite projection, or resource
inventory mismatch fails closed. No failed row may be removed or replaced.

## 8. Outputs

An authorized execution may create only:

```text
PREFLIGHT_ROWS.jsonl
sealed/PREFLIGHT_TIMINGS.jsonl
PREFLIGHT_RESULT.json
HEARTBEAT.json
LAST_FAILURE.json
EXECUTION.lock
```

All JSON and JSONL outputs are canonical, mode `0600`, and omit raw text.
Authorization files are separately issued inputs and are never generated by
the runner.
