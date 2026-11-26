# SWAN DeepSeek span-plan deterministic compiler preflight

## Scope

This paired development preflight reuses the five frozen sources from
`swan_microfact_sequential2`. It tests whether DeepSeek can supply semantic
source spans while a deterministic local compiler, rather than prompt-only word
counting, controls the final microfact representation.

The source documents and earlier outputs are already known. Results are
development evidence only, not an independent validation, attack result, TPR,
FPR, or domain-generalization result.

## Fixed API budget

- Model: `deepseek-v4-flash`.
- One connectivity probe.
- Two planning calls per source, each requesting exactly 30 plans.
- One style and one grounding review per source.
- Total cap: 21 API calls.
- Planning and review temperature: zero.
- Planning maximum output: 6000 tokens per batch.
- No retry, repair, replacement source, or extra candidate batch.
- Every request is journaled before transmission.

Each planning response must be a JSON object containing only `plans`. Every plan
must contain exactly four nonempty string fields:

```text
subject
predicate
object
evidence
```

The second request receives the valid compiled facts retained from the first
batch as an avoid list. This is fixed sequential conditioning, not adaptive
budget expansion.

## Deterministic compiler

For each plan, whitespace is normalized and the following checks are applied:

- `evidence` is an exact case-sensitive substring of the frozen source;
- subject, predicate, and object are exact, ordered, nonoverlapping substrings
  of evidence;
- none of the three spans contains a period, question mark, exclamation mark,
  newline, or carriage return;
- each span starts and ends with an alphanumeric character or apostrophe;
- the compiled sentence `subject + predicate + object + "."` contains 7 to 10
  whitespace-delimited words and exactly one terminal period;
- the sentence does not begin with an unresolved pronoun;
- it is not a normalized duplicate of a previously selected fact;
- maximum content-word Jaccard similarity with previously selected facts is at
  most 0.75.

Plans are processed in fixed batch and array order. The first 15 eligible
compiled facts are selected. There is no ranking by model score, AMR, S2Match,
watermark detection, or reviewer output. Unused and failed plans remain saved.
Fewer than 15 eligible facts is a construction failure; no fallback sentence is
invented.

## Quality gate

All five allocated documents remain in the denominator. A document passes
construction only with exactly 15 unique compiled facts, each satisfying the
compiler, and 105 to 150 total words.

After all planning artifacts are frozen, every document receives one style and
one source-grounding review. Review parse failure is a failed gate. Quality
requires:

- construction pass;
- fluency, coherence, and nonredundancy each at least 4/5;
- no severe style problem;
- faithfulness at least 4/5;
- atomicity and self-containment each at least 4/5;
- no unsupported claim, contradiction, duplicate fact, or issue item.

## AMR graph-scale gate

Only quality-passing documents may enter the local AMR parser.

- Bank: official bank100.
- Sentence scale-compatible: 6 to 20 transformed triples and at least ten bank
  templates satisfying the count upper bound at `U >= 0.75`.
- Document pass: exactly 15 parsed facts, at least 10 scale-compatible facts,
  and median transformed graph size from 8 to 16 triples.
- No S2Match optimization is run.

At least 3/5 documents must pass both quality and graph gates to justify a new
independent 30-document machine-null validation. Otherwise this DeepSeek
span-compiler route stops.

## Audit and recovery

The offline audit replays all 21 journaled requests without network access,
strictly decodes planning/review JSON, recompiles every saved plan, reconstructs
selection and quality labels, and rebuilds parser-derived fields from saved raw
AMR. It does not issue new API, parser, S2Match, injection, detection, or attack
calls.

After completion, recovery must preserve stable artifact hashes while network
requests, AMR parser loading, and S2Match execution are disabled.
