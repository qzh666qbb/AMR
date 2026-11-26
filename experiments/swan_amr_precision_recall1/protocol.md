# SWAN AMR-composition precision/recall decomposition

## Scope

`swan_amr_composition_decomposition1` showed that exact deterministic
composition lowers target-template S2Match even though both constituent AMRs
remain in the graph. This experiment decomposes S2Match F1 into precision and
recall to test whether the loss is primarily whole-candidate normalization.

No API, parser, generation, injection, detector rerun, or attack is permitted.
Only S2Match on frozen graphs and templates is new.

## Frozen cohort

- Reuse all 108 accepted constituent targets and graph identities from
  `swan_amr_composition_decomposition1`.
- Conditions: original constituent graph, deterministic two-AMR composition,
  and saved merged-text reparse.
- Target: the constituent's frozen chosen template.
- S2Match argument order is always `(condition_graph, target_template)`.
  Therefore precision is normalized by the condition graph and recall by the
  target template.

## Scoring

For every target and condition, collect five fresh
`(precision, recall, F1)` observations from the official string-based S2Match
entry point. Save every observation and use component-wise medians.

Budget: `108 targets * 3 conditions * 5 repeats = 1620` new S2Match
observations. S2Match internally reseeds; no score-directed retry is allowed.

## Primary tests

Average target medians within each of the 30 source documents.

1. Composition precision loss:
   `P(composition) - P(original)`.
2. Precision-specific dilution:
   `[P(composition)-P(original)] -
    [R(composition)-R(original)]`.

For each, report all document differences, median, negative/tied/positive
counts, and an exact one-sided sign test excluding ties. Confirm the mechanism
only when both comparisons have negative median and one-sided
`p <= 0.025` (Bonferroni correction for two primary tests).

Also report composition recall change and all reparse-versus-composition
precision/recall/F1 changes descriptively. No equivalence or noninferiority
claim is made for recall.

## Decision

- `precision_normalization_dilution_supported` if both primary tests pass.
- Otherwise `precision_recall_mechanism_inconclusive`.

## Evidence boundary

This establishes metric behavior on controlled composed graphs, not that the
AMR is semantically gold or that all sentence-boundary attacks work through
the same mechanism. Precision/recall are S2Match soft-alignment quantities,
not linguistic precision and recall. The source cohort remains low quality and
previously observed.

## Audit and recovery

The audit independently reconstructs all medians, F1 identities, document
aggregates, and sign tests from saved vectors. Recovery must preserve stable
hashes with network, parser loading, and S2Match disabled.
