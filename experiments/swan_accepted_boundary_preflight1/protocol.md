# Accepted-Only SWAN Boundary Preflight

Date: 2026-09-21

## Purpose

Continue from the frozen accepted-only positive baseline without changing its
selection or detection. Test the available one-boundary merge and audit
whether the standard count-neutral boundary exchange can be constructed.
Also run a separate boundary-location control that preserves detector-unit
count. The location control is auxiliary and must not be relabeled as the
standard `C2` intervention.

## Locked upstream evidence

The only watermark inputs are the 20 unique sentences in
`swan_accepted_baseline_preflight1`. Every sentence has frozen evidence for
`accepted=true`, `fallback=false`, target score at least 0.75, and a matching
final generation trace. The upstream manifest, inputs, detection, and
protocol files are bound by SHA-256 before this experiment is prepared.

No source article, sealed source file, generation API, detector score, or
attack result may influence construction.

## Standard conditions

- `C0`: the two frozen all-period documents and their existing detection.
- `C1`: replace the first linguistically eligible period with a semicolon.
  This preserves the case-sensitive word-token sequence and character length
  while reducing the Punkt detector-unit count from 10 to 9.
- `C2`: use the frozen `final1_v1` merge-plus-natural-split algorithm. A
  document is constructible only when a different source sentence contains a
  comma or semicolon whose two sides are independently complete clauses.
- `C3` and `C4`: available only when `C2` is constructed.

Construction status is frozen before any new detection. A failed `C2` is
reported as a construction failure, not as an attack score.

## Count-neutral location control

Build two new ten-sentence compositions from the same 20 accepted sentences.
Use the two allocation groups containing at least three complete declarative
sentences as anchors. Within each anchor, place complete sentences first in
slot order and incomplete sentences second in slot order. Fill each document
to ten sentences from the remaining allocation groups in lexical allocation
and slot order. Every selected sentence is used exactly once.

Eligible adjacent anchor clauses must be complete, share a content lemma or
pronoun link, and permit the right clause's capitalization after a semicolon.
Conditions are fixed by eligible boundary position:

- `R0`: replace the first eligible period with a semicolon;
- `R1`: replace the second eligible period with a semicolon;
- `R2`: replace the third eligible period when one exists;
- `R4`: exact all-period restoration, retained as a reversibility check.

For every detected `R` condition:

- the case-sensitive word-token sequence is identical;
- word order and character length are identical;
- the punctuation multiset is identical;
- exactly one period is replaced by one semicolon;
- the Punkt detector-unit count is exactly 9.

`R0` versus `R1` is the fixed primary location comparison. It tests whether
the location of one merged boundary changes evidence at constant `N`; it does
not estimate the preregistered all-period `C0` versus standard `C2` effect.
`R2`, where available, is descriptive.

## Detection and reporting

Exact unchanged sentence units reuse the frozen upstream raw AMR, normalized
template, Bank50 vector, maximum score, and green label. Each newly merged
unit is reparsed once with the frozen official runtime and compared against
all 50 frozen bank templates. The score seed is a function of the merged text
hash and bank index, so an identical merged unit has one result across
conditions.

A unit is green when maximum S2Match F1 is at least 0.65. Document statistics
use the fixed null fraction 0.25:

$$
z = \frac{G - 0.25N}{\sqrt{N(0.25)(0.75)}}.
$$

Report all document-level `N`, green counts, $z$, and fixed theoretical
cutoffs 2.33 and 1.645. Report paired `R0-R1` differences descriptively.
With only two documents, no population-level significance or calibrated FPR
claim is permitted.

Any parser warning, invalid graph, nonfinite score, changed dependency,
upstream hash mismatch, provenance mismatch, token/order/length violation,
punctuation mismatch, or detector-unit-count mismatch stops execution.
