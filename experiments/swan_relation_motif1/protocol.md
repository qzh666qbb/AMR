# SWAN relation-anchored motif preflight

Status: preregistered after graph-structure inspection and before computing
any new matcher score on positive development, human test, positive holdout,
or external attack records.

## Question

Can direct, relation-anchored matching localize a known SWAN template inside a
larger normalized AMR without using whole-graph S2Match alignment?

This is a defense feasibility preflight on previously observed synthetic
positives. It is not a blind detector estimate.

## Structural basis

The ordered 50-template bank contains 3--9 concept nodes and 2--8 semantic
relations per template. After the bundled AMR parser normalizes inverse
relations, all 50 relation graphs are weakly connected: 49 have tree topology
and template 35 is unicyclic. No template has a directed cycle. These facts
were inspected without computing a new score on positive records.

The matcher therefore enumerates every undirected spanning tree of each
template relation graph. There is one tree for 49 templates and three trees
for template 35.

## Frozen graph representation

- Parse saved normalized AMRs with the bundled `amr_py3.AMR` parser only.
  Do not import or call S2Match scoring, mapping, vectors, or hill climbing.
- Strip parser whitespace from concepts and attribute values.
- Use semantic relation labels and their parser-normalized direction exactly.
- Treat template concept `X` as a wildcard. All other template concepts must
  exactly equal the candidate concept. Candidate `X` has no special behavior.
- Match attributes by exact role and value, excluding the synthetic `TOP`
  attribute.
- Candidate nodes must be mapped injectively.
- Candidate relations, attributes, and nodes outside the mapped local
  structure are ignored and never enter a precision denominator.

For each template spanning tree, enumerate every candidate node compatible
with the template root. Recursively process the rooted tree. A tree edge is
either matched to an exact candidate relation with compatible endpoint type,
or its entire child branch is omitted. Retain global injectivity while
combining branches. Score every resulting root-connected mapping against all
relations in the original template, including the non-tree edge of template
35.

## Frozen motif units and features

Each template has three kinds of units:

1. `relation`: one directed, role-labeled semantic relation with typed
   endpoints;
2. `attribute`: one exact non-`TOP` role/value pair attached to a typed node;
3. `wedge`: an unordered pair of distinct semantic relations incident on the
   same typed center, retaining each arm's direction, role, and neighbor type.

A unit is matched only when one enumerated injective node mapping realizes all
of it. This prevents unrelated edges elsewhere in a candidate graph from
forming a template wedge.

The frozen candidate features are:

1. `relation_coverage`: matched relation units divided by template relation
   units;
2. `motif_coverage`: matched relation, attribute, and wedge units divided by
   all such template units;
3. `idf_motif_coverage`: the same motif-unit coverage with calibration-derived
   inverse-document-frequency weights.

For every distinct template unit signature, use the 250 human calibration
documents to count documents containing at least one compatible local
occurrence in any sentence graph. Freeze

`idf(u) = 1 + log((250 + 1) / (df(u) + 1))`

before scoring positive development. Duplicate units in one template retain
separate denominator weight.

For each template and feature, select the maximum score across all enumerated
mappings. Break mapping ties by more matched semantic relations, more matched
total motif units, more mapped nodes, and then the lexicographic template-node
to candidate-node mapping. Rank the 50 templates within each graph by feature
score, the same three evidence tie breakers, and bank index.

## Stage 1: candidate localization

Initial source access is restricted to:

- 250 `human_calibration` documents, used for IDF only;
- 15 `positive_development` documents in `original`, deterministic
  `composition`, and merged-text `reparse` representations.

Do not inventory or score `human_test`, `positive_holdout`, or external attack
records in this stage.

Candidate recall@5 counts each accepted known target separately and asks
whether its bank index is among the top five templates for the graph that
contains it. There are 56 accepted targets in each development
representation.

Select one feature lexicographically by:

1. maximum `min(original recall@5, reparse recall@5)`;
2. maximum reparse recall@5;
3. maximum original recall@5;
4. maximum composition recall@5;
5. fixed preference `idf_motif_coverage`, `motif_coverage`,
   `relation_coverage`.

Proceed only if the selected feature localizes at least 42/56 original targets
and 34/56 reparse targets. Composition is a diagnostic. If either gate fails,
write a stop decision and do not access any held-out or attack endpoint.

## Stage 2: document development

If Stage 1 passes, use only the selected candidate feature. For each document
and bank template, take the maximum graph score. Estimate the template-specific
smoothed empirical upper-tail probability from human calibration:

`p_t(x) = min(1, (1 + count(calibration score >= x)) / 250)`.

Calibration documents use leave-one-out counts with the same denominator 250.
For `top_k` in `{1, 2, 4}`, sum the largest `top_k` values of `-log(p_t)`.
Set each threshold to the third-largest calibration statistic and detect only
when the statistic is strictly greater, allowing at most 2/250 calibration
positives.

Select `top_k` by maximum minimum original/reparse detections, then reparse,
original, composition, fewer calibration false positives, and smaller
`top_k`. Proceed only with at least 8/15 original and 8/15 reparse
development detections. Otherwise stop without held-out or attack access.

## Locked evaluation

Only after both development gates pass, freeze the selected feature,
`top_k`, threshold, and inventories for the still-unread evaluation sources.
Then evaluate:

- human test false positives: at most 5/250;
- positive holdout original detections: at least 12/15;
- positive holdout merged-reparse detections: at least 12/15;
- quality-valid external attacks detected under sentence segmentation: at
  least 18/24.

Positive composition and clause-segmented attacks are diagnostics. Also report
recovery among the 23 quality-valid attacks that historically evaded the
sentence-level SWAN detector.

## Integrity and interpretation

- Freeze an initial manifest before motif extraction, IDF before positive
  scoring, and a locked rule before evaluation-source inventory or scoring.
- Use saved AMRs only: zero API, neural-parser, generation, injection, attack,
  and S2Match calls.
- Save per-document checkpoints, an independent reconstruction audit, and a
  no-S2Match recovery verification.
- Candidate gates assess localization on reused synthetic positives. Passing
  only supports a larger fresh-corpus study; failing identifies this frozen
  matcher family as insufficient.
