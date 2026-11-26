# SWAN Injection-Only Baseline 1

Date: 2026-09-21

## Purpose

Test whether the ten unique, genuinely accepted outputs from
`swan_injection_only_pilot1` form a detector-positive ten-unit document when
concatenated without editing or reordering.

This is an injection and detector sanity check. It is not a document-quality,
coherence, normal-length, attack, ASR, FPR, or population acceptance-rate
study.

## Frozen Input

Use all ten selected records from the frozen `target_reached` result in slot
order. Each source slot and terminal attempt must independently verify:

- `accepted=true`, `fallback=false`, and `selected=true`;
- finite target S2Match at least 0.75;
- complete provider response and passing one-unit surface gate;
- no logged warning, Python warning, stderr diagnostic, or parser/scorer
  exception;
- matching text, text hash, trace hash, slot hash, source result hash, and
  source manifest hash.

Concatenate the ten texts with one ASCII space. The resulting Punkt units must
exactly equal the ten source texts. No word, punctuation mark, or ordering may
be changed.

## Detection

Use the frozen official local AMR parser and normalize-template-normalize
pipeline. For each of the ten units, compute S2Match against every Bank50
template and mark it green when the maximum F1 is at least 0.65.

Reject the detection run if parsing or scoring emits any logger warning,
Python warning, stderr diagnostic, exception, or nonfinite/out-of-range score.
No model API calls are allowed.

For the registered theoretical null rate 0.25, report

$$
z = \frac{G - 0.25N}{\sqrt{N(0.25)(0.75)}}.
$$

Report the theoretical 1% decision `z > 2.33` and 5% decision `z > 1.645`.
Independent empirical calibration remains pending and must be stated as such.
