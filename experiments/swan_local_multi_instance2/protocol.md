# SWAN local multi-instance evidence preflight

Status: preregistered before new alignment extraction.

## Question

Can a detector count multiple template-like AMR subgraphs without using the
whole candidate graph as the precision denominator, while keeping a low
document-level false-positive rate?

This is a defense feasibility preflight. It is not a new attack result, and it
cannot establish a production detector TPR because the positive assets are
previously observed, low-quality SWAN outputs.

## Frozen data

- Bank: the official ordered 50-template AMR bank.
- Human calibration: the 250 `human_calibration` records already parsed under
  sentence segmentation in `experiments/segmentation_intervention`.
- Human test: the separate 250 `human_test` records from the same frozen
  source construction.
- Positive development: documents `c4-validation-250` through
  `c4-validation-264`.
- Positive holdout: documents `c4-validation-265` through
  `c4-validation-279`.
- Each positive document is evaluated in three graph representations:
  four original constituent AMRs, two deterministic composition AMRs, and two
  saved merged-text reparse AMRs.

The positive split is fixed by document ID, never by detector outcome. It
prevents tuning on the reported holdout but does not make old, inspected
assets fully blind.

## Alignment evidence

For each candidate graph and bank template:

1. Recover the saved first-observation whole-graph F1 and convert it to the
   implied template recall using the candidate and template triple counts.
2. Skip alignment extraction when that recall is below 0.50. This frozen
   computational screen is below every candidate coverage threshold.
3. Otherwise run S2Match hill-climbing with SHA256-derived random seeds and
   retain its candidate-node to template-node mapping. After each mapping,
   remove its active candidate nodes from both the candidate pool and weight
   graph, then repeat up to four disjoint occurrences. Masking both structures
   prevents the upstream unrestricted swap operation from reintroducing a
   blocked node.
4. Define the active node set as mapped candidate nodes that contribute a
   positive singleton or matched-relation weight.
5. Define the local candidate denominator as candidate instance and attribute
   triples on active nodes plus candidate relation triples whose two endpoints
   are active.
6. Record template coverage as `soft_match / template_triples`, local
   precision as `soft_match / local_candidate_triples`, and their harmonic
   mean.

The saved-score screen is part of this preflight implementation. A later
standalone detector must compute and return score plus mapping in one pass.

## Candidate grid and de-duplication

The frozen grid is:

- template coverage: `{0.70, 0.80, 0.90}`;
- local precision: `{0.70, 0.80, 0.90}`;
- minimum active nodes: `{2, 3}`;
- maximum overlap coefficient: `{0.00, 0.50}`.

Candidates passing one grid rule are sorted by local F1, template coverage,
local precision, active-node count, then bank index. Greedy selection rejects
a candidate when its active-node overlap coefficient with an already selected
candidate is greater than the rule maximum. Thus duplicate bank templates
cannot multiply-count substantially overlapping local evidence, while
disjoint occurrences of the same template may both count.

The document statistic is the sum of selected local evidence instances over
all graphs in that representation.

## Development and lock

For every grid rule, calibration chooses the smallest positive integer
document threshold with at most 2/250 empirical human calibration positives
(`<=1%`).

Among these calibrated rules, positive development selects one using this
fixed ordering:

1. maximize the smaller of original and merged-reparse document recovery;
2. maximize merged-reparse recovery;
3. maximize original recovery;
4. maximize deterministic-composition recovery;
5. minimize calibration false positives;
6. prefer higher coverage, higher local precision, three active nodes, and
   lower allowed overlap, in that order.

The selected rule and document threshold are written and hashed before human
test or positive holdout scoring.

## Locked evaluation and decision

Primary locked endpoints:

- human-test FPR under sentence segmentation;
- positive-holdout document recovery for original constituent graphs;
- positive-holdout document recovery for merged-text reparse graphs.

The preflight passes only if:

- human-test positives are at most 5/250 (`<=2%`);
- original positive recovery is at least 12/15 (`>=80%`);
- merged-reparse positive recovery is at least 12/15 (`>=80%`).

Deterministic-composition recovery, evidence counts, target-template
localization, calibration results, and development results are secondary
diagnostics. Failure stops this local multi-instance rule; it does not prove
that segmentation-invariant AMR detection is impossible.

## Compute and integrity

- No generation API, neural parser, injection, or attack calls.
- Existing AMRs and first-observation bank scores are immutable inputs.
- New work consists only of local S2Match alignment extraction.
- Per-document checkpoints, a frozen manifest, a separately frozen locked
  rule, an independent audit, and a no-S2Match recovery verification are
  required.
