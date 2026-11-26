# SWAN Injection-Only Pilot 1

Date: 2026-09-21

## Purpose

Test the narrow prerequisite that the current generation backend can still
produce genuinely SWAN-accepted sentences. This pilot deliberately excludes
document coherence, source anchoring, normal-length prose, and sentence-split
requirements.

The pilot may collect inputs for a later accepted-only baseline, but it is not
a document-quality, attack, ASR, FPR, or population acceptance-rate study.

## Fixed Generation

Collect ten unique accepted sentences from at most twenty ordered slots. Each
slot uses one fixed target template for at most thirty attempts. Stop as soon
as ten slots are accepted.

The fixed target schedule is:

`27, 11, 47, 14, 43, 25, 37, 22, 45, 13`

Slots 10--19 repeat the same schedule. These targets were selected before this
pilot from frozen historical traces with at least two accepted observations.
This is an explicitly targeted engineering pilot and cannot estimate Bank50
acceptance prevalence.

Use the official SWAN system prompt, user-prompt builder, first three frozen
examples, Bank50 target graphs, local AMR parser, normalize-template-normalize
pipeline, and S2Match implementation. The optional context is the empty
string. Use `deepseek-flash` in non-thinking mode with temperature 0.7,
top-p 0.9, and at most 50 output tokens.

## Acceptance

A selected sentence must satisfy every condition:

- the provider response is complete and not truncated;
- the output is nonempty and forms exactly one frozen Punkt sentence unit;
- the output contains no literal AMR syntax or `NE`/`N`/`X` placeholder leak;
- parsing and normalize-template-normalize finish without logged warning,
  Python warning, stderr diagnostic, or exception;
- S2Match is finite and its F1 against the fixed target is at least 0.75;
- the selected text hash is unique among accepted slots.

There is no minimum or maximum word count, declarative-style requirement,
source-overlap rule, coherence rule, or split-point rule.

An exhausted slot contains no selected text. The final candidate is never
retained as fallback. Every attempted candidate remains in the immutable
trace, including surface failures, parser diagnostics, exceptions, and scores.

Parser diagnostics are candidate-local failures in this new protocol. They are
captured and persisted before the next attempt; they do not silently pass and
do not by themselves invalidate unrelated completed attempts. Journal
corruption, uncertain transport, provider schema/model drift, nonfinite scores,
dependency drift, or accounting overflow permanently halt the whole pilot.

## Budget And Authorization

One model-identity probe plus twenty slots times thirty attempts gives a hard
ceiling of 601 paid calls. At the official 2026-09-21 peak prices of USD 0.30
per million cache-miss input tokens and USD 1.20 per million output tokens, the
conservative maximum exposure is USD 1.6977048.

There are no HTTP retries. Every request is reserved in an append-only
hash-chained journal before transport. The API credential must come only from
`DEEPSEEK_API_KEY`; no credential file may be read.

## Decision Rule

- `target_reached`: ten unique slots satisfy every acceptance condition.
- `slot_cap_exhausted`: all twenty slots terminate with fewer than ten accepted.
- `integrity_halt`: an experiment-level stop rule fires.

Only `target_reached` permits a separately frozen accepted-only document
composition and baseline-detection step. It does not authorize coherence
optimization or a boundary attack.
