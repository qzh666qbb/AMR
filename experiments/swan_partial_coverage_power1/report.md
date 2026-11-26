# SWAN partial-coverage detector-power audit

| Rule | Total green required in 12 | Quality documents guaranteed | Decision |
|---|---:|---:|---|
| Fixed bank50 reference | 7 | 0/14 | `stop_fixed_partial_coverage_route` |
| Calibrated bank100 sensitivity | 4 | 3/14 | `requires_new_bank100_null_validation` |

All calculations retain the complete 12-sentence detector denominator.
The bank100 row is sensitivity analysis and cannot authorize injection.
No API, parser, S2Match, detector rerun, injection, or attack was run.
