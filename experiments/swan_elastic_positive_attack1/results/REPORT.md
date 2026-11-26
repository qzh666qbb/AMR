# SWAN Elastic Positive And Boundary Attack Evaluation

Status: `complete`

## Main 30-Document Confirmation Set

| Metric | Value |
|---|---:|
| Baseline positive detection | 28/30 |
| Baseline detection among historical positives | 27/29 |
| Boundary attack detected | 27/30 |
| Robust survival given baseline detected | 27/28 |
| Evasion given baseline detected | 1/28 |

## Cohort Rates

| Cohort | Detected | Rate | Median p | Median statistic | Scope |
|---|---:|---:|---:|---:|---|
| confirmation_baseline_positive | 28/30 | 0.933333 | 0.000999 | 0.276532 | global_fallback:30 |
| confirmation_boundary_attack | 27/30 | 0.900000 | 0.001998 | 0.155683 | global_fallback:30 |
| normal_length_boundary_case | 4/4 | 1.000000 | 0.001742 | 0.344975 | bucket:4 |

## Normal-Length Boundary Case

| Condition | Detected | p-value | Statistic | Units | Scope |
|---|---:|---:|---:|---:|---|
| C0 | true | 0.001742 | 0.344975 | 20 | bucket |
| R0 | true | 0.001742 | 0.344975 | 20 | bucket |
| R1 | true | 0.001742 | 0.344975 | 20 | bucket |
| R4 | true | 0.001742 | 0.344975 | 20 | bucket |

## Boundary

This run uses the frozen formal calibration artifact only for inference. It does not refit the empirical Null or select attack candidates by the new detector result. The 30-document confirmation set is short text and therefore uses global fallback calibration because the formal Null has no 0-80 word bucket samples.

## Artifacts

- input_manifest_sha256: `753f282116dd0821de6b1a477afcb83b4506d2a7c8d4e86f4c76ad3fbec8aa2e`
- runtime_manifest_sha256: `7b9ab3067bb91d9eb49aff55a4d4afaf08069935b517c37041992ebec0759825`
- evaluation_input_rows_sha256: `544c2251c0beeb8096ec01595e07d58509c500abd720b76bae0eec90f196e134`
- evaluation_result_rows_sha256: `5bb685f26ad02d898c1c2e31afa282bbdcc1fedc5bb2cdc133d827e7eb880ab7`
- calibration_artifact_sha256: `a739d390819e65b22fd153ad363490076f08a4e1181fe40b348e9ed8665f7c7d`
