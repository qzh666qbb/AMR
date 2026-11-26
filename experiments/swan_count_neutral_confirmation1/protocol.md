# Count-neutral SWAN boundary confirmation protocol

## Question

On the independently collected, normal-length, quality-qualified SWAN main
cohort, does moving one merged sentence boundary to a different location
change detection while the lexical sequence and detector-unit count remain
fixed?

This protocol is frozen before the DeepSeek confirmation main cohort exists.
It does not permit selection from detector scores.

## Positive cohort and full denominators

- Upstream source:
  `experiments/swan_positive_deepseek_confirmation1`.
- Include all 30 allocated main identities in the attrition table.
- A document can enter A/B detection only after all 16 injection slots pass,
  the 100--220 word and 16-unit structural gate passes, and both independent
  blind reviewers pass it.
- Generation, quality, construction, parser, and baseline-detection failures
  remain visible in their respective denominators.
- Pilot documents are never test observations.

DeepSeek is a non-equivalent generation backend. Results cannot be described
as an official Claude-model replication.

## Detector-blind A/B construction

For each qualified 16-sentence document, enumerate boundaries between
adjacent sentences. A boundary is usable only when:

1. the left sentence ends in exactly one period and the right sentence starts
   with an uppercase alphabetic character;
2. both sentences contain at least four lexical tokens;
3. spaCy identifies a finite root and an explicit subject in both sentences;
4. replacing only the left terminal period with a semicolon makes NLTK recover
   those two sentences as one unit.

Enumerate all pairs of usable boundary indices whose distance is greater than
one. Select one pair and its A/B orientation using
`SHA256("swan-count-neutral-confirmation1:boundaries:" + allocation_id + ":" +
text_sha256)`. No AMR, S2Match, green count, z score, or detector output is
available to selection.

- Variant A replaces only the period at boundary a with a semicolon.
- Variant B restores a and replaces only the period at boundary b with a
  semicolon.
- Both variants must contain exactly 15 NLTK detector units.
- A and B must have exactly the same case-sensitive lexical sequence, lexical
  order, and punctuation-character multiset.
- Therefore A to B is exactly one split and one non-overlapping merge.

A qualified document with fewer than two nonadjacent usable boundaries is a
construction failure and remains in the 30-document denominator. Rules cannot
be relaxed after observing coverage.

## Human controls

Allocate 500 independent C4 human controls before detection:

- dataset revision
  `1588ec454efa1a09f29cd18ddd04fe05fc8653a2`;
- `realnewslike` train shard 10 of 512;
- one window at most per source row;
- first eligible 16-sentence, 100--220 lexical-word window in sentence-start
  order;
- the same usable-boundary, pair-selection, A/B orientation, and invariants as
  positives;
- normalized window text, raw source text, and URL identities must be absent
  from the complete pre-allocation history snapshot and earlier controls;
- first 250 selected controls are calibration and next 250 are independent
  test controls.

Control preparation may issue one public C4 request. It makes no generation
API, parser, S2Match, or detector call.

## Frozen detector

- Official SWAN bank: 50 templates.
- Frozen local AMR parser and tokenizer.
- Each A/B unit is parsed once, normalized, transformed to a template AMR, and
  scored against all 50 bank templates.
- Green unit rule: maximum bank S2Match `>= 0.65`.
- Null green probability: `0.25`.
- Document statistic:
  `z = (green - 0.25*N) / sqrt(N*0.25*0.75)`.
- Here `N=15` in every A and B observation.
- S2Match randomness is deterministically seeded per record, arm, unit, and
  bank template.
- Official public threshold `z > 2.33` is always reported.

Detection is checkpointed per document. No API credential is accepted by this
runner.

## Calibration and test

After all 250 calibration controls are detected, choose one common A/B
threshold. Starting at `2.33`, select the smallest attainable threshold for
which strict exceedance has empirical FPR at most 1 percent in each
calibration arm. Positive outputs and human test outputs are not read during
threshold selection.

Freeze that threshold, then require complete detection for:

- all constructed quality-positive A/B pairs; and
- all 250 human test A/B pairs.

Report:

- all attrition denominators;
- calibration and independent-test FPR for A and B;
- positive TPR for A and B under both public and calibrated thresholds;
- paired green-count and z differences;
- A-detected to B-not-detected transitions;
- B-not-detected to A-detected reverse transitions;
- exact paired sign/McNemar-style binomial probability and Wilson intervals.

The calibrated detector is considered externally valid only when empirical
test FPR is at most 5 percent in each arm. A directional count-neutral attack
claim additionally requires more A-to-B losses than B-to-A gains with
one-sided exact `p <= 0.05`. Otherwise the result is reported as null,
inconclusive, or a detector-calibration failure without changing the protocol.

## Mechanism decomposition

Mechanism analysis uses every constructed quality-positive pair, independent
of whether A was detected.

For each merged boundary in each arm:

1. recover the two separate component raw AMRs from the opposite arm;
2. combine them deterministically under a `multi-sentence` root;
3. transform the combined graph through the frozen SWAN template path;
4. use the saved merged-unit AMR as the merged-text neural reparse;
5. score original component, deterministic composition, and merged-text
   reparse against each component's injected target template;
6. retain precision, recall, and F1 for five deterministically seeded repeats.

This stage makes no generation API call and no new parser call. It separates
whole-graph composition effects from neural reparse effects on the same final
cohort.

## Stopping and tuning

No construction, detector, threshold, or mechanism rule may be changed after
its upstream output is observed. A failed gate is a result. Any modification
requires a new experiment name, new unseen positive and control sources, and
a new preregistration; it cannot be called a continuation of this
confirmation.
