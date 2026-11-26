# SWAN positive-asset audit and independent collection protocol

Protocol date: 2026-09-16

Status: asset audit complete; collection protocol frozen but execution is not
authorized.

## 1. Purpose and claim boundary

This protocol first asks whether the public SWAN release or any existing local
artifact supplies a traceable, independent, normal-form, quality-qualified
SWAN-positive document set. It then defines the smallest new collection that
could supply a fresh 30-document main cohort without continuing or tuning the
terminated `swan_final_confirmation1` run.

This is an asset-collection protocol, not an attack experiment. It authorizes
no boundary transformation, AMR mechanism test, detector calibration, ASR
estimate, or paper-level confirmatory claim.

The public-asset conclusion is scoped to the locations and snapshot recorded
in `manifest.json`. Failure to find a release there is not a claim that no
public or private copy exists anywhere.

## 2. Existing-asset joint gate

An existing document qualifies only if all four gates are supported by saved
evidence:

1. **Traceable SWAN injection:** the text has a complete SWAN generation trace
   or is an official pre-generated SWAN release. A detector hit alone, an AMR
   bank example, an unwatermarked control, and a failed-injection fallback do
   not satisfy this gate.
2. **Independent document:** the unit is a standalone document allocated
   independently of other units. Nested prefixes and cross-document oracle
   concatenations do not count as independent documents.
3. **Normal form:** the document contains 100--220 whitespace-delimited words
   and at least 8 sentence units under the frozen segmenter.
4. **Blind quality:** two human raters, blind to generation path, injection
   status, AMR, S2Match, and detector output, both score fluency, coherence,
   nonredundancy, and prompt consistency at least 4/5 with no severe error.

Original detector positivity is reported as an outcome and is never an
inclusion gate. A missing quality review is `not_assessed`, not a quality
failure. A generation fallback is `injection_failed`, not a watermarked
positive and not an attack success.

## 3. Public-source audit

The fixed upstream target is:

- repository: `https://github.com/amazon-science/SWAN`;
- main commit: `2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a`;
- paper: `https://arxiv.org/abs/2605.04305v1`;
- query date: 2026-09-16.

The audit checks the recursive tree at that commit, all reachable public git
objects and branches, GitHub releases and tags, repository metadata, README
generation instructions, the paper's data/code links, and targeted
HuggingFace and Zenodo searches. Exact URLs and observed facts are frozen in
`manifest.json`.

The README identifies C4 REALNEWS as prompts and human references. It instructs
users to run `injection/watermark_generation.py` and save a new local
`output/watermarked` dataset. Therefore C4 source text, human AMRs, AMR banks,
and normalized template examples are not pre-generated watermarked documents.

## 4. Independence from the terminated run

This protocol is not a continuation of
`experiments/swan_final_confirmation1/`.

- No checkpoint, accepted-slot rate, or partial baseline from that run may be
  reused for model, prompt, threshold, budget, or source selection.
- The old 250 source allocations on C4 train shard 6 and 500 controls on shard
  7 remain excluded.
- A fresh prior-identity snapshot must include every existing project source,
  including the terminated run, before any new source is allocated.
- Any change after observing pilot output requires a new experiment name, a
  new pilot, and a new disjoint main allocation. Pilot data may never enter
  the main cohort.

## 5. Frozen new-source allocation

- Dataset: `allenai/c4`, configuration `realnewslike`.
- Revision: `1588ec454efa1a09f29cd18ddd04fe05fc8653a2`.
- Candidate stream: train shards beginning at shard 8, in increasing shard and
  row order.
- Eligibility before generation: nonempty source, nonempty extracted prompt,
  and no normalized-text or URL collision with the fresh prior-identity
  snapshot or an earlier new allocation.
- Selection must not inspect AMR, S2Match, detector output, sentence-template
  coverage, future boundary-exchange feasibility, or generated-text quality.
- Freeze the first 35 eligible identities before generation. Assign the first
  5 to `pilot` and the next 30 to `main`.
- No source replacement is allowed after allocation.
- Prompt extraction is the first 32 words using the upstream SWAN extractor.

## 6. Frozen generation configuration

Generation must use the public SWAN injection path at commit
`2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a` without local prompt,
acceptance, parser, normalization, or matching changes.

- backend: AWS Bedrock;
- requested model:
  `us.anthropic.claude-sonnet-4-5-20250929-v1:0`;
- interpretation: current public-repository default, explicitly not the
  retired Claude 3.5 Sonnet v2 used for the paper;
- bank: public `amr_bank_50.json`;
- examples: public `normalized_amr_examples.json`;
- sentence slots: exactly 16 per allocation;
- maximum new tokens: 50 per request;
- temperature: 0.7;
- top-p: 0.9;
- maximum templates per slot: 10;
- maximum retries per template: 5;
- maximum total trials per slot: 50;
- target acceptance: S2Match at least 0.75;
- maximum generation requests: `35 * 16 * 50 = 28,000`, plus one model
  identity probe.

The returned model identity, region, dependency hashes, parser weights,
tokenizer files, bank, examples, and exact upstream source files must be
frozen in a pre-execution manifest. If the requested model is unavailable,
the run stops before generation. Substitution is not allowed inside this
protocol.

Every request, response, sampled template, parsed candidate, S2Match score,
accept/reject decision, and fallback must be journaled. Empty, truncated,
failed, uncertain, and exhausted attempts consume budget and are not retried
outside the fixed slot budget.

## 7. Baseline qualification

Generation and qualification are evaluated on the full 16-slot output; no
detector-guided prefix or sentence selection is permitted. A document passes
the pre-detection baseline gate only when:

1. all 16 slots produce complete, nonempty, single-sentence outputs;
2. every retained slot was accepted against its sampled target at S2Match
   `>= 0.75`; fallback slots fail this gate;
3. the concatenated text contains 100--220 whitespace-delimited words;
4. the frozen NLTK segmenter returns exactly 16 units;
5. no AMR role marker, placeholder, or generation commentary is present;
6. both blind human raters pass all four quality dimensions at `>= 4/5` with
   no severe error.

Rater disagreements fail the pilot gate and are adjudicated for the main
cohort by a third equally blinded rater. Quality packets contain only a random
text ID, the source prompt, and the generated passage. Quality labels are
frozen before any detector result is computed.

## 8. Pilot and main separation

The 5 pilot allocations use the complete frozen configuration above. The main
phase proceeds only if at least one pilot document passes the full
pre-detection baseline gate. This is a pipeline-feasibility rule, not an
effect-size estimate.

Pilot output may reveal implementation defects but may not select or alter a
model, prompt, sentence count, threshold, retry budget, quality rubric, or
source filter. A defect correction requires a documented code-only amendment
and complete pilot restart on newly allocated sources. Any scientific
configuration change requires a new protocol and cannot reuse these pilot or
main identities.

If the pilot passes, all 30 already frozen main allocations are generated.
All allocations and failures remain in the denominator. The number of
joint-qualified main documents is an outcome; there is no replacement to
force a target count.

## 9. Detection and later BEA work

After all main generation traces and quality labels are frozen, the public
SWAN detector may be run on every main output. Original TPR is reported over
all 30 allocations and separately over the pre-detection qualified subset.
Original detection never changes membership.

Count-neutral Boundary-Exchange Attack construction is outside this protocol.
If enough main assets qualify, a separate preregistration must select
merge/split positions without detector feedback, retain every construction
failure in its denominator, and preserve the frozen count-neutral rules. The
existing short-30 rule set may not be relaxed retrospectively.

## 10. Execution lock and required artifacts

No collection is authorized in the present audit because it would require a
paid remote model. Before execution, the user must explicitly authorize the
budget and a pre-execution manifest must freeze all identities and runtime
hashes. This audit itself makes zero API, model, parser, S2Match, detector, or
attack calls.

Required collection artifacts are:

```text
prior_identity_snapshot.json
source_manifest.json
runtime.json
model_probe.json
calls/
generation_traces/
baselines/
quality_packet.json
quality_labels.json
original_detection.json
summary.json
audit.json
recovery_verification.json
report.md
```

The independent audit must reconstruct every gate from raw journals with
network, remote generation, neural parser loading, and new S2Match calls
disabled.
