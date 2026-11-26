# Corrected Source-Anchored Single-Slot SWAN Preflight

Date: 2026-09-21

## Purpose

Test one prerequisite only: after correcting the V1 implementation-contract
mismatch, can one fresh source-anchored sentence reach the official target-47
`S2Match F1 >= 0.75` gate without fallback?

This is a narrowly scoped Branch C implementation-repair exception. It is not
a continuation on the observed V1 source and is not a result-driven expansion.
It does not generate a document, assess coherence, run Bank50 detection, or
apply a boundary intervention. Success does not automatically authorize a
21-sentence follow-up.

## Frozen Source

Scan C4 `realnewslike` revision
`1588ec454efa1a09f29cd18ddd04fe05fc8653a2`, split `train`, ordered rows
`[1649000, 1650000)`. This range is disjoint from V1
`[1650000, 1651000)` and the earlier human-control range beginning at row
1,700,000.

Before downloading, freeze a current historical identity snapshot. Exclude
every article, window, anchor, URL, or candidate text already present in the
readable project history. Do not read credential paths, this experiment's
output directory, or `experiments/swan_count_neutral_final1/sealed`.

Select the first row whose first qualifying contiguous ten-sentence window has
8--35 words per sentence and 100--220 words total. Freeze anchor index 0 before
generation. The fixed range is exhausted without replacement.

Source selection uses no generation, parser, S2Match, detector, or attack
feedback.

## Frozen Generation

Generate exactly one slot using Bank50 target index 47, at most 30 attempts,
`deepseek-flash`, temperature 0.7, top-p 0.9, and 50 output tokens. Use the
official SWAN prompt builder, first three frozen examples, local AMR parser,
normalize-template-normalize pipeline, and official S2Match decision.

A selected sentence must satisfy every gate:

- complete provider response;
- exactly one Punkt sentence ending in one period;
- 5--12 case-sensitive word tokens;
- one complete declarative root clause;
- first ASCII alphabetic character is uppercase;
- no requirement that the first token be a proper noun;
- no comma, colon, semicolon, question mark, exclamation mark, AMR leakage,
  placeholder leakage, command, or second-person language;
- at least two frozen content lemmas shared with source anchor 0;
- no exact normalized collision with readable historical text;
- warning-free official parsing and scoring;
- official S2Match F1 at least 0.75 against target 47.

There is no fallback. The first strict acceptance passes the preflight.
Exhausting 30 attempts is a terminal negative result.

## Budget And Stop Rules

The hard paid-call cap is:

`1 model probe + 1 slot * 30 generation attempts = 31 calls`.

At the frozen peak reserve of USD 0.0028248 per call, maximum authorized
exposure is USD 0.0875688. There are no transport retries. Every request is
reserved in the append-only hash-chained journal before transport. Uncertain
requests retain their full reserve and permanently halt execution.

The credential must come only from `DEEPSEEK_API_KEY`. No credential file may
be read.

## Claim Boundary

A pass establishes one fresh source-anchored target-47 prerequisite example.
It does not establish document-level watermark detection, coherence,
naturalness, independent human quality, population feasibility, empirical
false-positive calibration, or attack effectiveness.

A separate frozen experiment and separate authorization are required before
any multi-sentence generation, quality review, detection, or attack.
