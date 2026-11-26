# Splittable SWAN-Positive Sentence Pilot

Date: 2026-09-21

## Purpose

Collect two real SWAN-accepted sentences that each contain one natural
sentence-internal split point. These sentences will replace one sentence in
each frozen accepted-only baseline document so the standard `C2`
merge-plus-split intervention can be constructed without changing words,
word order, character length, or detector-unit count.

This is a targeted development pilot, not an estimate of the natural
acceptance rate or population prevalence of splittable watermarked sentences.
Coherence between the eventual ten sentences is outside this pilot.

## Fixed generation

Run at most four ordered slots and stop immediately after two slots pass all
gates. Each slot has at most 50 attempts. One model-identity probe plus all
attempts gives a hard ceiling of 201 paid calls.

Use `deepseek-flash` in non-thinking mode with temperature 0.7, top-p 0.9,
and at most 50 output tokens. Use the official SWAN prompt builder, frozen
three examples, Bank50 templates, local AMR parser,
normalize-template-normalize pipeline, and S2Match implementation.

The target-template schedule is fixed before output:

`45, 16, 15, 1, 22, 35, 9, 48, 36, 49`

Each target receives five consecutive attempts. Slots rotate this schedule by
their slot index. These templates were selected from frozen historical
accepted traces for declarative or structurally larger targets. This makes the
pilot a development asset and cannot support a bank-wide acceptance claim.

Each prompt supplies a fixed proper-name subject and requires exactly one
orthographic sentence with exactly one semicolon joining two complete
declarative clauses. The second clause must briefly confirm or restate the
first without adding an unrelated fact.

## Acceptance

A selected sentence must satisfy every condition:

- provider response is complete and not truncated;
- 10--22 case-sensitive word tokens;
- one Punkt sentence unit ending in a period;
- exactly one semicolon and no comma;
- no AMR syntax or placeholder leakage;
- both sides of the semicolon are independently complete clauses under the
  frozen spaCy syntax model;
- the frozen `final1_v1` split-candidate rule recognizes the semicolon;
- official candidate parsing and normalize-template-normalize succeed without
  warning;
- S2Match F1 against the attempt's fixed target is at least 0.75;
- exact text hash is unique among selected slots.

Surface failure and score failure remain separate in every attempt trace. A
candidate that passes S2Match but fails the surface gate is not selected and
does not authorize changing the gate. An exhausted slot has no selected
fallback.

## Stop and budget rules

- Stop successfully after two accepted slots.
- Stop unsuccessfully after four exhausted slots.
- Any parser warning, invalid graph, nonfinite score, changed dependency,
  provider identity drift, invalid usage accounting, uncertain request, or
  malformed journal permanently halts the pilot.
- No HTTP retry is allowed.
- Every request is reserved in an append-only hash-chained journal before
  transport.
- The conservative peak-price ceiling uses USD 0.30 per million cache-miss
  input tokens and USD 1.20 per million output tokens.
- Maximum authorized exposure is 201 calls and USD 0.5677848.

The API credential must come only from `DEEPSEEK_API_KEY`; no credential file
may be read.

## Downstream rule

If two slots are accepted, freeze a separate downstream composition and
detection contract before reading any new baseline or attack score. If fewer
than two are accepted, standard two-document `C2` remains blocked. Pilot
outputs cannot be rewritten, resampled beyond the cap, or relabeled as
fallback successes.
