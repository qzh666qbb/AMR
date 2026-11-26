# Post-hoc graph-scale diagnostic for sequential microfacts

Date: 2026-09-15. Frozen after the parent generation and quality labels, before
any parser call in this diagnostic.

## Scope

The parent experiment formally failed: 0/5 documents passed structure and
quality, so its protocol correctly skipped AMR parsing. This diagnostic parses
all 75 frozen slot outputs only to separate surface-length failure from AMR
graph-scale failure. It cannot change the parent labels, denominator, stop
decision, or authorize injection.

## Inputs and strata

- Use all 15 frozen slot outputs from all five allocated documents.
- Do not repair, shorten, deduplicate, delete, or replace any sentence.
- Report all sentences and fixed word-count strata: below 7, 7--10, and above
  10 whitespace words.

## Parser and graph metric

- Run the pinned local CPU AMR parser once per sentence and save raw output.
- Apply the existing SWAN template transformation.
- Compare triple counts with every official bank100 template.
- A sentence is scale-compatible when its transformed graph has 6--20 S2Match
  triples and at least 10 bank100 templates have count upper bound at least
  0.75.
- No S2Match optimization is run.

## Exploratory diagnostic gate

Report whether:

- at least 70% of the frozen 7--10 word sentences are scale-compatible; and
- at least three of five documents have at least 10/15 scale-compatible
  sentences.

This gate is descriptive and post-hoc. Even if it passes, a new deterministic
shortening or constrained-decoding construction requires a separate
preregistration and independent sources.

## Evidence

- New generation, review, watermark, detector, attack, and S2Match calls: zero.
- Maximum new local neural parser calls: 75 sentences.
- Audit reconstructs every derived parser row from saved raw AMR without
  loading the parser.
