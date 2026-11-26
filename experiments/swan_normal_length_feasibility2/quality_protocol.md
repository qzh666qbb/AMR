# Blinded Quality Protocol

Two independent human reviewers score every prose-structure-passing
source/document pair. Reviewers must not discuss labels before both files are
frozen.

Each reviewer assigns 1--5 scores for `coherence`, `naturalness`,
`readability`, and `context_compatibility`. The reviewer also marks the frozen
binary issue fields: truncation, repetition, topic splice, obvious factual
conflict, role conflict, negation/modality/time/place/quantity conflict,
unclear reference, and AMR-placeholder leak.

An item passes one reviewer only when every rating is at least 4 and no issue
is marked. The final quality pass is the intersection of the two reviewers.
`external_facts_not_verifiable` is recorded for audit but is not itself a
failure.

Packets are randomized independently and expose no allocation ID, generation
trace, AMR, S2Match score, acceptance/fallback state, or detector information.
The model executing this workflow cannot supply either review.
