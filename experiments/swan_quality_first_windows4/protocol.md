# SWAN quality-first natural-window preflight

## Scope

Previous C4 experiments selected passages for high 7--10-word sentence density
before quality review. The selected passages repeatedly favored lists, market
tickers, and live-update fragments. This experiment reverses that ordering:
freeze a quality-shaped natural-passage cohort without computing or storing
short-slot membership, review prose quality, and only then reveal 7--10-word
coverage.

This is a corpus, quality, coverage, and AMR graph-scale preflight. It does not
run watermark injection, detection, attacks, TPR, FPR, or ASR.

## Independent corpus range

- Dataset: `allenai/c4`, configuration `realnewslike`.
- Revision: `1588ec454efa1a09f29cd18ddd04fe05fc8653a2`.
- Scan train shards `00002` through `00005` in increasing shard and row order.
- Scan at most 100,000 rows and select the first 30 eligible documents.
- Reject duplicate normalized text or URL identities and exact identities of
  sources selected in the previous C4 validation/train window experiments.
- At most three identical acquisition attempts are allowed. Failed attempts
  discard partial selections and remain in the acquisition journal.

## Quality-first selection rule

For each document, enumerate contiguous 12-sentence windows in increasing
order. Selection may use only:

- exactly 12 sentences;
- 100--220 total whitespace words;
- 5--35 words per sentence;
- terminal punctuation on every sentence;
- no list-marker prefix;
- no normalized duplicate sentence;
- at most 8 nonempty source lines;
- at least 3 source lines contributing at least 2 sentences;
- at least 10 verbal or auxiliary dependency roots;
- at least 8 distinct normalized two-token sentence prefixes;
- maximum three-token prefix frequency of 2;
- maximum pairwise content-token Jaccard similarity of 0.65;
- at least 4 adjacent sentence pairs sharing a non-stopword content lemma.

The source-selection implementation must not read the 7--10-word predicate,
count short slots, rank by slot count, or write slot membership into the frozen
source manifest. The complete 12-sentence passage is the selection unit.

## Quality review and coverage reveal

If fewer than 30 windows are found, stop before API or AMR use. Otherwise:

- issue one connectivity probe and one blinded review for each frozen passage;
- cap API attempts at 31, use temperature zero, and do not retry;
- quality requires fluency, coherence, and nonredundancy of at least 4/5 with
  no severe style problem;
- review requests contain only the full passage, not word-count or short-slot
  metadata.

After the source manifest is frozen, deterministically reveal sentences with
7--10 whitespace words. A document coverage-passes at 8 or more slots. Report
the full quality-conditioned slot-count distribution. If fewer than three
documents pass both quality and coverage, stop before AMR parsing.

## AMR graph-scale gate

Only joint quality-and-coverage documents enter the local AMR parser, and only
their revealed 7--10-word slots are parsed. A document graph-passes when:

- every revealed slot is parsed;
- at least seven and at least 75% of slots are scale-compatible;
- median transformed AMR size is 8--16 triples.

A slot is scale-compatible when its transformed graph has 6--20 triples and at
least ten bank100 templates satisfy the count upper bound at `U >= 0.75`. No
S2Match optimization runs.

At least three graph-passing documents are required before a separately
preregistered partial-coverage injection experiment may be written.

## Evidence boundary

This experiment estimates whether quality-first natural prose retains enough
short slots under the fixed representation constraint. A failure does not
prove that all natural or generated corpora lack usable passages. A pass would
not establish injection acceptance or detection. Long sentences remain in the
complete future detector denominator.

## Audit and recovery

The offline audit verifies that source selection was slot-blind, reconstructs
all frozen windows, replays quality calls, independently reveals slot
membership, and reconstructs any parser-derived graph fields. It does not
re-download rejected rows. Recovery must preserve stable hashes while network,
spaCy loading, AMR parser loading, and graph utility loading are disabled.
