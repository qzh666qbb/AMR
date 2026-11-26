# SWAN sequential microfact construction preflight

Date: 2026-09-15. Frozen before source selection and generation. This is a
bounded representation-development experiment. It does not inject or detect a
watermark and does not run an attack.

## Motivation

`swan_bank100_microfact_null1` showed that one-call construction of 15
microfacts failed the strict structure gate for all 30 allocated documents.
Strict JSON decoded for 7/30; a one-character diagnostic repair recovered the
other 23, but only 137/450 resulting facts had 7--10 words and no document met
all item-length constraints. Source factuality and atomicity each passed 29/30,
so this experiment isolates output construction granularity rather than
changing the factuality standard.

The tested hypothesis is:

> Generating one 7--10 word fact per call, while exposing the prior facts from
> the same document, can produce a coherent, source-supported 15-fact document
> with graph scale suitable for a later SWAN injection pilot.

## Data

- Use the pinned C4 validation revision.
- Start after all source rows exposed by the previous experiment, at row 1636.
- Select the earliest five documents satisfying the same frozen source screen:
  350--800 words, at least 15 NLTK sentences of at least 7 words, at least 85%
  normalized sentence uniqueness, and complete terminal punctuation.
- Reject duplicate text or URL observed earlier in the stream.
- Scan at most 3000 rows after row 1636.
- Do not select or replace sources using generation, quality, AMR, or detector
  results.
- Record every source-stream transport attempt. The first attempt timed out
  before a manifest or selected-source artifact was written; a retry uses the
  identical deterministic scan.

## Sequential generation

- Model: `deepseek-v4-flash`, temperature 0.
- Allocate exactly 15 ordered slots per document.
- Each slot receives exactly one API call and at most 48 output tokens.
- The call receives the complete source and all prior slot outputs for that
  document.
- Output must be exactly one declarative sentence of 7--10
  whitespace-separated words.
- The sentence must contain one source-supported proposition and an explicit
  referent, remain on the dominant topic established by prior facts, and add a
  distinct claim.
- The only period must be the final character. Abbreviations with periods,
  decimal notation, question marks, exclamation marks, labels, quotes, list
  markers, and commentary are forbidden.
- A malformed or out-of-range slot is retained. There are no retries, repairs,
  deletions, or replacement slots.
- The document is the exact stripped slot outputs joined with one space.

All 75 slot responses are frozen before any quality review.

## Quality gates

Structure requires:

- 15 nonempty completed responses;
- every response is one line and one NLTK sentence;
- every sentence has 7--10 whitespace words;
- every sentence has exactly one terminal period and no internal sentence
  punctuation;
- no list prefix;
- all normalized sentences are unique;
- the joined document has exactly 15 sentences and 105--150 words.

The unchanged standalone style review requires fluency, coherence, and
nonredundancy all at least 4/5 with no severe problem.

The unchanged source-relative microfact review requires faithfulness at least
4/5, no unsupported claim or contradiction, every fact atomic and
self-contained, no duplicate pair, and no issue record.

A document is quality-valid only when all gates pass. Failed documents remain
in the five-document denominator.

## AMR graph-scale preflight

Only quality-valid documents are parsed with the pinned local CPU AMR parser.
Every saved parser graph is transformed through the existing SWAN template
pipeline. No S2Match optimization is run.

For each sentence, compute the count upper bound against all 100 official bank
templates at the injection threshold 0.75. A sentence is scale-compatible when:

- its transformed graph has 6--20 S2Match triples; and
- at least 10 bank100 templates have count upper bound at least 0.75.

A document passes graph scale when all 15 facts parse, at least 10/15 are
scale-compatible, and the median transformed graph size is 8--16 triples.

## Continuation rule

At least 3/5 allocated documents must pass both quality and graph-scale gates
before a separately frozen 30-document sequential machine-null replication may
be designed. Otherwise stop this construction route.

Passing does not authorize watermark injection and is not evidence of
injection success, detector TPR, attack ASR, or FPR.

## Budget and recovery

- API cap: 86 calls: one connectivity probe, 75 generation calls, five style
  reviews, and five source/atomicity reviews.
- Maximum local neural parser calls: 75 sentences.
- API calls are journaled before transmission; uncertain calls are not retried.
- Slot, document, review, and parser checkpoints are immutable.
- Resume must use existing checkpoints and must not repeat API or parser calls.
- Audit replays all saved requests and reconstructs deterministic derived data
  without new API, parser, or S2Match calls.
- The same service model generates and reviews text; the quality gate is not an
  independent human evaluation.
