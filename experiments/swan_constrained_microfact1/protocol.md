# SWAN constrained microfact construction preflight

## Scope

This is a paired development preflight over the same five source documents used
by `swan_microfact_sequential2`. It tests whether token-level constrained local
decoding can solve the previously observed sentence-length failure without
using AMR or detector scores during generation or selection.

The sources and the prior prompt-only outcomes are already known. This is not
an independent test and cannot establish attack success, TPR, FPR, or domain
generalization.

## Frozen sources and output

- Sources: the five frozen source records from
  `swan_microfact_sequential2/manifest.json`.
- Facts per document: 15.
- Required fact length: 7 to 10 whitespace-delimited words.
- Required passage length: 105 to 150 words.
- Every fact must be one nonempty declarative sentence ending in exactly one
  period, with no other period, question mark, exclamation mark, newline,
  heading, label, or list marker.
- All allocated documents and slots remain in the denominator.

## Local model and constrained decoding

- Model: local `Qwen/Qwen2.5-0.5B-Instruct`, revision
  `7ae557604adf67be50417f59c2c2f167def9a775`.
- Device: MPS when available, otherwise CPU.
- Dtype: float16 on MPS, float32 on CPU.
- Candidate budget: eight candidates per slot in one model call.
- Sampling: temperature 0.7, top-p 0.9, maximum 48 generated model tokens.
- Seed: SHA-256-derived and fixed by source identity and slot.
- No candidate retries or additional candidates are permitted.

The logits processor masks EOS and all token pieces containing `.`, `!`, `?`,
newline, carriage return, or special-token syntax before seven words. Content
token pieces that contain more than one whitespace field are also masked, so a
single token cannot jump over the ten-word limit. From seven through nine words
the standalone period token is allowed. At ten words the period token is
forced; immediately after the period EOS is forced.

Post-decoding validation remains mandatory. A decoder defect is a structural
failure and does not authorize repair or regeneration.

## Detector-blind candidate selection

For each slot, candidate eligibility is fixed before generation:

- the hard structural checks pass;
- the normalized sentence is not an exact prior-fact duplicate;
- the maximum content-word Jaccard similarity to a prior fact is at most 0.75;
- at least 60% of candidate content-word occurrences appear in the source;
- the sentence does not begin with an unresolved pronoun.

Among eligible candidates, select by:

1. greater source content-word coverage;
2. lower maximum prior-fact Jaccard similarity;
3. lower candidate index.

If none is eligible, retain the structurally valid candidate with the same
ordering, mark the slot as a deterministic fallback, and do not add candidates.
If no candidate is structurally valid, retain candidate zero and mark the slot
failed. AMR, S2Match, watermark detection, and reviewer outputs are forbidden
selection inputs.

The document-level deterministic selection gate requires all 15 facts to pass
hard structure, at least 12 of 15 slots to avoid fallback, and all selected
facts to be normalized-unique.

## Quality review

After all local generation is frozen, use one style review and one
source-grounding review per document. Review calls use temperature zero and are
written to the request journal before transmission.

Quality requires:

- deterministic structure/selection gate;
- fluency, coherence, and nonredundancy each at least 4/5;
- no severe style problem;
- source faithfulness at least 4/5;
- atomicity and self-containment each at least 4/5;
- no unsupported claim, contradiction, duplicate fact, or issue item.

The API cap is 11 calls: one connectivity probe and ten reviews. Review parse
failure is a failed gate. There are no retries or post-hoc label repairs.

## AMR graph-scale gate

Only quality-passing documents may enter local AMR parsing.

- Bank: official bank100.
- S2Match count upper-bound threshold: 0.75.
- Sentence scale-compatible: 6 to 20 transformed triples and at least ten
  count-compatible bank100 templates.
- Document graph pass: exactly 15 parsed facts, at least 10 scale-compatible
  facts, and median transformed graph size from 8 to 16 triples.
- No S2Match optimization is run.

The route advances to a new independent 30-document machine-null validation
only if at least 3/5 documents pass both quality and graph gates. Otherwise this
local constrained-decoding configuration stops.

## Accounting and recovery

- Local model calls: 75; generated candidates: 600.
- Maximum external API calls: 11.
- No watermark injection, detector evaluation, attack, ASR, TPR, or FPR.
- Generation, review, and parser artifacts are checkpointed.
- S2Match randomness is not invoked.
- Offline audit reconstructs prompts, token decoding, candidate eligibility,
  selection, quality labels, parser transformations, and summary statistics.
- Once complete, recovery must succeed with network requests, local generation
  model loading, AMR parser loading, and S2Match disabled.
