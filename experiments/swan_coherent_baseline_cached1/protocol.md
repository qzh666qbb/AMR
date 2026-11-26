# SWAN Coherent Baseline Cached Detection

Date: 2026-09-21

## Purpose

Complete the local Bank50 baseline detection authorized by the passed quality
gate in `swan_coherent_baseline1` without repeatedly loading the same frozen
GloVe file.

The earlier serial detection invocation was interrupted before producing any
output after confirming that the official string helper reloads the complete
vector file for each of 500 pairs. No partial score or detection artifact was
retained.

## Frozen Input

Use the exact `inputs.json` and passed `quality_result.json` from
`swan_coherent_baseline1`. Their hashes, the parent manifest hash, Bank50
hash, environment, implementation, and tests are frozen before detection.
No text, sentence boundary, source score, or quality label may change.

## Cached Equivalence

The cached scorer executes the body of the official
`compute_s2match_from_strings` entry point with identical AMR parsing, node
renaming, triple extraction, similarity function, cutoff, sense penalty,
multiword policy, iteration count, random seed, best-match search, and
precision/recall/F1 calculation. Its sole change is loading the immutable
GloVe vectors once and reusing that in-memory object.

Before full detection, compare the cached and official entry points on three
frozen document/bank pairs with identical seeds. All precision, recall, and F1
values must agree within `1e-12`; otherwise detection stops.

## Detection

Parse each of the ten exact units with the frozen local AMR parser, create the
actual candidate template graph, and score it against all 50 frozen bank
templates. A unit is green when maximum F1 is at least 0.65.

Any logger warning, Python warning, stderr diagnostic, exception, nonfinite
score, or equivalence mismatch aborts the run. No provider call is allowed.

For null rate 0.25, report:

$$
z = \frac{G - 0.25N}{\sqrt{N(0.25)(0.75)}}.
$$

Report theoretical decisions at `z > 2.33` and `z > 1.645`. Independent
empirical FPR calibration and independent human quality review remain
pending. This experiment does not authorize a boundary attack.
