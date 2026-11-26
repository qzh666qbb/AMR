# Accepted-Only SWAN Baseline Preflight

Date: 2026-09-21

## Purpose

Verify the missing core link before new paid generation: sentences that were
actually accepted by official SWAN injection must form multi-sentence
documents that the original Bank50 detector recognizes as positive.

## Fixed inputs

Use only frozen pilot slots from `swan_count_neutral_final1` with
`accepted=true`, `fallback=false`, and saved target score at least 0.75. Sort
by allocation ID and slot. Remove exact duplicate sentence hashes by keeping
the first occurrence. Take the first 20 unique sentences and concatenate them
in order into two documents of ten sentences each.

Selection cannot use a detector score, attack result, source text, or human
quality label. No sealed source file is read.

## Detection

Reparse every sentence with the frozen local AMR parser, apply the official
normalize-template-normalize pipeline, and compare against all 50 frozen bank
templates. A sentence is green when its maximum S2Match F1 is at least 0.65.
Use the official null fraction 0.25:

$$
z = \frac{G - 0.25N}{\sqrt{N(0.25)(0.75)}}.
$$

Report descriptive TPR at fixed theoretical cutoffs 2.33 and 1.645. These are
an engineering preflight, not substitutes for the later independent empirical
calibration cohort.

Any parser warning, invalid graph, missing slot provenance, duplicate selected
text, nonfinite score, or changed dependency hash stops the preflight.
