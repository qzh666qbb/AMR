# SWAN Normal-Length Coherent Pilot 1

Date: 2026-09-21

## Purpose

Extend the frozen 53-word coherent positive baseline to a normal-length
100--220-word document without relaxing strict injection.

This is a targeted engineering pilot. It uses the favorable Bank50 target 47
for every slot and therefore cannot estimate Bank50-wide or untargeted
generation yield. It does not restore source anchoring and does not authorize
a sentence-boundary intervention.

## Fixed Document

Generate one concise 20-event project log about a United Nations housing
policy report processed by analysts Laura Chen and Michael Ross.

All twenty slots use Bank50 target 47. Their fixed event purposes, in order,
are:

1. United Nations opens the project.
2. Laura Chen receives the report.
3. Michael Ross reviews the findings.
4. Laura Chen examines the policy.
5. United Nations proposes changes.
6. Michael Ross compares options.
7. Laura Chen requests evidence.
8. United Nations provides data.
9. Michael Ross analyzes results.
10. Laura Chen drafts recommendations.
11. United Nations reviews the proposal.
12. Michael Ross revises the summary.
13. Laura Chen checks details.
14. United Nations approves changes.
15. Michael Ross prepares the briefing.
16. Laura Chen presents findings.
17. United Nations requests revisions.
18. Michael Ross completes the report.
19. Laura Chen approves the summary.
20. United Nations publishes the report.

The context contains the fixed topic, current event purpose, and at most the
previous three accepted sentences. It asks for a simple named-actor event and
does not provide a preferred sentence to copy.

## Strict Acceptance

Use the frozen official SWAN prompt builder, first three examples, Bank50,
local AMR parser, normalize-template-normalize pipeline, S2Match
implementation, and `deepseek-flash` settings used by the earlier strict
pilots.

Each slot receives at most 30 attempts. A selected sentence must:

- be a complete single Punkt unit with terminal punctuation;
- contain 5--9 frozen word tokens;
- overlap the frozen project vocabulary;
- have token-set Jaccard similarity at most 0.8 to every prior selected unit;
- not duplicate any strict acceptance from earlier injection/coherence pilots;
- emit no parser/scorer warning, stderr diagnostic, or exception;
- attain finite target S2Match at least 0.75.

No fallback, editing, reordering, slot replacement, backtracking, or
best-rejected retention is allowed. An exhausted slot ends the Pilot.

The complete document must preserve all twenty selected units exactly and
contain 100--180 frozen word tokens. Because every accepted unit has at least
five words, this length gate cannot be reached by retaining fewer slots.

## Auxiliary Quality Gate

Only after 20/20 strict acceptance, run two blind same-backend reviews that
receive only the document. They judge it as a concise 20-step project event
log, where repeated actor names and short event-by-event sentences are
allowed.

Both reviews must return valid JSON, set `severe_problem=false`, score
coherence, nonredundancy, and task consistency at least 4/5, and naturalness
at least 3/5. These are model-assisted screens, not independent human review.

## Budget And Decisions

One identity probe, at most 600 generation calls, and two review calls give a
hard ceiling of 603 calls and USD 1.7033544 at frozen peak prices. Requests
have no HTTP retry and are reserved before transport in the append-only
hash-chained journal. Credentials come only from `DEEPSEEK_API_KEY`.

Terminal states are `normal_length_baseline_ready`,
`auxiliary_quality_gate_failed`, `slot_exhausted`, or `integrity_halt`.
Only `normal_length_baseline_ready` permits a separately frozen local
Bank50-detection experiment. Independent human review and empirical FPR
calibration remain required for the formal Gate A/B.
