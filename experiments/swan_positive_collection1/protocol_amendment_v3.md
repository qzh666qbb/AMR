# SWAN positive collection execution amendment

Amendment date: 2026-09-16

Status: frozen before any model probe or generation; execution remains
unauthorized.

## 1. Scope

This amendment resolves implementation defects discovered while binding the
frozen positive-collection protocol to the exact public SWAN commit
`2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a`. It does not alter the 35 source
identities, 5/30 pilot-main split, model request ID, generation prompt,
sentence count, AMR bank contents, prompt examples, parser, normalization,
S2Match threshold, retry budget, quality gate, or stopping rule.

No generated output was observed when selecting these corrections. The
amendment is an implementation and provenance correction, not a
data-dependent scientific change.

## 2. Exact upstream boundary

The clean checkout in `third_party/SWAN_official_2ca0c207_clean` is the source
of the following official functions:

- `load_amr_examples`;
- `build_system_prompt`;
- `build_user_prompt`;
- `amr_instruction_completion`;
- AMR parsing, normalization, template construction, and S2Match scoring.

The checkout must remain clean at the frozen commit and tree. The external
runner may replace only the following runtime bindings:

- the module-level template RNG;
- `BedrockManager`, with a journaled single-transport-attempt adapter;
- `parse_amr` and `decide_s2match_match`, with transparent trace wrappers.

The wrappers must call the original parser and matcher and may not change
their returned graph, score, threshold comparison, prompt, or candidate.

## 3. Deterministic template sampling

The official loader returns a Python `set`, then the injection function samples
from `list(amr_bank)`. That order is not stable across interpreter hash seeds.
The amended runner therefore supplies the same 50 unique official bank
templates in their saved JSON file order.

Each allocation and slot uses an isolated `random.Random` instance with:

```text
int(sha256("swan-positive-collection1:template:{allocation_id}:{slot}")[:16], 16)
```

This fixes an otherwise undefined ordering and RNG state. It does not add,
remove, weight, rank, or score a template.

## 4. Deterministic S2Match calls

The installed S2Match implementation calls `random.seed()` without an
argument during mapping initialization, which discards an external seed. For
attempt `a`, the runner first seeds Python and NumPy with:

```text
int(sha256("swan-positive-collection1:s2match:{allocation_id}:{slot}:{a}")[:8], 16)
```

Within that single-threaded score call only, a no-argument
`random.seed()` is a no-op; any explicit seed remains effective. The original
RNG function and both RNG states are restored immediately after scoring.
Parallel scoring is forbidden.

## 5. Request semantics and journaling

For Claude Sonnet 4.5, the official Bedrock wrapper removes `top_p` when
`temperature` is present. The protocol's `top_p=0.9` is retained as the
declared CLI value, while every journal must record `effective_top_p=null`.
The effective request therefore contains `temperature=0.7` and no `top_p`.
This is a clarification of exact official behavior, not a claim that both
parameters reached the service.

Every logical candidate request is written as `in_flight` before transport.
The wrapper performs exactly one `InvokeModel` transport attempt. The official
wrapper's hidden 20-attempt retry loop is not used because it conflicts with
the frozen requirement that every transmitted request consume budget and be
auditable. A transport exception or malformed response becomes
`failed_or_uncertain` and is never retried automatically.

For every completed candidate, the following are frozen:

- requested inference-profile ID, region, complete effective request body,
  request hash, AWS request ID, and provider response body;
- sampled template and index;
- candidate text and stop reason;
- raw parsed AMR and final normalized candidate template;
- S2Match seed, score, threshold, and acceptance decision.

The official function's final returned candidate is joined to its final trace.
An exhausted last-candidate return is explicitly `fallback=true` and
`accepted=false`; it cannot satisfy the baseline injection gate.

## 6. Model-profile evidence

Amazon Bedrock `InvokeModel` requires `modelId` in the request but its
top-level response schema does not return `modelId`. Therefore the old phrase
"returned-model identity" is replaced by the following auditable evidence:

1. freeze `GetInferenceProfile` metadata for the exact requested profile ID;
2. freeze one minimal `InvokeModel` request naming that profile;
3. freeze the AWS request ID, full provider response body, and any
   provider-reported model field.

This proves successful dispatch to the requested inference profile under the
recorded request. It does not claim that Bedrock independently returned the
same profile ID in the inference response.

Reference:

- https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_InvokeModel.html
- https://docs.aws.amazon.com/bedrock/latest/APIReference/API_GetInferenceProfile.html

## 7. Authorization and execution order

No AWS control-plane lookup, model probe, generation, parser, or S2Match call
is authorized by this amendment.

Before the probe, all of the following must be true:

1. an independent environment exactly matches every official package pin;
2. S2Match plus the official patch, parser/tokenizer, GloVe, NLTK, and spaCy
   resources are present and hashed;
3. `execution_contract_v3.json` passes its independent offline audit;
4. the user explicitly approves a maximum US-dollar budget and model-call
   count in `budget_authorization.json`.

The authorization must bind the model ID, region, source manifest hash, and
execution-contract hash. The pilot authorization cap includes the one model
probe and at most `5 * 16 * 50 = 4,000` generation requests. A smaller
per-invocation limit may pause execution but cannot expand the approved cap.

The runner must enforce both limits. For the frozen `us.` geographic profile,
the spending guard uses a conservative `$3.30/M` input and `$16.50/M` output
bound (the published `$3/M` and `$15/M` base rates plus 10 percent). Before
transport it treats every UTF-8 byte in the exact serialized request body as
one input token, adds a 1,024-token protocol-overhead reserve, and reserves all
requested output tokens. A call is rejected if completed estimated cost plus
that reserve exceeds `max_cost_usd`. After a response, provider-reported input
and output usage and their estimated billed cost are frozen. If actual usage
exceeds the reserve, execution stops as a contract violation.

The main cohort remains unauthorized even if the pilot is authorized. It
requires the frozen pilot gate to pass and a separate main-phase budget
authorization. Pilot outputs cannot alter parameters or replace sources.

## 8. Recovery and reporting

Complete calls replay only when their request hash is identical. An
`in_flight` or `failed_or_uncertain` call blocks automatic continuation.
Completed slots and documents are immutable. Any recovery decision requires a
separate audit record and may not increase the fixed slot or global request
budget.

Until generation and all pre-detection quality labels are complete, no
detector, attack, TPR, ASR, or mechanism result may be reported. Source texts
remain prompts, not SWAN-positive documents.
