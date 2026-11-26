# SWAN Oracle Composition Diagnostic

## Status and scope

This protocol is frozen before computing the pair-merged condition. It is a
retrospective detector-mechanics diagnostic over previously observed SWAN
artifacts, not an independent confirmation experiment.

The source passages are repetitive, sometimes semantically abnormal, and not
natural-quality baselines. Five unrelated source documents are grouped only as
a statistical batch. A batch is not represented as a coherent document.

No result from this diagnostic may be reported as natural-text attack success
rate, true-positive rate, false-positive rate, generation quality, or domain
generalization.

## Question

At a normal aggregate word count, does changing only sentence boundaries
reduce the SWAN bank50 detector statistic when the total lexical token sequence
and the complete frozen cohort are retained?

## Frozen cohort

- Source: all 30 baseline files in `confirmation_three_arm30`.
- Identities: `c4-validation-250` through `c4-validation-279`.
- Inclusion: every document and all 150 sentence slots, including all 13 slots
  whose injection acceptance flag is false.
- Order: ascending numeric row id.
- Batches: six consecutive groups of five documents:
  `250-254`, `255-259`, `260-264`, `265-269`, `270-274`, `275-279`.
- No filtering by injection acceptance, detector score, text quality, or
  historical attack outcome is permitted.

## Three fixed boundary conditions

All merging occurs within each original five-sentence document. No boundary is
merged across documents.

1. `original`: retain all five original sentences per document. Each batch has
   25 detector units. Reuse the frozen baseline observations.
2. `pair`: merge sentences `0+1` and `2+3` using a semicolon after removing only
   the first sentence's terminal punctuation; retain sentence `4`. Each batch
   has 15 detector units. Reuse the unchanged tail observations and compute one
   first local parser/S2Match observation for each of the 60 new pair units.
3. `full`: replace all four internal terminal boundaries with semicolons. Each
   batch has five detector units. Reuse the frozen punctuation-control
   observations from `confirmation_mechanism30`.

The lexical token sequence must be identical in all three conditions. NLTK
sentence tokenization must realize exactly `5`, `3`, and `1` units per source
document.

## Detector and statistics

- AMR parser: the frozen local `amrlib` parser used by the source experiments.
- Template bank: official SWAN bank50.
- Green threshold: maximum S2Match score `>= 0.65`.
- Null rate: `lambda = 0.25`.
- Detection statistic:

  `z = (green - lambda * n) / sqrt(n * lambda * (1 - lambda))`

- Fixed detection rule: `z > 2.33`.
- S2Match is stochastic. The first pair-unit observation is checkpointed and
  never rerun based on its value.
- No generation API or review API call is allowed.

For each batch and boundary condition, report `words`, `n`, `green`, green
rate, `z`, detection status, and the theoretical ceiling `sqrt(3*n)`.

For `pair` and `full`, also report a count-only counterfactual that retains the
original batch green rate while changing only `n`:

`z_count_only = (original_green/original_n - lambda)
                * sqrt(n / (lambda * (1 - lambda)))`

This separates the reduction in detector units from the observed change in
unit-level template matching. It is algebraic, not a text intervention.

## Frozen decision rule

The pair condition is the only previously unobserved primary condition.

The result supports sentence-boundary-sensitive detector mechanics at normal
aggregate length only if:

1. all integrity gates pass;
2. every batch contains 100 to 220 whitespace-delimited words;
3. all six pair count-only counterfactuals remain above `2.33`;
4. at least five of six observed pair batches are at or below `2.33`; and
5. observed pair `z` is below its count-only counterfactual in all six batches.

Otherwise the pair result is inconclusive for this oracle diagnostic.

The historical full-merge endpoint is descriptive context and is not used to
define the primary decision.

## Integrity and leakage audit

The audit must verify:

- exactly 30 source documents, 150 original units, 90 pair units, and 30 full
  units;
- exactly 137 injection-accepted and 13 injection-fallback source slots;
- original cached green counts reconstruct from all 50 saved bank scores;
- source and historical full-merge artifacts match frozen SHA-256 identities;
- pair text has no exact-text overlap with the 120 historical
  `boundary_only` candidates;
- pair and full interventions preserve lexical token order;
- grouping is independent of all detector and acceptance outcomes;
- all summary values reconstruct from immutable checkpoints.

## Recovery and reporting

Parser outputs and pair S2Match vectors are checkpointed separately. Once all
checkpoints exist, a recovery run must complete with network requests, parser
loading, and S2Match computation disabled.

Reports must retain these limitations:

- the source cohort was previously observed;
- the original and full endpoints were known before this protocol;
- only the pair midpoint was unobserved;
- batches combine unrelated topics and are statistical containers only;
- source prose fails natural-quality requirements;
- bank50 uses the historical fixed null and threshold here; no new FPR
  calibration is performed;
- injection fallback slots remain in the denominator;
- the diagnostic cannot establish natural-text robustness or attack efficacy.
