# SWAN Coherent Injection Pilot 3

Date: 2026-09-21

## Purpose And Adaptation

Produce a genuinely injected ten-sentence chronological workflow whose
coherence is evaluated before any detector run.

Pilot 2 proved that ten topic-consistent target-47 sentences can all meet
`S2Match >= 0.75`, but its terse event list failed the frozen auxiliary prose
gate. Pilot 3 is a new, adaptive engineering experiment. It adds explicit
discourse links through ten preferred realizations fixed before execution.
This favorable template and wording control is disclosed and cannot estimate
general SWAN generation or quality yield.

## Fixed Workflow

The topic is a United Nations Boston housing report processed by analyst Maria
Lopez and editor David Chen. All ten slots use Bank50 target 47.

The following preferred realizations are frozen:

1. `Initially, the United Nations released a Boston housing report.`
2. `Maria Lopez then received the report.`
3. `David Chen subsequently reviewed the findings.`
4. `Maria Lopez then examined the policy.`
5. `The United Nations consequently proposed changes.`
6. `David Chen then explained the process.`
7. `Maria Lopez subsequently requested further details.`
8. `The United Nations then revised the report.`
9. `David Chen consequently prepared the final briefing.`
10. `Finally, Maria Lopez approved the recommendations.`

For each slot, the official SWAN prompt receives the fixed topic, current
preferred realization, and at most the previous three accepted sentences. It
instructs the model to use the preferred realization exactly when compatible
with the target graph. Provider output is still independently parsed and
scored; a copied preferred sentence is not accepted by construction.

## Strict Acceptance

Use the same official prompt builder, first three frozen examples, Bank50,
local parser, normalize-template-normalize pipeline, S2Match implementation,
and `deepseek-flash` settings as the previous pilots.

Each slot receives at most 20 attempts. Acceptance requires one complete
Punkt unit, terminal punctuation, 3--18 words, theme-vocabulary overlap,
limited lexical repetition, no exact collision with any strict acceptance
from the three prior source experiments, no parser/scorer diagnostic, and
finite target S2Match at least 0.75.

No fallback, editing, reordering, slot replacement, or backtracking is
allowed. An exhausted slot ends the Pilot.

## Auxiliary Coherence Gate

After ten strict acceptances, concatenate in slot order using one ASCII space
and require exact ten-unit recovery. Two fixed blind review prompts receive
only the document and judge it as a concise chronological workflow summary.
Both must return valid JSON, score coherence, naturalness, nonredundancy, and
workflow consistency at least 4/5, and set `severe_problem=false`.

The two reviews use the generation backend and are model-assisted screening,
not independent human review. Baseline detection is prohibited unless both
pass.

## Budget And Stop Rules

One identity probe, at most 200 generation calls, and two review calls give a
hard ceiling of 203 paid calls and USD 0.5734344 at frozen peak prices. There
are no HTTP retries. Requests are reserved in the append-only hash-chained
journal before transport, and credentials come only from
`DEEPSEEK_API_KEY`.

Terminal states are `coherent_baseline_ready`,
`auxiliary_coherence_gate_failed`, `slot_exhausted`, or `integrity_halt`.
Only `coherent_baseline_ready` permits a separately frozen local baseline
detection step. No outcome authorizes a sentence-boundary attack.
