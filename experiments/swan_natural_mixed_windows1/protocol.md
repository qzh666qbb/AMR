# SWAN natural mixed-window feasibility preflight

## Scope

This preflight searches a previously unused C4 validation range for naturally
occurring, contiguous normal-length passages that contain a high-density subset
of short sentences suitable for SWAN injection.

It is a representation and data-availability preflight only. It does not run
watermark injection, detection, attacks, TPR, FPR, or ASR.

## Frozen corpus search

- Dataset: `allenai/c4`, validation shard
  `realnewslike/c4-validation.00000-of-00001.json.gz`.
- Revision and shard URL are inherited from the frozen project loader.
- First eligible row: 1652.
- Maximum scanned row: 51651 inclusive.
- Scan order: increasing shard row.
- Stop after selecting the first five eligible documents or exhausting the
  fixed range.
- Track normalized text and URL identities from row zero through the stopping
  row; reject duplicates.
- At most three identical acquisition attempts are permitted before manifest
  freeze. Every attempt is journaled. No API, parser, S2Match, or detector call
  occurs during acquisition.

## Natural window rule

Sentence boundaries are produced by the frozen local NLTK tokenizer. For each
document, enumerate 12-sentence contiguous windows by increasing start index
and select the first window satisfying all rules:

- exactly 12 consecutive source sentences;
- total whitespace word count from 100 to 220;
- every sentence contains 5 to 35 words;
- at least 8 sentences contain 7 to 10 words;
- all normalized sentences are unique;
- no sentence starts with a Markdown/list marker;
- every sentence has terminal `.`, `?`, or `!`.

The complete 12-sentence window is the natural baseline. Only its 7--10-word
sentences are candidate injection slots. Long sentences are retained in the
future detection denominator and must never be silently deleted.

Selection uses no AMR, S2Match, watermark detector, language-model review, or
generation result.

## Quality gate

If fewer than five windows are found, stop before API or parser use.

Otherwise, freeze all five windows and issue:

- one connectivity probe;
- one blinded style/coherence review per window;
- total API cap: 6;
- temperature zero, no retries.

A window passes quality when:

- all deterministic window checks pass;
- fluency, coherence, and nonredundancy are each at least 4/5;
- no severe style problem is reported.

The review does not judge source faithfulness because every window is copied
from one contiguous source document.

## AMR graph-scale gate

Only quality-passing windows enter the local AMR parser, and only their frozen
7--10-word candidate slots are parsed.

- Bank: official bank100.
- A short slot is scale-compatible when its transformed AMR has 6--20 triples
  and at least ten bank templates satisfy the count upper bound at `U >= 0.75`.
- A document passes when all candidate slots are parsed, at least seven slots
  are scale-compatible, at least 75% of candidate slots are scale-compatible,
  and median transformed graph size is 8--16 triples.
- No S2Match optimization is run.

At least 3/5 documents must pass both quality and graph-scale gates to justify a
separately preregistered partial-coverage injection experiment. Otherwise the
natural mixed-window route stops.

## Evidence boundary

Even if the continuation gate passes:

- this does not prove watermark injection acceptance;
- noncandidate long sentences remain unwatermarked;
- watermark coverage, accepted-slot count, and full 12-sentence detector
  denominator must be reported separately;
- no result may be called a full-document watermark, attack success, TPR, FPR,
  or ASR.

## Audit and recovery

The offline audit reconstructs all selected window boundaries, word counts,
candidate-slot identities, quality labels, and parser-derived graph fields from
saved artifacts. It aggregates the acquisition journal but does not re-download
nonselected C4 rows.

Recovery must preserve stable artifact hashes while network access, quality API,
AMR parser loading, and S2Match execution are disabled.
