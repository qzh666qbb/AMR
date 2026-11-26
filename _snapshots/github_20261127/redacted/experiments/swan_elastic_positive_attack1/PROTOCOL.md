# SWAN Elastic Positive And Boundary Attack Protocol

Status: `complete`

## Purpose

Use the frozen formal 1% empirical calibration from
`experiments/swan_elastic_formal_null1/results/CALIBRATION.json` to evaluate
positive detection and sentence-boundary attack robustness. This run does not
refit the empirical Null and does not select attack candidates by this detector.

## Inputs

- `confirmation_three_arm30`: 30 completed baseline positives.
- `confirmation_three_arm30`: one frozen `boundary_only` no-feedback
  quality-valid attack candidate per prompt, 30 total.
- `swan_normal_length_boundary_location1`: C0/R0/R1/R4 normal-length boundary
  case study, 4 total.

Frozen files:

| Artifact | Rows | SHA256 |
|---|---:|---|
| `INPUT_MANIFEST.json` | - | `753f282116dd0821de6b1a477afcb83b4506d2a7c8d4e86f4c76ad3fbec8aa2e` |
| `inputs/evaluation_rows.jsonl` | 64 | `544c2251c0beeb8096ec01595e07d58509c500abd720b76bae0eec90f196e134` |
| formal `CALIBRATION.json` | 1000 Null rows | `a739d390819e65b22fd153ad363490076f08a4e1181fe40b348e9ed8665f7c7d` |

## Runtime

Remote host:

```bash
[REDACTED]:23
```

Remote repo:

```bash
/workspace/swan-elastic-reconstruct
```

Command:

```bash
.venv/bin/python -u -m src.core.positive_attack_evaluation run \
  --output-root experiments/swan_elastic_positive_attack1 \
  --cache-db build/formal_positive_attack_v1.db \
  --device cuda \
  --model-batch-size 16 \
  --request-batch-size 128 \
  --document-batch-size 8 \
  --max-boundary-hops 3 \
  --max-span-words 80 \
  --score-center 0.65 \
  --green-threshold 0.75 \
  --alpha 0.01
```

Fingerprints:

- Bank: `swan-bank-scorer:2962c5bdb5d773d7bb38b7fcf0f530da2492b0aaeb5891377815758d938ecd12`
- Bank SHA256: `7e51393dacc5473ac9b3d96a12ba2a2591503432277ede174a125864e755a777`
- Detector: `swan-bank-detector:74233cbd97fd742fd245055368028875a7096debf9a7ef5a0685fb4394b4818e`
- Parser: `amrlib:a6bb135d6884fca45d0c7ea9f22fc6aa7f9349d3c4672bba115b402a5d707c08`

## Results

Main 30-document confirmation set:

| Metric | Result | Rate |
|---|---:|---:|
| Baseline positive detection | 28/30 | 0.933333 |
| Baseline detection among historical positives | 27/29 | 0.931034 |
| Boundary attack detection | 27/30 | 0.900000 |
| Robust survival given baseline detected | 27/28 | 0.964286 |
| Evasion given baseline detected | 1/28 | 0.035714 |

The only evaded group under the baseline-detected denominator is
`c4-validation-252`.

Normal-length boundary case:

| Condition | Detected | p-value | Statistic | Units | Scope |
|---|---:|---:|---:|---:|---|
| C0 | true | 0.001742 | 0.344975 | 20 | bucket |
| R0 | true | 0.001742 | 0.344975 | 20 | bucket |
| R1 | true | 0.001742 | 0.344975 | 20 | bucket |
| R4 | true | 0.001742 | 0.344975 | 20 | bucket |

The 30-document confirmation set is short text and uses
`scope=global_fallback` because the frozen formal Null has no 0-80 word bucket
samples. The normal-length case uses bucket calibration.

## PENMAN Audit

| Cohort | Span Records | Graph Valid | Round-trip Valid | Warning Spans |
|---|---:|---:|---:|---:|
| confirmation baseline | 327 | 327 | 327 | 2 |
| confirmation boundary attack | 284 | 284 | 284 | 0 |
| normal-length boundary case | 228 | 228 | 228 | 0 |

The two baseline warnings are recoverable PENMAN layout warnings. No AMR graph
validity or encode/decode round-trip failure occurred.

## Output Artifacts

| Artifact | Rows | SHA256 |
|---|---:|---|
| `RUNTIME_MANIFEST.json` | - | `7b9ab3067bb91d9eb49aff55a4d4afaf08069935b517c37041992ebec0759825` |
| `results/evaluation_rows.jsonl` | 64 | `5bb685f26ad02d898c1c2e31afa282bbdcc1fedc5bb2cdc133d827e7eb880ab7` |
| `results/RESULT.json` | - | `0be534acc92eaaf206c7feba374a0db78f53417b5634c0c81e9318681c9f54d8` |
| `results/REPORT.md` | - | `b8b4928a9a1e0e974a99e9370d4e01c2a3efdd8a5ebaa28fa4b05f40e9cbcebd` |

Local verification confirmed:

- local and remote SHA256 values match for all output artifacts;
- input and output row IDs match exactly in order;
- all 64 output rows contain calibration p-values and detection statistics;
- the input manifest and final result point to the frozen calibration SHA256
  above.
