# SWAN Coherent Baseline 1

Date: 2026-09-21

## Purpose And Source

Evaluate and, only if qualified, locally detect the immutable ten-sentence
document from `swan_coherent_injection_pilot2`.

The source was selected because it is the only completed ten-slot coherence
Pilot with 10/10 strict target acceptances and zero fallback. Its prior
auxiliary gate failed after being framed as an editorial task brief. This new
experiment is a disclosed post-hoc genre adjudication: the same text is judged
as the concise project event log it actually contains. It is exploratory and
cannot be described as preregistered human-quality evidence.

No source sentence, character, punctuation mark, or order may change. Source
manifest, result, slot, terminal-attempt, text, and review hashes are frozen
before the new reviews.

## Event-Log Qualification

Before detection, verify deterministically that the source has:

- exactly ten strict accepted slots and zero fallback;
- target S2Match at least 0.75 for every slot;
- no parser/scorer diagnostics on every selected trace;
- exactly ten preserved Punkt units and ten unique sentence hashes;
- the three fixed actors `United Nations`, `Maria Lopez`, and `David Chen`;
- ten distinct workflow predicates in the frozen text.

Then run three model-assisted blind review calls. Each call receives only the
document text and is told to evaluate a concise project event log, where short
event-by-event sentences and repeated actor names are permitted.

A review passes when `severe_problem=false`, coherence, nonredundancy, and
task consistency are at least 4/5, and naturalness is at least 3/5. The
document qualifies when at least two of three reviews pass. The reviews use
the same backend as generation and are not independent human judgments.

The rule and prompts are frozen before these three calls and before any
baseline detection.

## Budget

The review phase has exactly three possible paid calls. At the frozen peak
prices and request reservation bound, its hard ceiling is USD 0.0084744.
There are no retries. Requests are reserved before transport in an
append-only hash-chained journal. Credentials come only from
`DEEPSEEK_API_KEY`.

## Detection

Detection is prohibited unless the qualification gate passes. If it passes,
use the frozen official local parser and normalize-template-normalize
pipeline. For each exact sentence unit, compute S2Match against all Bank50
templates and mark it green when maximum F1 is at least 0.65.

Any logger warning, Python warning, stderr diagnostic, exception, or invalid
score aborts detection. No provider call is made during detection.

For null rate 0.25, report:

$$
z = \frac{G - 0.25N}{\sqrt{N(0.25)(0.75)}}.
$$

Report the theoretical decisions at `z > 2.33` and `z > 1.645`. Independent
empirical FPR calibration remains pending. This experiment does not establish
normal-length quality and does not authorize a boundary attack.
