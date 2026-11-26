# SWAN template-specific background calibration preflight

Status: preregistered before computing the new statistic on positive
development, human test, positive holdout, or external attack records.

## Question

Can template-conditional background calibration turn the saved local AMR
alignments into useful document evidence without depending on sentence
boundaries?

This is a defense feasibility preflight. The positive pairs and external
attacks have been used in earlier experiments, so no efficacy endpoint is
described as fully blind.

## Frozen data flow

- Reuse all candidate alignments from `swan_local_multi_instance2`.
- Use only the 250 `human_calibration` documents to estimate background
  distributions and document thresholds.
- Use the 15 `positive_development` pairs to select one rule.
- Do not inspect the new statistic on `human_test`, `positive_holdout`, or
  external attacks unless the development gate passes.
- If the development gate passes, lock the rule before evaluating 250 human
  test documents, 15 positive holdout pairs, and 30 historical attack records.
- Extract new local alignments for the attack records only after locking.
  Reuse their saved AMRs and bank scores; make no API or neural-parser calls.

## Candidate features

For each document and each of the 50 bank templates, take the maximum over all
saved graph/occurrence candidates. Missing candidates have score zero.

The frozen feature grid is:

1. `local_f1`
2. `coverage`
3. `balanced_min = min(coverage, local_precision)`

For each feature, evaluate `top_k` in `{1, 2, 4}`, for nine rules total.

## Template-specific statistic

For template `t`, feature score `x`, and 250 calibration documents, define the
smoothed empirical upper-tail probability

`p_t(x) = min(1, (1 + count(calibration score >= x)) / 250)`.

When scoring a calibration document, exclude that document from the count
(leave-one-out) but retain the same denominator of 250. This fixed,
conservative denominator prevents evaluation records from gaining resolution
solely because they are not members of the calibration set.

For each document, compute `-log(p_t)` for all 50 templates and sum the largest
`top_k` values. Ties are ordered by bank index only for deterministic evidence
display; the statistic is unaffected.

For each rule, sort its 250 leave-one-out calibration statistics. The locked
threshold is the third-largest observed value, and detection uses strict
`statistic > threshold`. Therefore at most 2/250 calibration documents can be
positive, including under ties.

## Development selection and gate

For every rule, apply its calibration-only threshold to the three positive
development representations: four original component graphs, two
deterministic composition graphs, and two merged-reparse graphs.

Select one rule lexicographically by:

1. maximum `min(original detections, reparse detections)`;
2. maximum reparse detections;
3. maximum original detections;
4. maximum composition detections;
5. fewer calibration false positives;
6. feature preference `balanced_min`, `local_f1`, `coverage`;
7. smaller `top_k`.

Proceed only if the selected rule detects at least 8/15 original documents and
8/15 merged-reparse documents. Otherwise write a stop decision and do not
evaluate any held-out or external-challenge endpoint.

## Locked evaluation gates

If development passes, all of the following are required for a positive
feasibility decision:

- human test false positives: at most 5/250;
- positive holdout original detections: at least 12/15;
- positive holdout merged-reparse detections: at least 12/15;
- quality-valid external attacks detected under sentence segmentation: at
  least 18/24.

Deterministic composition and clause-segmented attack results are diagnostics.
Also report recovery among the 23 quality-valid attacks that historically
evaded the calibrated sentence-level SWAN detector.

## Interpretation limits

- The empirical tail model has only 250 calibration documents per template.
- The saved-score prefilter omits templates below 0.50 inferred recall.
- Positive pairs are synthetic and previously observed.
- External attacks are a historical, post-hoc challenge set, not a fresh
  adversarial test.
- Passing establishes feasibility for a larger fresh-corpus study, not
  production detector performance.
