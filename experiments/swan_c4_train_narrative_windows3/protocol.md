# SWAN C4-train narrative-window preflight

## Scope

This experiment tests whether the narrative-window rule frozen in
`swan_natural_narrative_windows2` can find usable passages in a larger,
independent split of the same C4 RealNews domain. No narrative threshold is
changed after the validation-split result.

This is a corpus, quality, and AMR graph-scale preflight. It does not run
watermark injection, detection, attacks, TPR, FPR, or ASR.

## Frozen corpus search

- Dataset: `allenai/c4`, configuration `realnewslike`.
- Revision: `1588ec454efa1a09f29cd18ddd04fe05fc8653a2`.
- Shards: train shards `00000` through `00003`, in increasing order.
- Rows 0--5249 of shard `00000` are ineligible because the upstream SWAN
  loader reserves the first 250 train rows before taking 5,000 human-reference
  rows. These rows still seed duplicate detection.
- Scan at most 100,000 eligible rows.
- Within each shard, scan in increasing row order.
- Select the first five eligible documents, or stop at the row/shard limit.
- Reject duplicate normalized text or URL identities encountered earlier in
  the scan. Also reject exact identities of the five selected validation
  documents from `swan_natural_mixed_windows1`.
- At most three identical full acquisition attempts are permitted before
  manifest freeze. Failed attempts are journaled and partial selections are
  discarded.

No quality review, AMR, S2Match, detector output, or language-model generation
enters source selection.

## Frozen window rule

The complete base and narrative rules are reused unchanged from
`swan_natural_narrative_windows2`:

- exactly 12 consecutive source sentences;
- 100--220 total whitespace words;
- 5--35 words per sentence;
- at least 8 sentences of 7--10 words;
- terminal punctuation, no list prefix, and no normalized duplicate sentence;
- at most 8 nonempty source lines;
- at least 3 source lines contributing at least 2 sentences;
- at least 10 verbal or auxiliary dependency roots;
- at least 8 distinct normalized two-token sentence prefixes;
- maximum three-token prefix frequency of 2;
- maximum pairwise content-token Jaccard similarity of 0.65;
- at least 4 adjacent pairs sharing a non-stopword content lemma.

The full 12 sentences remain the future detector denominator. Only the
7--10-word sentences are candidate injection slots.

## Quality and graph gates

If fewer than five windows are found, stop before API or AMR use. Otherwise:

- issue one connectivity probe and one blinded style/coherence review per
  window;
- cap API attempts at 6, use temperature zero, and do not retry;
- require fluency, coherence, and nonredundancy of at least 4/5 with no severe
  style problem.

Only quality-passing windows enter local AMR parsing, and only their frozen
candidate slots are parsed. A document graph-passes when all slots are parsed,
at least seven and at least 75% are scale-compatible, and median transformed
AMR size is 8--16 triples. A slot is compatible when it has 6--20 transformed
triples and at least ten bank100 templates satisfy the count upper bound at
`U >= 0.75`. No S2Match optimization runs.

At least 3/5 joint quality-and-graph passes are required before a separately
preregistered partial-coverage injection experiment may be written.

## Evidence boundary

Passing would establish only source availability and graph-count feasibility
in this C4 train slice. It would not establish injection acceptance or
detection. A corpus-gate failure is not a quality failure. Results do not
generalize to all C4 shards or other natural-text domains.

## Audit and recovery

The offline audit reconstructs every selected window and downstream label from
saved artifacts. It checks the acquisition journal but does not re-download
rejected rows. Recovery must preserve stable hashes while network access,
spaCy loading, AMR parser loading, and graph utility loading are disabled.
