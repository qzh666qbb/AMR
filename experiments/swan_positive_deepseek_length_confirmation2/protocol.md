# Length-controlled DeepSeek SWAN positive follow-up protocol

## Purpose and claim boundary

This experiment asks whether the non-thinking `deepseek-flash` endpoint can
supply normal-length, quality-qualified SWAN positive documents when each
candidate is prospectively constrained to one 7--12-word sentence.

DeepSeek is not the paper's Claude backend and is not an official-model
replication. A successful collection establishes a traceable positive asset
for a later boundary audit. It does not by itself establish detector TPR,
attack success, model equivalence, or the causal effect of the length
instruction.

## Design history and separation

The closed experiment `swan_positive_deepseek_confirmation1` observed one
16/16 injected document, but that document contained only 69 lexical words
and failed the preregistered 100--220-word gate. That result motivated this
new design. It is not reclassified, pooled, or reused as evidence here.

This follow-up is prospective from the point at which this protocol, runner,
sources, budget, and authorization templates are frozen. It uses a new
experiment name, a complete new history snapshot, and wholly unseen sources.
The 7--12-word rule is fixed before any new model output is observed.

## Independent source allocation

- Dataset: `allenai/c4`, `realnewslike`, revision
  `1588ec454efa1a09f29cd18ddd04fe05fc8653a2`.
- Source shard: train shard 11 of 512.
- Shards 8 and 9 were used by prior positive-collection experiments. Shard
  10 is allocated to the count-neutral control study. None is used here.
- Allocate the first 35 eligible shard-11 rows in source order after
  excluding every normalized text and URL identity in the complete
  pre-allocation workspace-history snapshot.
- The first 5 selected records are pilot sources and the next 30 are main
  sources.
- Sources cannot be replaced, reordered, or moved between phases.

Source preparation may make one public C4 request. It makes no model, parser,
S2Match, detector, or attack call.

## Frozen generation configuration

- Endpoint: `https://api.deepseek.com/chat/completions`.
- Requested and required returned model: `deepseek-flash`.
- Thinking: disabled.
- Temperature: `0.7`.
- Declared top-p: `0.9`.
- Maximum output: `50` tokens per attempt.
- Documents: 5 pilot plus 30 disjoint main.
- Slots per document: exactly 16.
- S2Match acceptance threshold: `>= 0.75`.
- Slot schedule: at most 128 attempts, at most 26 templates, and at most 5
  retries per template. The 130-attempt template capacity is truncated by
  the 128-attempt slot cap.
- An exhausted fallback is recorded but never accepted.
- A failed slot terminates that document; later allocated documents remain
  in the denominator.
- The official SWAN parser, template transformation, deterministic template
  schedule, and S2Match decision path remain frozen.

The official user prompt is retained and receives exactly this appended
instruction:

```text
Additional fixed constraints:
- Write exactly 7 to 12 lexical words; count a hyphenated term as one word.
- Write one complete, fluent sentence ending with '.', '!', or '?'.
- Preserve the AMR meaning and context, and output no explanation.
```

## Candidate acceptance gate

Every model response is journaled before transport. After a complete response
and AMR transformation, but before evaluating S2Match, the runner applies
these deterministic checks to the stripped candidate:

1. the repository lexical-word regex counts 7--12 words inclusive;
2. the frozen local NLTK tokenizer returns exactly the candidate as one
   sentence unit;
3. the candidate ends in `.`, `!`, or `?`, optionally followed by closing
   quotation or bracket characters.

If any check fails, the attempt is rejected without evaluating S2Match. Its
trace records `s2match_evaluated=false`; the `0.0` score returned to the
official rejection loop is a control value, not a measured similarity.

If all checks pass, the frozen official S2Match path runs. A slot is accepted
only when the candidate gate passes and S2Match is at least `0.75`. Thus a
complete 16-slot document contains 112--192 lexical words by construction.

A transmitted request without a definitely complete valid response is
marked uncertain and blocks automatic continuation. It is never silently
retried. The credential is read only by the `run` stage from a mode-600 file
and is never written to an artifact.

## Document quality gate

A document passes the collection gate only if all conditions hold:

1. all 16 slots were accepted without fallback;
2. the concatenated document has 100--220 lexical words;
3. NLTK recovers exactly 16 sentence units and each slot is one unit;
4. no visible AMR, role-label, or template explanation leaks into the text;
5. two distinct, independent, detector-blind human reviewers each rate
   fluency, coherence, nonredundancy, and source faithfulness at least 4/5;
6. both reviewers report no major error, no AMR/template leakage, and an
   overall pass.

Detection information is unavailable until the quality decision is frozen.
At least one of the five pilot documents must pass the complete gate before
main authorization. Pilot documents never enter the main confirmatory cohort.

## Observation, stopping, and tuning

There is no within-experiment tuning. After any new model output is observed,
the only permitted decisions are:

- continue the same frozen phase within its call and USD ceilings;
- stop the phase;
- if the pilot gate passes, authorize the already frozen main phase; or
- close this experiment and preregister another experiment on new sources.

The pilot stops only after all five allocated pilot documents are terminal,
an uncertain request blocks continuation, or an authorization ceiling is
reached. Main uses the same rule over all 30 allocated main documents.

Changing the prompt, model, source, source order, candidate gate, template
count, retry count, trial cap, S2Match threshold, slot count, document gate,
or human-review rule after observing output invalidates continuation under
this experiment. Negative and incomplete outcomes remain in the denominator.

## Budget and authorization

Preparation computes a conservative all-cache-miss bound from every frozen
source and prompt. It reserves the full 128 attempts for every one of 16
slots, full requested output tokens, a 1,024-token input overhead, and the
maximum 750-token prior-slot context. The resulting recommendation adds 25
percent contingency and is frozen separately for pilot and main.

Preparation does not authorize payment. Pilot execution requires a separate
authorization artifact bound to the manifest and budget hashes, plus a
positive per-command `--max-new-calls`. Main requires a second authorization
after the blind pilot quality gate passes.

## Downstream use

Only main documents that pass the frozen structural and dual-review quality
gate may enter the count-neutral boundary experiment. The later A/B study
must preserve the number of detector units by one split and one merge and
must retain its own preregistered parser, detector, and statistical protocol.
