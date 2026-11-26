# SWAN Normal-Length Coherent Baseline 1

Date: 2026-09-21

## Purpose And Source

Run complete Bank50 detection on the immutable output of
`swan_normal_length_coherent_pilot1`.

The source must contain exactly twenty unique strict acceptances, zero
fallback, 100--180 words, twenty preserved Punkt units, and two passing
detector-blind model-assisted event-log reviews. Source manifest, result,
slot, terminal trace, review, text, and environment hashes are frozen before
detection.

This quality evidence is not independent human review. The source uses only
the favorably selected target 47 and is not source-anchored.

## Cached Equivalence

Use the frozen cached S2Match implementation already validated in the
ten-unit coherent baseline. It executes the official string helper body with
the same parsing, renaming, triple extraction, vector similarity, cutoff,
sense penalty, multiword policy, iteration count, random seed, best-match
search, and score calculation; only the immutable GloVe object is loaded once.

Before full detection, compare cached and official entry points on the fixed
pairs `(unit 0, bank 0)`, `(unit 9, bank 25)`, and `(unit 19, bank 47)`.
Precision, recall, and F1 must agree within `1e-12`, with no diagnostics.

## Detection

Parse each exact unit with the frozen local AMR parser, construct its actual
candidate template graph, and score it against all 50 Bank50 templates. Mark
a unit green when maximum F1 is at least 0.65.

Any logger warning, Python warning, stderr diagnostic, exception, nonfinite
score, or equivalence mismatch aborts the run. Detection makes no provider
calls.

For null rate 0.25, report:

$$
z = \frac{G - 0.25N}{\sqrt{N(0.25)(0.75)}}.
$$

Report theoretical decisions at `z > 2.33` and `z > 1.645`. Independent
empirical FPR calibration and independent human quality review remain
pending. This experiment does not authorize a boundary attack.
