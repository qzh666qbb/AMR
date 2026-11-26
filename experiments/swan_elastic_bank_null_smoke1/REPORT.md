# SWAN Elastic Bank100 + Empirical Null Engineering Smoke

Date: 2026-10-13

## Scope

This run verifies the target-free Bank scorer, lattice detector, persistent
AMR cache, empirical Null artifact, fingerprint guard, and calibrated
detection CLI. It does not estimate FPR, TPR, ASR, or robustness.

## Frozen Inputs

| Item | SHA256 |
|---|---|
| Bank100 | `7e51393dacc5473ac9b3d96a12ba2a2591503432277ede174a125864e755a777` |
| C4 source manifest | `61ec14e2f432fce87259a224e355b176ef5d41a9359195dfdaf67812926aecb7` |
| Bank scorer code | `4becd9a7f0b73839ccadb9fe3b917352388eab7ce12c4a4d511bc01889569586` |
| Bank detector code | `7d8f408e1ca2bda8531f5625bcb2eaa555050911a4bea3a9a3afa28cc5b8aad1` |
| Null calibration code | `0fd1185003ad4c881b40fc730649ea8fd7e2e0547570eb5d5cf68df240e994a6` |

Parser fingerprint:
`amrlib:a6bb135d6884fca45d0c7ea9f22fc6aa7f9349d3c4672bba115b402a5d707c08`.

## Verification

- Local and RTX 3090: 12/12 related tests passed.
- Bank self-match: 100/100 templates scored 1.0.
- Official Bank100 raw positives: 498/505 scored at least 0.75; mean
  0.974635 and median 1.0.
- RTX 3090 target-free detector: cold 5.565 s, cache warm 0.117 s;
  outputs matched exactly.
- Real Null smoke: first two frozen C4 sources, 413 unique spans.
- Null statistics: `-1.349950993075673`, `-0.9897721590314993`.
- Cache replay: 413 hits, 0 misses, 0 parser calls; artifacts were equal
  except for `created_at`.
- Calibrated CLI completed with all detector, Bank, and Parser fingerprints
  matched.

Artifacts:

| File | SHA256 |
|---|---|
| `NULL_ARTIFACT.json` | `bf2abb074c3b2bfaa6a5723b1d548bc1cb4d452438b3a61d7be1dd63cf12939b` |
| `NULL_ARTIFACT_REPLAY.json` | `8c63c9ab384ca4bc6a2be1ce9d0a13e1f34cd73ee9a0cab6dbf2044eece875b0` |
| Remote SQLite cache | `4969c7d59ba15c17f3e8b14f435c7232b0297c7d28c8723a25a087ceec383fa3` |

## Boundaries

With `n=2`, the minimum resolvable finite-sample p-value is `1/3`. The
artifact is therefore an engineering smoke artifact only.

The real parser emitted recoverable PENMAN warnings for some long or
soft-boundary spans. Formal calibration requires explicit warning and graph
validity accounting before samples can enter the statistical analysis.

At 1% significance, at least 99 Null samples are needed merely to make
`p=0.01` resolvable. This mathematical lower bound does not replace power
analysis, length-distribution coverage, or an independent FPR holdout.
