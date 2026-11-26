# SWAN deterministic-AMR composition decomposition

| Condition | Accepted target median | Target green | Bank green units |
|---|---:|---:|---:|
| Original constituents | 0.8197 | 108/108 | 117/120 |
| Deterministic composition | 0.4502 | 0/108 | 11/60 |
| Merged-text reparse | 0.5200 | 8/108 | 14/60 |

- Composition minus original median document difference: **-0.3889** (one-sided sign p=9.31323e-10).
- Reparse minus composition median document difference: **0.0599** (one-sided sign p=0.99997).
- Decision: `composition_dilution_only`.
- No API, parser, generation, injection, or attack call was run.
