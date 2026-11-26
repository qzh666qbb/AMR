# SWAN sequential microfact construction preflight

Quality-valid documents: **0/5**; quality plus graph-scale pass: **0/5**.

| Gate | Passed |
|---|---:|
| Structure | 0/5 |
| Standalone style | 0/5 |
| Source factuality | 0/5 |
| Atomicity and self-containment | 0/5 |
| Graph scale among allocated documents | 0/5 |

| Document | Quality | Scale-compatible | Median triples | Graph | Joint |
|---|---:|---:|---:|---:|---:|
| c4-validation-1638 | no | n/a/n/a | n/a | no | no |
| c4-validation-1643 | no | n/a/n/a | n/a | no | no |
| c4-validation-1644 | no | n/a/n/a | n/a | no | no |
| c4-validation-1646 | no | n/a/n/a | n/a | no | no |
| c4-validation-1651 | no | n/a/n/a | n/a | no | no |

- API calls: **86**; local parser sentences: **0**; S2Match calls: **0**.
- No watermark injection, detection, attack, TPR, FPR, or ASR was run.
- Decision: `stop_sequential_microfact_route`.
