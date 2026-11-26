# SWAN bank100 matched-form microfact machine-null replication

Date: 2026-09-15. Frozen before source selection and generation. This experiment
does not inject a watermark or run an attack.

## Motivation

The preceding `swan_bank100_null_calibration1` experiment passed its independent
human holdout FPR gate, but only 13/30 five-sentence machine summaries passed the
frozen quality gate. More importantly, five long sentences do not match the
short-sentence representation required by the observed SWAN AMR compatibility
constraint. This replication therefore evaluates a new, independent machine
null cohort in the same 15-microfact form intended for any later injection
pilot. It does not alter the previous 13/30 result or its stop decision.

The generation changes are based only on already frozen failures:

- exact JSON construction addresses malformed arrays and sentence-count
  ambiguity caused by abbreviations;
- a narrower 7--10 word item range addresses the observed negative relation
  between sentence length and AMR compatibility;
- explicit dominant-topic ordering addresses prior coherence failures;
- one proposition and an explicit referent per item address atomicity and
  unresolved-reference failures.

## Independent source cohort

- Stream the pinned C4 validation revision from row 1540.
- Select the earliest 30 records satisfying all frozen rules.
- Normalize whitespace and require 350--800 words.
- Require at least 15 NLTK sentences containing at least 7 words.
- Require at least 85% exact-normalized uniqueness among those sentences.
- Require a complete terminal mark.
- Reject duplicate normalized text or URL observed earlier in the same stream.
- Scan at most 3000 rows after row 1540.
- Do not inspect generated text, AMR, S2Match, or detector results when selecting
  or replacing sources. No replacement documents are permitted.

## One-shot microfact generation

- Model: `deepseek-v4-flash`, temperature 0, maximum 900 output tokens.
- Request JSON-object response mode.
- Each document receives exactly one generation attempt.
- The only accepted schema is `{"facts": [15 strings]}`.
- Each string must contain 7--10 whitespace-separated words, exactly one
  complete declarative sentence, and exactly one factual proposition.
- Each item must use an explicit referent, be source-supported, and end in one
  period. Internal periods, question marks, exclamation marks, abbreviations
  containing periods, headings, labels, and list markers are forbidden.
- The 15 facts must cover one dominant source topic, follow a coherent order,
  and avoid duplicate claims.
- The saved machine passage is the exact stripped facts joined with one space.
  No fact repair, deletion, rewriting, retry, or selective replacement is
  allowed.

## Frozen quality gate

All 30 generations are frozen before reviews begin.
Every allocated document receives both reviews. If strict generation decoding
fails, reviewers receive the unmodified raw response as the candidate and the
document remains structurally invalid regardless of review output.

Structure requires:

- exact schema and exactly 15 nonempty strings;
- every item has 7--10 whitespace words;
- every item is one NLTK sentence with one terminal period and no internal
  sentence punctuation;
- no newline or list prefix;
- all normalized items are unique;
- the joined passage contains 105--150 words and exactly 15 NLTK sentences.

The unchanged standalone style review from prior experiments requires fluency,
coherence, and nonredundancy all at least 4/5, with no severe problem.

The source-relative review requires:

- faithfulness at least 4/5;
- no unsupported claim or contradiction;
- every item atomic and self-contained;
- no duplicate fact pair or issue record.

A document is quality-valid only if all structure, style, factuality, and
atomicity checks pass. At least 18/30 must pass before the machine-null sample
size gate passes. Failed documents remain in the allocated denominator.

## Frozen bank100 evaluation

- Parse all 15 sentences of every quality-valid document once with the pinned
  local CPU AMR parser.
- Transform parser output through the existing SWAN template pipeline.
- Match against the fixed official bank100 with sentence green threshold
  `S2Match >= 0.65`.
- Skip templates whose count upper bound is below 0.65 and stop at the first
  green template.
- Save every first S2Match observation; never rerun based on its value.
- Report the fraction of sentences whose count upper bound reaches the
  injection threshold 0.75 as a representation diagnostic. Do not filter
  documents or sentences by this diagnostic.

The calibrated detector is frozen from
`swan_bank100_null_calibration1/summary.json`:

- `lambda_hat = 0.10655737704918032`;
- strict document threshold `z > 2.1265867503525167`.

Also report the fixed reference `lambda=0.25, z>2.33`. Do not re-estimate either
rule on this cohort.

## Decision rule

A separately preregistered bank100 injection pilot may be designed only when:

- at least 18/30 allocated documents are quality-valid; and
- calibrated machine document FPR is at most 10%.

Otherwise stop this matched-form bank100 route. Passing this gate is not a
watermark TPR, injection-success, or attack result and does not itself authorize
injection.

## Budget, recovery, and evidence boundary

- API cap: 91 calls, consisting of one connectivity probe, 30 generations, 30
  style reviews, and 30 source/atomicity reviews.
- Maximum local parser calls: 450 sentences.
- API calls are journaled before transmission; uncertain calls are not retried.
- Generation, review, parser, and score artifacts are document checkpoints.
- Resume must not issue completed API requests or reload parser/S2Match workers
  when all checkpoints exist.
- Audit replays saved API calls and reconstructs deterministic derived fields
  without new API, neural parser, or S2Match calls.
- The same service model generates and reviews text; this is not independent
  human quality validation.
- Report no watermark TPR, attack ASR, or population-wide machine FPR.
