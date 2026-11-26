# SWAN dependency-path pruner terminal report

The deterministic construction gate completed before the review transport interruption.

| Document | Input plans | Prunable | Selected | Words | Construction | Review |
|---|---:|---:|---:|---:|---:|---:|
| c4-validation-1638 | 60 | 11 | 11 | 85 | no | complete |
| c4-validation-1643 | 30 | 5 | 5 | 41 | no | complete |
| c4-validation-1644 | 60 | 7 | 7 | 56 | no | complete |
| c4-validation-1646 | 60 | 14 | 14 | 113 | no | not_completed |
| c4-validation-1651 | 60 | 11 | 11 | 91 | no | not_completed |

- Construction pass: **0/5**.
- Reviews completed: **3/5**; the incomplete quality review is not reported as a 0/5 quality rate.
- API transport: 7 complete, 1 failed/uncertain, 3 not sent; no automatic retry.
- Local AMR parser, S2Match, injection, detection, and attack calls: 0.
- Decision: `stop_dependency_pruner_route` based only on the completed deterministic construction prerequisite.
