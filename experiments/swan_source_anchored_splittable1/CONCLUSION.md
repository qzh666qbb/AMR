# Source-Anchored Splittable Pilot Conclusion

Date: 2026-09-21

## Outcome

The pilot stopped at the first exhausted generation slot, as preregistered.
It did not qualify for auxiliary review, C0 detection, or C2/R4 detection.

- source: `datasets-server/realnewslike/train:1650004`
- source words/anchors: 208 / 10
- paid calls: 31 (one model probe and 30 generation attempts)
- actual peak-price accounting: USD 0.0081063
- uncertain or invalid calls: 0
- accepted slots: 0/21
- fallback slots: 0
- parser/S2Match calls: 0
- standard C2 constructed: no
- Bank50 detection: not run

## Failure Audit

All 30 provider responses completed normally with model identity
`deepseek-flash`. Every candidate passed the complete-clause and minimum
two-anchor-content-lemma checks. Eight candidates also passed the frozen
5--12-word limit. Those eight would otherwise have passed every surface check.

All 30 candidates failed the implementation's
`capitalized_clause` check because `FrozenSyntax` defines
`capitalization_valid_mid_sentence` as a first token tagged `PROPN` (or the
token `I`). Natural sentences beginning with a determiner, such as
`The summit ...`, therefore failed even though the written protocol required
only a complete declarative sentence and did not require a proper-name first
token.

This is an implementation-contract mismatch, not evidence that
source-anchored target-47 injection is infeasible. Because the executable code
and its hash were frozen in the manifest before outputs were observed, the
saved candidates are not rescored under a corrected gate and the source is
not reused.

## Claim Boundary

This pilot supports only the following conclusions:

1. Source allocation and history exclusion completed successfully.
2. The paid execution respected its call, cost, identity, and zero-fallback
   controls.
3. The pilot is terminally invalid for its intended injection and boundary
   hypothesis because an unintended surface gate prevented S2Match scoring.

It does not establish a source-anchored positive baseline, quality pass,
standard C2 result, watermark removal result, human-quality result, or
empirical FPR result. Under the existing Branch C stop rule, no corrected paid
follow-up is started.

## Frozen Hashes

- manifest:
  `b9895b1a2afd41248cd2d850929c14d8c9ba00ec7229631f39fa8d6993cfb506`
- source manifest:
  `939c5ea1490be237cb11db505ab2323a84b4d656df86738eccf073db70fc1aab`
- source:
  `eadab4bee80d29cc4b14f13ae74d87e828327050b03900cf5359be8433aa91e6`
- result:
  `946d3e5b75e1de2fe37f680a61ab0216890218f174e80269ec710d1a5f02fa97`
- audit:
  `8824997f281690308036f5f85cf7536a2c09a1d6884391b45b417c16f0c12535`
