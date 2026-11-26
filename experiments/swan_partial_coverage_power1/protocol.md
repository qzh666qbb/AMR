# SWAN partial-coverage detector-power audit

## Scope

The quality-first C4 cohort contains 12-sentence, 100--220-word passages with
0--6 candidate 7--10-word injection slots. This offline audit tests whether the
previous eight-slot gate is required by the document detector statistic.

No text is generated or modified. No API, neural parser, S2Match, watermark
injection, detection rerun, or attack is permitted.

## Frozen inputs

- Quality and slot identities: all 30 documents in
  `swan_quality_first_windows4`; the primary cohort is its 14 frozen
  quality-passing documents.
- Historical targeted-green sensitivity parameter: 147/150 green original
  units in `swan_oracle_composition1`. This bank50 cohort is low quality and is
  not treated as a transferable estimate.
- Fixed primary detector rule: bank50 reference `lambda=0.25`, strict
  `z>2.33`.
- Calibrated sensitivity rule: bank100 `lambda=52/488` and strict
  `z>2.1265867503525167` from
  `swan_bank100_null_calibration1`.

The bank100 rule is sensitivity analysis only because its preregistered
machine-quality sample-size gate failed. This audit cannot reactivate that
route.

## Complete denominator

All calculations use `n=12`, the complete frozen passage sentence count.
Long, noncandidate sentences remain detector units. For each rule, compute the
smallest integer total green count `k` satisfying:

`(k - lambda * 12) / sqrt(12 * lambda * (1 - lambda)) > threshold`.

For candidate-slot counts `m=0..6`, report:

- total green count required;
- required background-green count if all `m` targets are green;
- whether detection is guaranteed when all targets are green and all
  background units are red;
- the exact binomial null tail for 12 units;
- exact modeled detection probability under independent targeted and
  background units.

## Sensitivity grid

Targeted-unit green probabilities are fixed at
`0.80, 0.90, 147/150, 1.00`. Background probability equals the rule's lambda.
The modeled probability is the exact convolution of:

- `Binomial(m, p_target)`;
- `Binomial(12-m, lambda)`.

These are algebraic sensitivities, not empirical TPR estimates. Independence
is unverified, and the 147/150 targeted rate comes from low-quality bank50
assets. The bank100 sensitivity has no bank100 targeted-green estimate.

## Frozen decisions

The fixed bank50 partial-coverage route may proceed only if at least three
quality-passing passages have enough candidate slots to exceed the fixed
threshold with all targets green and zero background green.

The bank100 sensitivity is reported separately. Even if at least three
passages are algebraically feasible, it must be labeled
`requires_new_bank100_null_validation` and cannot authorize injection because
the earlier bank100 continuation gate failed.

## Audit and recovery

An independent audit reconstructs every z-score, integer threshold, binomial
probability, source identity, and cohort aggregate from frozen inputs. Recovery
must preserve stable hashes with network, parser loading, S2Match, and API
access unavailable.
