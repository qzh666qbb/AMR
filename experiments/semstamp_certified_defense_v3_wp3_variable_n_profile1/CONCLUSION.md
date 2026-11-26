# SemStamp Certified Defense v3 Variable-N Profile Conclusion

Date: 2026-10-09  
Terminal status: **`V3_VARIABLE_N_PROFILE_READINESS_STOP`**

## Decision

The complete score-blind variable-N profile retained all 3,000 frozen rows and
passed every correctness, topology, memory, storage, and denominator gate.
However, the conservative two-replay upper bound is `77.6151596412`
GPU-hours, above the frozen `72` GPU-hour limit.

This is a Resource Readiness Stop. It does not invalidate the v3 compiled-core
correctness result, and it does not rewrite the earlier v2 Stop. It prohibits
starting a new WP4 or any WP5 baseline certificate under the current protocol.

## Complete Denominator

- rows: `3,000/3,000`;
- cohorts: `1,000/1,000/1,000`;
- refinement-risk rows retained: `42/42`;
- zero-byte gaps retained: `59/59`;
- requested radii: `0..3`;
- distinct target-edge layers solved: `46,501`;
- score, region, threshold, certificate, generation, and provider calls: `0`.

The full rows SHA256 is:

```text
c3a941ce4d8b205090452fc31c290c0b186cf56e8b89ff10f49162dc60c08fb5
```

## Topology and Resource Gates

| Metric | Observed | Gate | Result |
|---|---:|---:|---|
| maximum target-layer pairs | 78,642,945 | <=200,000,000 | Pass |
| maximum radius-union spans | 769,113 | <=2,000,000 | Pass |
| maximum worker RSS | 1,928,069,120 B | <=16 GiB | Pass |
| maximum child RSS | 2,933,714,944 B | <=16 GiB | Pass |
| SHA collision buckets | 0 | 0 | Pass |
| sidecar cap | all pass | <=50 GiB | Pass |

Only plan index `800` exceeded the historical 50M-pair diagnostic. It was also
the maximum for feature texts, feature tokens, pairs, and union spans.

## Exact-Text and Runtime Accounting

Across the complete denominator:

- exact-byte-deduplicated legal feature texts: `67,001,110`;
- deduplicated legal MPNet input tokens: `3,773,876,226`;
- distinct-radius union spans: `122,451,013`;
- native-pruned target-layer pairs: `6,315,999,311`.

Measured/projected one-replay components were:

| Component | Seconds |
|---|---:|
| canonical batch-64 feature projection | 128,650.4240 |
| union-sidecar rate projection | 260.7436 |
| measured union-sidecar construction | 166.7025 |
| measured native-pruned core | 4,702.2697 |
| pair-rate core projection | 6,647.2590 |
| measured all-layer topology | 4,147.2440 |
| inherited model load | 3.2335 |

The two frozen formulas independently produce:

```text
A = 275,524.5962 seconds = 76.5346 GPU-hours
B = 279,414.5747 seconds = 77.6152 GPU-hours
upper bound = max(A,B) = 77.6152 GPU-hours
```

The upper bound exceeds the gate by `5.6152` GPU-hours (`7.80%`). Feature
projection dominates the budget. Batch 128 cannot be substituted: the prior
throughput stage proved that it changes the frozen maximum-workload SemStamp
region array.

## Determinism and Audit

Plan index `800` was replayed twice before the full run. After removing only
timing and RSS fields, both deterministic row artifacts had SHA256:

```text
444ce67db0a89a38ba2cef94dab9b1a1e26770c5ac7134aea95a39ddf30ceef9
```

The three-cohort subset smoke passed `13/13` independent checks.

The full model-free auditor independently recomputed all components, both
runtime formulas, risk-row retention, resource caps, and the terminal:

- checks: `17/17` Pass;
- audit SHA256:
  `ab176ec08c04acb32183771e562e2a73b439330560b5e19e9a9430ee61e52e39`;
- deterministic full-row SHA256:
  `57f566818a0a19276210940440b6c1691c5590e80c1a4795a37ae8bd50e817ea`.

Local and Linux test suites each passed `10/10`.

## Frozen Consequence

The current v3 branch ends here:

1. `new_wp4_authorized_to_freeze_and_execute = false`;
2. `wp5_certificate_authorized = false`;
3. no 3,000-row prefix, sample, radius, target layer, or native-legality rule
   may be removed to cross the budget gate;
4. no batch larger than 64 may be used under this protocol;
5. any further optimization requires a separately frozen version and cannot
   retroactively change this Stop.

