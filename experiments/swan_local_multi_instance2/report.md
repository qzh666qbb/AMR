# SWAN local multi-instance evidence preflight

Decision: `stop_current_local_multi_instance_rule`.

This is a defense feasibility preflight on previously observed, low-quality positive assets, not a production TPR estimate.

## Locked rule

- Rule: `c0.90-p0.90-n3-o0.00`
- Document evidence threshold: 4

## Locked endpoints

| Endpoint | Result | Gate |
|---|---:|---:|
| Human test false positives | 0/250 | <=5/250 |
| Original four-graph recovery | 1/15 | >=12/15 |
| Merged-reparse two-graph recovery | 0/15 | >=12/15 |
| Deterministic-composition recovery | 0/15 | diagnostic |

No generation API, neural parser, injection, or attack calls were made.
