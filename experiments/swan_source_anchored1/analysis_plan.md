# Analysis Plan

Date: 2026-09-19

## Feasibility gates

Pilot and main denominators include every fixed source allocation. Structural
and quality attrition are reported separately. Missing endpoints are
`not_estimated`, never zero.

- Pilot: 8/8 terminal; structure at least 6; dual-human baseline quality at
  least 6; at least one dual-human-qualified C2.
- Gate A: at least 320/500 dual-human baseline-quality documents.
- Gate C: C2 constructed for at least 80% of Gate A.
- Gate D: C2 pair quality at least 80% of constructed C2 and at least 200
  common quality-qualified C0--C4 pairs.
- Gate B: C0 TPR at least 0.80 after independent calibration.
- FPR gate: for every condition, at least 400 independent human test items
  and a one-sided 95% upper confidence bound no greater than 0.03.

Failure of an earlier gate stops dependent analyses without changing
thresholds, denominators, source counts, or prompts.

## Confirmatory tests

For the same ordered common source cohort:

| ID | Contrast | Endpoint | Direction |
|---|---|---|---|
| H1 | C0 minus C1 | paired detected status | positive |
| H2 | C0 minus C2 | paired detected status | positive |
| H3 | C4 minus C2 | paired detected status | positive |

Use one-sided exact McNemar tests with Holm correction over H1--H3. H2 also
requires a net loss of at least 0.10. A detection is `z > threshold`; ties are
not detections. Each condition receives its own threshold from independent
calibration.

Report paired source-bootstrap 95% intervals with 20,000 draws for z-score,
green rate, and mean maximum Bank50 S2Match. The source is the resampling
unit. Report official threshold 2.33 only as a secondary analysis.

## Mechanism

Mechanism evidence uses only parser-produced `R(s)` and actual detector input
`T(R(s))`. For every detection unit save all 50 Bank50 precision, recall, and
F1 values. Compare C3 minus C2 mean maximum score and green rate, with Holm
correction over these two secondary endpoints. Synthetic composed graphs
remain implementation diagnostics and cannot satisfy the mechanism claim.

## Branches

- A: Gate B, FPR, H2 effect, mechanism direction, and oracle recovery pass.
- B: quality/FPR and behavioral gates pass, but the preregistered mechanism
  package does not.
- C: feasibility, baseline detection, or FPR gate fails.

Branch assignment is recomputed from frozen evidence. It cannot be
hand-entered or replaced by a more favorable exploratory result.
