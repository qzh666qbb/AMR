# SWAN natural narrative mixed-window preflight

## Scope

This is a new held-out C4 scan that adds deterministic anti-list and
anti-repetition criteria learned from the failure classes in
`swan_natural_mixed_windows1`. It searches for natural, contiguous,
normal-length prose with a high-density subset of 7--10-word candidate slots.

It does not run watermark injection, detection, attacks, TPR, FPR, or ASR.

## Corpus split

- C4 validation rows 4300 through 54300 inclusive.
- Increasing row and window order.
- Select the first five eligible documents, or stop at the fixed range end.
- Track exact normalized text and URL identities from row zero.
- At most three journaled acquisition attempts before manifest freeze.

No quality review, AMR, S2Match, or detector output enters source selection.

## Base window

The frozen NLTK tokenizer creates a sequence of sentences while preserving the
source newline/paragraph identity of each sentence. A window must have:

- exactly 12 consecutive source sentences;
- 100--220 total whitespace words;
- 5--35 words per sentence;
- at least 8 sentences of 7--10 words;
- terminal punctuation on every sentence;
- no Markdown/list-marker prefix;
- no exact duplicate after NFKC, case, whitespace, and straight/curly apostrophe
  normalization.

The full 12 sentences remain the future detector denominator. Only 7--10-word
sentences are candidate injection slots.

## Frozen narrative filters

To exclude headline indexes, rating tables, lyrics, and templated lists:

- the window spans at most eight nonempty source lines;
- at least three source lines contribute two or more window sentences;
- at least ten sentences have a spaCy verbal/auxiliary dependency root;
- at least eight distinct normalized two-token sentence prefixes occur;
- no normalized three-token prefix occurs more than twice;
- no sentence pair has content-token Jaccard similarity above 0.65;
- at least four of eleven adjacent sentence pairs share a non-stopword content
  lemma.

These thresholds are fixed before scanning rows 4300 onward. A document
contributes only its earliest eligible window.

## Quality and graph gates

If fewer than five windows are found, stop before API or AMR use. Otherwise:

- one connectivity probe and one blinded style/coherence review per window;
- API cap 6, temperature zero, no retries;
- quality requires deterministic window pass, all style dimensions at least
  4/5, and no severe problem.

Only quality-passing windows enter AMR parsing, and only their candidate short
slots are parsed. A document graph-passes when:

- all candidate slots are parsed;
- at least seven and at least 75% of candidate slots are scale-compatible;
- median transformed AMR size is 8--16 triples.

A slot is scale-compatible with 6--20 transformed triples and at least ten
bank100 templates meeting count upper bound `U >= 0.75`. No S2Match
optimization runs.

At least 3/5 joint quality-and-graph passes are required before a separate
partial-coverage injection protocol may be written.

## Evidence boundary

Passing this preflight would establish only natural-window availability and AMR
count feasibility. Long sentences remain unwatermarked and in the complete
12-sentence denominator. Injection acceptance, detection, attacks, TPR, FPR,
and ASR remain unmeasured.

## Audit and recovery

The offline audit reconstructs selected line/sentence mappings, narrative
features, quality labels, and parser-derived graph fields from saved artifacts.
It does not re-download rejected C4 rows.

Recovery preserves stable hashes while network access, spaCy loading, AMR
parser loading, and S2Match are disabled.
