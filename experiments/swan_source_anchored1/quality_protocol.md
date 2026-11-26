# Blinded Quality Protocol

Date: 2026-09-19

Two different human reviewers independently complete every packet. Reviewer
identity, completion time, independence declaration, packet hash, and every
item-level rating are mandatory. Language-model judgments may be retained as
exploratory notes but cannot populate Reviewer A or Reviewer B.

## Baseline review

The packet shows the source window and generated document under a random blind
ID. It does not show experiment phase, allocation ID, templates, AMRs,
S2Match, acceptance/fallback status, ranks, or detector values.

Rate each item from 1 to 5 on:

- coherence;
- naturalness;
- readability;
- compatibility with the supplied source.

Mark each issue as true or false:

- truncation;
- repetition;
- topic splice;
- obvious factual conflict;
- role conflict;
- negation, modality, time, place, or quantity conflict;
- unclear reference;
- AMR or placeholder leakage;
- external facts not verifiable from the supplied source.

One review passes only when all four ratings are at least 4 and no listed
quality issue is present. The final item passes only when both reviewers pass
it. Disagreement is conservatively a failure; no post-hoc adjudication is
used in the confirmatory gate.

## Pair review

The packet shows original and transformed text in independently randomized
left/right order. It does not reveal condition identity.

Rate coherence, naturalness, and readability for both sides from 1 to 5.
Mark whether the pair preserves facts, events and roles, negation, modality,
time, place, quantity, references, logical relations, and all propositions.
Also mark whether the merged clauses are naturally related and whether either
side contains a fragment, run-on, comma splice, topic splice, or truncation.

One review passes only when every rating is at least 4, every preservation
field and the natural-merge field are true, and every issue field is false.
The final item again requires both reviewers to pass.

## Freeze rule

Reviewer files are accepted only if they match the immutable packet hashes,
postdate packet creation, and identify two distinct people. Decisions are
recomputed from original reviewer files. Quality cannot be frozen after any
final detection directory exists.
