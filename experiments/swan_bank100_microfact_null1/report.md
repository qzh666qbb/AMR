# SWAN bank100 matched-form microfact machine-null replication

Quality-valid machine documents: **0/30**. Joint continuation gate: **failed**.

| Gate | Passed |
|---|---:|
| Structure | 0/30 |
| Standalone style | 9/30 |
| Source factuality | 29/30 |
| Atomicity and self-containment | 29/30 |

| Detector rule | Detected | Conditional machine FPR |
|---|---:|---:|
| Frozen calibrated rule | 0/0 | n/a |
| Fixed lambda=.25, z>2.33 | 0/0 | n/a |

- Bank100 count-feasible at 0.75: **0/0** (n/a).
- API calls: **91**; local parser sentences: **0**; S2Match calls: **0**.
- No watermark injection, attack, TPR, or ASR was run.
- Decision: `stop_bank100_matched_form_route`.
