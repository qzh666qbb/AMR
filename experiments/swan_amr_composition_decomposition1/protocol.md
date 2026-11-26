# SWAN deterministic-AMR composition decomposition

## Scope

This experiment separates two mechanisms that are conflated when two
watermarked sentences are joined and reparsed:

1. matcher dilution caused by placing the two original AMRs inside one larger
   graph; and
2. additional representation change introduced by parsing the merged text.

It reuses the 60 pair units from `swan_oracle_composition1`. No text
generation, API request, neural parsing, watermark injection, detector rerun,
or attack is permitted. New computation is limited to S2Match.

## Frozen cohort

- Documents: `c4-validation-250` through `c4-validation-279`.
- Pair units: source slots `0+1` and `2+3` within every document.
- Constituent graphs: saved raw and transformed AMRs from
  `confirmation_three_arm30/baselines`.
- Reparsed graphs: saved pair-parser AMRs from
  `swan_oracle_composition1`.
- Target templates: each constituent slot's frozen `chosen_template`.
- All 120 targets are retained. The primary target-retention analysis uses the
  108 slots whose original injection acceptance flag is true; the 12 fallback
  targets remain in descriptive totals.

## Deterministic composition

For each pair, decode both saved raw constituent AMRs, rename all variables
with disjoint `a` and `b` prefixes, and attach their roots under:

`(m / multi-sentence :snt1 <first-root> :snt2 <second-root>)`

Pass this graph once through the same
`normalize_amr_variables -> generate_template_amr ->
normalize_amr_variables` transformation used by the detector. No semantic
edge is added between the two constituents, no node is merged, and no parser
is called.

## Frozen scoring

- Bank: official bank50 in file order.
- Green threshold: `S2Match >= 0.65`.
- For each deterministic composition, save the first complete 50-template
  score vector. Existing constituent and reparsed bank vectors are reused.
- For each constituent target template, collect five fresh S2Match scores for
  each graph condition: original constituent, deterministic composition, and
  merged-text reparse. Use the median of the five observations.
- For each pair, collect five fresh S2Match scores between the deterministic
  composition and merged-text reparse and report their median.
- S2Match internally reseeds. Every observation is retained; no score-directed
  retry is allowed.

Total new S2Match observations are fixed at:

- `60 * 50 = 3000` composition-bank scores;
- `60 * 2 * 3 * 5 = 1800` target-template scores;
- `60 * 5 = 300` composition-to-reparse scores;
- total `5100`.

## Primary decomposition

For every document, average the median target-template scores of its accepted
slots among source slots 0--3. This yields 30 paired document observations.

- Composition-induced matcher dilution compares deterministic composition
  minus original constituent.
- Additional reparse loss compares merged-text reparse minus deterministic
  composition.

For each comparison, report all 30 differences, median difference, counts
below/equal/above zero, and an exact one-sided sign-test probability under
`p=0.5`, excluding ties.

Evidence for a loss requires both:

- negative median difference; and
- one-sided sign-test `p <= 0.025` (Bonferroni correction for two primary
  comparisons).

The four possible decisions are `no_confirmed_loss`,
`composition_dilution_only`, `reparse_loss_only`, and
`composition_dilution_plus_reparse_loss`.

## Descriptive outputs

Report original constituent green counts, deterministic-composition green
counts, saved reparse green counts, graph triple counts, target-score
retention, and composition-to-reparse S2Match. These do not replace the
document-level primary comparisons.

## Evidence boundary

Deterministic composition is a controlled graph construction, not a gold AMR
annotation. A composition loss shows that exact constituent subgraphs are not
enough to preserve the current whole-graph matcher score. Additional reparse
loss is evidence consistent with parser-induced representation drift, but it
still includes how S2Match responds to the reparsed graph. Neither result is a
natural-text ASR, TPR, or FPR estimate.

## Audit and recovery

The audit independently rebuilds all 60 composed graphs, validates graph
identity and every saved score, and reconstructs all summaries. Recovery must
complete with network, parser loading, and S2Match disabled while preserving
all stable hashes.
