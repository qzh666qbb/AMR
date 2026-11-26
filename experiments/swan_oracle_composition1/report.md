# SWAN oracle composition diagnostic

This is a retrospective detector-mechanics diagnostic. The batches are not coherent natural documents, and the result is not ASR, TPR, or FPR.

| Batch | Words | Accepted | Original n/g/z | Pair n/g/z | Pair count-only z | Full n/g/z |
|---|---:|---:|---:|---:|---:|---:|
| batch-00 | 181 | 24/25 | 25/24/8.198 | 15/7/1.938 | 6.350 | 5/0/-1.291 |
| batch-01 | 146 | 24/25 | 25/25/8.660 | 15/7/1.938 | 6.708 | 5/0/-1.291 |
| batch-02 | 144 | 22/25 | 25/25/8.660 | 15/6/1.342 | 6.708 | 5/0/-1.291 |
| batch-03 | 144 | 21/25 | 25/23/7.736 | 15/6/1.342 | 5.993 | 5/0/-1.291 |
| batch-04 | 145 | 23/25 | 25/25/8.660 | 15/11/4.323 | 6.708 | 5/0/-1.291 |
| batch-05 | 167 | 23/25 | 25/25/8.660 | 15/7/1.938 | 6.708 | 5/0/-1.291 |

- Batch words: 144--181.
- Pair batches at or below z=2.33: **5/6**.
- Pair count-only counterfactuals above z=2.33: **6/6**.
- Pair observed z below count-only counterfactual: **6/6**.
- Integrity gate: **passed**.
- Frozen decision: `supports_oracle_boundary_sensitivity`.
- New resources: 60 local parser units, 3000 saved S2Match observations, 0 API calls.

The historical full-merge endpoint is descriptive only. Source quality and prior observation prevent natural-text or independent-confirmation claims.
