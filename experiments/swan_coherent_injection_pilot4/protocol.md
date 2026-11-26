# SWAN Coherent Injection Pilot 4

Date: 2026-09-21

## Purpose And Adaptation

Test a concise event-log form that keeps the strict injection success of Pilot
2 while using an evaluation rubric matched to that form.

Pilot 2 achieved 10/10 strict injection but was evaluated as an editorial task
brief even though its outputs formed a terse workflow narrative. Pilot 3
showed that explicit temporal adverbs can reduce target match below 0.75.
Pilot 4 therefore freezes a new topic, new actors, simple event clauses, and a
concise project-log review rubric before producing any new output.

This adaptive, target-specific engineering pilot cannot estimate general
generation yield or human prose quality.

## Fixed Event Log

The topic is a Seattle transport report processed by analyst Sarah Kim and
editor James Lee. Every slot uses Bank50 target 47.

Preferred realizations:

1. `The United Nations released a Seattle transport report.`
2. `Sarah Kim received the initial report.`
3. `James Lee reviewed the report findings.`
4. `Sarah Kim examined the proposed policy.`
5. `The United Nations recommended policy changes.`
6. `James Lee explained the revision process.`
7. `Sarah Kim requested supporting details.`
8. `The United Nations revised the transport report.`
9. `James Lee prepared the final briefing.`
10. `Sarah Kim approved the final recommendations.`

The official SWAN prompt receives the fixed topic, current preferred
realization, and at most the previous three accepted sentences. It asks for
the preferred realization exactly when compatible with the target AMR.

## Strict Acceptance

Each slot receives at most 20 attempts. Acceptance requires one complete
Punkt unit, terminal punctuation, 3--18 words, theme overlap, no excessive
lexical repetition, no exact collision with a prior strict acceptance, no
parser/scorer diagnostic, and finite target S2Match at least 0.75.

No fallback, editing, reordering, slot replacement, or backtracking is
allowed. An exhausted slot ends the Pilot.

## Auxiliary Coherence Gate

After ten strict acceptances, concatenate in slot order with one ASCII space
and require exact ten-unit recovery. Two blind model-assisted reviews receive
only the text and judge it as a concise project event log, where short
event-by-event sentences and repeated actor names are permitted.

Both reviews must return valid JSON, set `severe_problem=false`, score
coherence, nonredundancy, and task consistency at least 4/5, and score
naturalness at least 3/5. This threshold means adequate event-log prose, not
publication-quality narrative. The reviews use the generation backend and
are not independent human evidence.

## Budget And Stop Rules

One identity probe, at most 200 generation calls, and two review calls give a
hard ceiling of 203 calls and USD 0.5734344 at frozen peak prices. There are
no HTTP retries. Requests are durably reserved before transport, and the
credential comes only from `DEEPSEEK_API_KEY`.

Only `coherent_baseline_ready` permits separately frozen local baseline
detection. `auxiliary_coherence_gate_failed`, `slot_exhausted`, and
`integrity_halt` do not. No outcome authorizes a boundary attack.
