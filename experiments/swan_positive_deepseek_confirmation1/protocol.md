# DeepSeek SWAN positive confirmation protocol

## Purpose and claim boundary

This experiment asks whether the current non-thinking
`deepseek-flash` endpoint can supply normal-length, quality-qualified SWAN
positive documents when it is used only as the generation backend for the
frozen official SWAN prompt, AMR parser, template transformation, and
S2Match acceptance path.

DeepSeek is not the paper's Claude backend and is not an official-model
replication. A successful collection establishes a traceable positive asset
for the later boundary audit; it does not by itself establish detector TPR,
attack success, or model equivalence.

## Independence

- Dataset: `allenai/c4`, `realnewslike`, revision
  `1588ec454efa1a09f29cd18ddd04fe05fc8653a2`.
- Source shard: train shard 9 of 512.
- Allocate the first 35 eligible rows in source order after excluding every
  normalized text and URL identity found in the pre-allocation workspace
  history snapshot.
- The first 5 selected records are pilot sources and the next 30 are main
  sources.
- Sources cannot be replaced, reordered, or moved between phases.
- The prior shard-8 official-Claude allocation and the five observed
  DeepSeek preflight sources are historical exclusions, not inputs.

Source preparation may make one public C4 request. It makes no model,
parser, S2Match, detector, or attack call.

## Frozen generation configuration

- Endpoint: `https://api.deepseek.com/chat/completions`.
- Requested and required returned model: `deepseek-flash`.
- Thinking: disabled.
- Temperature: `0.7`.
- Declared top-p: `0.9`.
- Maximum output: `50` tokens per attempt.
- Documents: 5 pilot plus 30 disjoint main.
- Slots per document: 16.
- Acceptance: the official SWAN candidate AMR has S2Match `>= 0.75` against
  the sampled target template.
- Slot schedule: at most 128 attempts, at most 26 templates, and at most 5
  retries per template. The 130-attempt template capacity is truncated by
  the 128-attempt slot cap.
- An exhausted fallback is recorded but never accepted.
- A failed slot terminates that document; later allocated documents remain
  in the denominator.
- Prompt construction, response parsing, AMR parsing, template
  normalization, and S2Match decision use the frozen official code path.

Every remote request is journaled before transport. A transmitted request
without a definitely complete valid response is marked uncertain and blocks
automatic continuation. It is never silently retried. The credential is read
only by the `run` stage from a mode-600 file and is never written to an
artifact.

## Quality gate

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
main authorization. Pilot documents never enter the main confirmatory
cohort.

## Observation and tuning rule

There is no within-experiment tuning. After any model output is observed, the
only permitted decisions for this experiment are:

- continue the same frozen phase within its call and USD ceilings;
- stop the phase;
- if the pilot gate passes, authorize the already frozen main phase; or
- close this experiment and preregister a new development experiment.

Changing the prompt, model, source, source order, template count, retry count,
trial cap, S2Match threshold, slot count, length gate, leakage rule, or human
quality rule after observing output invalidates continuation as an independent
confirmation. Any later tuning must use a new experiment name, a new history
snapshot, wholly unseen sources, a newly frozen budget, and must not relabel
this experiment's pilot or main outputs as confirmatory evidence.

Thus "tuning after observing results" means learning from a completed or
stopped experiment only when designing a separate future experiment. It does
not mean editing this runner and resuming on the same sources.

## Budget and authorization

Preparation computes a conservative all-cache-miss cost bound from the exact
frozen prompts and writes separate inactive pilot and main authorization
templates.

- Pilot hard call cap: 1 model probe plus
  `5 * 16 * 128 = 10,240` generation calls.
- Main hard call cap: `30 * 16 * 128 = 61,440` generation calls.
- Each phase has a separately frozen USD ceiling with 25 percent contingency.
- Main authorization is impossible before the frozen pilot quality gate.
- A positive per-command `--max-new-calls` is an additional cap and never
  expands the phase authorization.

The user's account balance is not an experimental budget. No amount beyond
the generated authorization artifact is approved.

## Downstream handoff

Only main documents that pass the complete quality gate may be interpreted as
quality-qualified positives. The later count-neutral experiment still reports
all 30 allocated main sources and every generation, quality, construction,
and baseline-detection exclusion in its attrition denominators.

The downstream boundary experiment must freeze its transformations before
loading positive detector scores. It must preserve lexical sequence, lexical
case, punctuation multiset, and detector-unit count between its A and B arms.
