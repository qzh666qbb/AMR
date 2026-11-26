# SWAN Coherent Injection Pilot 2

Date: 2026-09-21

## Purpose And Adaptation

Test whether a fixed ten-event narrative can be completed with every sentence
being a genuine SWAN acceptance (`S2Match >= 0.75`) and no fallback.

This is a new engineering pilot informed by the frozen negative result from
`swan_coherent_injection_pilot1`. Pilot 1 showed that target 47 produced two
topic-compatible acceptances at `0.950160`, while its target 14 slot exhausted
50 attempts because natural contextual additions lowered structural match.
Pilot 2 therefore tests only target 47. This adaptive, favorable target choice
must be disclosed and cannot estimate Bank50-wide or untargeted generation
yield.

## Fixed Narrative

The fixed topic is:

> The United Nations released a Boston housing policy report. Analyst Maria
> Lopez and editor David Chen turn it into a concise internal briefing.

All ten slots use Bank50 target 47, whose abstract form requires a verbal
event with a named-entity actor and an object. The fixed event sequence is:

1. United Nations releases a housing report.
2. Maria Lopez receives the report.
3. David Chen reviews the findings.
4. Maria Lopez examines the policy.
5. United Nations proposes changes.
6. David Chen explains the process.
7. Maria Lopez requests details.
8. United Nations revises the report.
9. David Chen prepares the briefing.
10. Maria Lopez approves the recommendations.

The context contains this topic, the current event purpose, and at most the
previous three accepted sentences. The target AMR remains mandatory.

## Strict Acceptance

Use the same official prompt builder, first three frozen examples, Bank50,
local parser, normalize-template-normalize pipeline, S2Match implementation,
`deepseek-flash` settings, and diagnostic capture as Pilot 1.

Each slot receives at most 30 attempts. A sentence must be one complete Punkt
unit with terminal punctuation, contain 3--18 words and fixed-theme
vocabulary, avoid excessive lexical repetition, avoid all exact strict
acceptances from `swan_injection_only_pilot1` and
`swan_coherent_injection_pilot1`, emit no parser/scorer diagnostic, and attain
finite target S2Match at least 0.75.

No fallback, slot replacement, reordering, editing, or backtracking is
allowed. Any exhausted slot ends this Pilot as a negative result.

## Auxiliary Coherence Gate

After ten strict acceptances, concatenate in slot order with one ASCII space
and require exact recovery of the ten source strings under frozen Punkt
segmentation.

Run the same two blind auxiliary model-review prompts as Pilot 1. Both must
return valid JSON, score coherence, naturalness, nonredundancy, and task
consistency at least 4/5, and set `severe_problem=false`.

The reviewers use the same backend as generation. Their result is
model-assisted screening, not independent human evidence. Detection remains
blocked unless both reviews pass.

## Budget And Stop Rules

One model-identity probe, at most 300 generation calls, and two review calls
give a hard ceiling of 303 paid calls and USD 0.8559144 at the frozen peak
prices. There are no HTTP retries. Every request is reserved before transport
in the append-only hash-chained journal. Credentials come only from
`DEEPSEEK_API_KEY`.

Possible terminal states are `coherent_baseline_ready`,
`auxiliary_coherence_gate_failed`, `slot_exhausted`, or `integrity_halt`.
Only `coherent_baseline_ready` permits a separately frozen local detection
step. No outcome authorizes a sentence-boundary attack.
