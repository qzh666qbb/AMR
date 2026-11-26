# SWAN Elastic Formal 1% Null Calibration

Status: `complete`

## Independent FPR

| Metric | Value |
|---|---:|
| Target alpha | 0.0100 |
| False positives | 6/1000 |
| Observed FPR | 0.006000 |
| Exact 95% CI lower | 0.002205 |
| Exact 95% CI upper | 0.013013 |
| Exact one-sided 95% upper | 0.011808 |

The independent test cohort was not used to fit or modify the calibration artifact.

## PENMAN Audit

| Cohort | Documents with warnings | Spans with warnings | Graph valid | Round-trip valid |
|---|---:|---:|---:|---:|
| Calibration | 105/1000 | 162/37232 | 37232/37232 | 37232/37232 |
| Independent test | 114/1000 | 201/37276 | 37276/37276 | 37276/37276 |

Warnings are retained per AMR span. Any structurally invalid or non-round-trippable graph would stop the run before statistical finalization.

## Reproducibility

- Input manifest SHA256: `59e430ed2b71235f78cbffde242d8e855710a404b84243e4268183d73fb986ce`
- Calibration artifact SHA256: `a739d390819e65b22fd153ad363490076f08a4e1181fe40b348e9ed8665f7c7d`
- Calibration rows SHA256: `1e952a3d497540322729a7291b2e8dbd571c2b6bbd1e733c13f5f236dd27da02`
- Independent test rows SHA256: `aa8c773d84f203a48126f03496d08799dbc600645203e0570ecab9d8e6ef1d19`
