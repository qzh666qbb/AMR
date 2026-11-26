# SWAN Coherent Injection Pilot 1

Date: 2026-09-21

## Purpose

Test one narrow step beyond `swan_injection_only_pilot1`: whether a fixed,
ten-sentence editorial task brief can be generated with every sentence being
a genuine SWAN acceptance (`S2Match >= 0.75`) and with no fallback.

This is a targeted engineering pilot. It does not estimate Bank50 acceptance
prevalence, normal-length generation yield, human quality, attack success, or
false-positive rate. It does not reopen either the source-anchored or
normal-length feasibility route.

## Fixed Document Design

The document is a cohesive editorial assignment. Its fixed topic is:

> Alice Morgan is preparing a concise internal briefing about a United
> Nations policy report concerning New York.

The ten slots use the following fixed Bank50 targets:

`47, 47, 27, 11, 14, 43, 25, 37, 27, 11`

The target family and ordering were selected before this run from the strict
accepted traces in `swan_injection_only_pilot1`. This favorable targeting is
part of the estimand and must be disclosed.

Each slot also has a frozen semantic purpose: establish the report, establish
Alice's role, set brevity, request a New York summary, request an explanation,
request a United Nations summary for Alice, request policy details, request a
topic explanation for Alice, set practical recommendations, and request a
final New York summary for Alice.

The context contains the fixed topic, the current slot purpose, and at most
the previous three accepted sentences. It says that the target AMR remains
mandatory and that topic words are used only when compatible with it.

## Generation And Acceptance

Use the official SWAN system prompt, user-prompt builder, first three frozen
examples, Bank50 target graphs, local AMR parser, normalize-template-normalize
pipeline, and S2Match implementation. Use `deepseek-flash` in non-thinking
mode with temperature 0.7, top-p 0.9, and at most 50 output tokens.

Each of the ten slots receives at most 50 attempts against its single fixed
target. Stop the whole pilot if a slot exhausts its attempts. Do not skip,
replace, reorder, or backtrack over a slot.

A selected sentence must satisfy every condition:

- complete provider response and exactly one frozen Punkt unit;
- terminal punctuation and 3--18 frozen word tokens;
- no literal AMR syntax or `NE`/`N`/`X` placeholder leak;
- overlap with the frozen editorial-theme vocabulary;
- token-set Jaccard similarity at most 0.8 to every earlier selected sentence;
- no exact text collision with an earlier selected sentence or any strict
  acceptance from `swan_injection_only_pilot1`;
- parsing and scoring complete without logged warning, Python warning, stderr
  diagnostic, or exception;
- finite target S2Match at least 0.75.

The final rejected candidate is never retained as fallback. Every attempt is
saved, including surface rejection, parser diagnostics, exceptions, and
scores.

## Auxiliary Coherence Gate

Only after all ten slots are strictly accepted, concatenate them in slot order
with one ASCII space. The resulting Punkt units must exactly equal the ten
selected strings.

Run two fixed blind auxiliary review prompts. Each reviewer receives only the
document text, not templates, traces, S2Match, green labels, or detector
scores. A response must be exactly one JSON object with integer scores from
1--5 for `coherence`, `naturalness`, `nonredundancy`, and
`task_consistency`, plus boolean `severe_problem`.

The auxiliary gate passes only when both responses are valid, every score is
at least 4, and both `severe_problem` values are false. These are two calls to
the same backend that generated the text. They are model-assisted screening,
not independent human review, and cannot support a human-quality claim.

Detection is a separate frozen step and is prohibited unless this gate passes.

## Budget And Authorization

One model-identity probe, at most 500 generation calls, and two review calls
give a hard ceiling of 503 paid calls. At the official 2026-09-21 peak prices
of USD 0.30 per million cache-miss input tokens and USD 1.20 per million
output tokens, the conservative maximum exposure is USD 1.4208744.

There are no HTTP retries. Every request is reserved in an append-only
hash-chained journal before transport. The API credential must come only from
`DEEPSEEK_API_KEY`; no credential file may be read.

## Decision Rule

- `coherent_baseline_ready`: all ten slots are strict acceptances and both
  auxiliary reviews pass.
- `auxiliary_coherence_gate_failed`: all ten slots are strict acceptances but
  at least one auxiliary review is invalid or fails.
- `slot_exhausted`: a fixed slot uses all 50 attempts without acceptance.
- `integrity_halt`: an experiment-level provenance, parser, provider, or
  accounting stop fires.

Only `coherent_baseline_ready` permits the separately frozen local baseline
detection step. No outcome authorizes a sentence-boundary attack.
