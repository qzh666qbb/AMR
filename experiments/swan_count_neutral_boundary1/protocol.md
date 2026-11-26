# SWAN count-neutral boundary-exchange feasibility experiment

## Question

Can the frozen 30-document SWAN short-text cohort support a lexical-sequence
preserving sentence-boundary exchange that keeps the detector unit count
constant?

This is a construction-feasibility experiment. It does not authorize new text
generation, source replacement, detector-guided construction, or relaxation of
the text-validity rules after inspecting the cohort.

## Frozen source

- Use all 30 baseline JSON files from `confirmation_three_arm30/baselines`.
- Use the five sentence strings saved in each baseline's detector details.
- Retain the historical public-threshold positive indicator `z > 2.33`.
- Do not resume or read checkpoints from `swan_final_confirmation1`.

The official SWAN checkout and prior normal-length searches are inventoried
only to establish whether a released or already qualified positive cohort
exists. Their texts cannot be substituted into this cohort.

## Boundary exchange

For each document:

1. Find an existing sentence that can be split at either a semicolon or a
   coordinating verbal conjunct with its own explicit subject.
2. Require both resulting clauses to have an explicit subject, a finite
   dependency root, and at least three lexical tokens.
3. Find a different adjacent sentence pair whose members are period-final
   explicit-subject finite clauses and share at least one non-stopword content
   lemma.
4. Join that pair with a semicolon and split the first eligible clause.
5. Select by source order: earliest split sentence, then earliest merge
   boundary. Detector scores are unavailable to construction.

Every selected exchange must preserve the case-insensitive lexical token
sequence and order, preserve the NLTK sentence count, and apply its split and
merge to different source sentences.

The three future detector conditions are:

- `original`: the five frozen source units;
- `exchange`: the count-neutral exchanged units;
- `restored`: the exact original text and five units.

## Decision gate

At least one historically detected document must admit a valid exchange.

- If zero documents pass, stop before AMR parser loading, S2Match, detection,
  quality claims, or mechanism statistics. Report construction coverage as a
  negative feasibility result.
- If at least one passes, run the local parser and public SWAN detector on the
  frozen `original`, `exchange`, and `restored` units. The result remains a
  pilot unless a separately justified normal-length, quality-qualified cohort
  is available.

## Reporting boundary

A zero result means only that this short five-sentence cohort cannot realize
the conservative count-neutral intervention. It does not show that
count-neutral boundary exchange is impossible on normal prose, and it does not
confirm or refute a detector effect.
