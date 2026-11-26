# Resilient length-controlled DeepSeek SWAN confirmation protocol

## Purpose and claim boundary

This experiment asks whether non-thinking `deepseek-flash` can produce
normal-length, quality-qualified SWAN positives under the frozen 7--12-word
candidate constraint.

DeepSeek is not the paper's Claude backend. A successful collection supplies
traceable positive assets for a later boundary audit; it does not itself
establish detector TPR, attack success, model equivalence, or a causal effect
of the length instruction.

## Design history and independence

The closed `swan_positive_deepseek_length_confirmation2` run demonstrated
candidate-level length compliance but was operationally censored by one
`ReadTimeout`. Its output is not pooled, relabeled, or reused here.

This experiment changes only the prospective handling of an uncertain remote
call. Generation, candidate, document, and quality parameters remain
unchanged. It uses a new name, a complete new history snapshot, and wholly
unseen sources.

- Dataset: `allenai/c4`, `realnewslike`, revision
  `1588ec454efa1a09f29cd18ddd04fe05fc8653a2`.
- Source shard: train shard 12 of 512.
- Allocate the first 35 eligible rows in source order after excluding every
  normalized text and URL identity in the complete pre-allocation history
  snapshot.
- The first 5 selected records are pilot sources; the next 30 are main
  sources.
- Sources cannot be replaced, reordered, or moved between phases.
- Shards 8--11 and all historical identities are excluded.

Source preparation may make one public C4 request. It makes no model, parser,
S2Match, detector, or attack call.

## Frozen generation configuration

- Endpoint: `https://api.deepseek.com/chat/completions`.
- Requested and required returned model: `deepseek-flash`.
- Thinking: disabled.
- Temperature: `0.7`; declared top-p: `0.9`.
- Maximum output: `50` tokens per attempt.
- Documents: 5 pilot plus 30 disjoint main.
- Slots per document: exactly 16.
- S2Match acceptance threshold: `>= 0.75`.
- Per-slot schedule: at most 128 attempts, at most 26 templates, and at most
  5 retries per template.
- A failed slot terminates the current document.
- An exhausted fallback is recorded but never accepted.
- Official SWAN parser, template transformation, deterministic template
  schedule, and S2Match path remain frozen.

The official prompt receives exactly this appended instruction:

```text
Additional fixed constraints:
- Write exactly 7 to 12 lexical words; count a hyphenated term as one word.
- Write one complete, fluent sentence ending with '.', '!', or '?'.
- Preserve the AMR meaning and context, and output no explanation.
```

## Candidate acceptance gate

After a complete response and AMR transformation, but before S2Match:

1. the frozen lexical regex counts 7--12 words inclusive;
2. local frozen NLTK returns exactly the candidate as one sentence unit;
3. the candidate ends in `.`, `!`, or `?`, optionally followed by closing
   quotation or bracket characters.

A failing candidate is rejected without evaluating S2Match. Its recorded
score of `0.0` is a loop-control value, not a measured similarity. A slot is
accepted only when this gate passes and S2Match is at least `0.75`. A
complete document therefore contains 112--192 lexical words by construction.

## Uncertain-call rule

Every request is journaled as `in_flight` before transport. A request lacking
a definitely complete valid response is an uncertain call, including a
timeout, transport exception after dispatch, or process interruption that
leaves an `in_flight` record.

- The same call ID is never transmitted again.
- The uncertain response is never treated as a model rejection or success.
- The current document becomes `operational_failure` and remains in the
  allocated denominator.
- Previously accepted slots in that document do not form a positive asset.
- Later preallocated documents continue unchanged.
- The call counts against the phase call ceiling.
- Its full prerequest peak-price reserve counts against the USD ceiling.

This rule prevents duplicate billing and post-outcome sample replacement
while allowing the fixed cohort to finish despite an isolated transport
failure. An invalid journal identity or unknown journal state still stops the
runner.

## Document quality gate

A document passes only if:

1. all 16 slots were accepted without fallback or operational failure;
2. the concatenated document has 100--220 lexical words;
3. NLTK recovers exactly 16 sentence units and each slot is one unit;
4. no visible AMR, role-label, or template explanation leaks into the text;
5. two distinct detector-blind reviewers each rate fluency, coherence,
   nonredundancy, and source faithfulness at least 4/5;
6. both report no major error, no AMR/template leakage, and overall pass.

Detection information is unavailable until quality is frozen. At least one
of five pilot documents must pass the complete gate before main
authorization. Pilot documents never enter the main cohort.

## Observation and stopping

There is no within-experiment tuning. After model output is observed, only
these decisions are permitted:

- continue the frozen phase within call and USD ceilings;
- apply the frozen uncertain-call rule;
- stop the phase;
- authorize the already frozen main phase if the pilot gate passes; or
- close this experiment and preregister another experiment on new sources.

Changing any generation, candidate, source, threshold, quality, or uncertain
call rule invalidates continuation under this experiment. Negative,
operational-failure, and incomplete outcomes remain visible.

## Budget and authorization

Preparation computes a conservative all-cache-miss bound over every source
and prompt. It reserves all 128 attempts for 16 slots, full output tokens, a
1,024-token input overhead, and the 750-token prior-slot context maximum.
The recommended phase ceiling adds 25 percent contingency.

Preparation does not authorize payment. Pilot and main each require separate
authorization artifacts bound to manifest and budget hashes and a positive
per-command call allowance. Main remains blocked until the blind pilot
quality gate passes.

## Downstream use

Only main documents passing the frozen structural and dual-review quality
gate may enter the count-neutral boundary experiment. Operational failures,
pilot outputs, and all confirmation2 outputs are excluded.
