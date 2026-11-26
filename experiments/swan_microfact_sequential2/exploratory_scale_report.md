# Sequential microfact post-hoc AMR graph-scale diagnostic

This analysis does not change the parent experiment's 0/5 quality result or stop decision.

| Document | Scale-compatible | Median triples | Compatible templates mean | 10/15 |
|---|---:|---:|---:|---:|
| c4-validation-1638 | 1/15 | 34.0 | 11.733 | no |
| c4-validation-1643 | 5/15 | 25.0 | 36.867 | no |
| c4-validation-1644 | 9/15 | 18.0 | 51.933 | no |
| c4-validation-1646 | 7/15 | 23.0 | 37.600 | no |
| c4-validation-1651 | 2/15 | 30.0 | 15.533 | no |

- Under 7 words: **1/1** (100.0%) scale-compatible.
- Strict 7--10 words: **16/24** (66.7%) scale-compatible.
- Over 10 words: **7/50** (14.0%) scale-compatible.
- Documents reaching 10/15: **0/5**.
- Exploratory gate: **failed**.
- New local parser calls: **75**; new generation, review, S2Match, watermark, detector, and attack calls: **0**.
- Decision: `graph_scale_does_not_support_advancement`.
