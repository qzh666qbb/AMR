# Source-Anchored Splittable SWAN Pilot

Date: 2026-09-21

## Purpose

Test whether a normal-length, source-grounded, strictly SWAN-positive baseline
can support the preregistered count-neutral boundary intervention. This is one
development pilot. It is not a population estimate and cannot replace
independent human review or empirical false-positive calibration.

## Frozen Source

Scan C4 `realnewslike` revision
`1588ec454efa1a09f29cd18ddd04fe05fc8653a2`, split `train`, ordered rows
`[1650000, 1651000)`. This range is below the server-reported 1,809,584-row
upper bound and disjoint from the earlier frozen human-control range beginning
at row 1,700,000. Select the first row whose first qualifying contiguous
ten-sentence window has 8--35 words per sentence and 100--220 words total.

Before downloading, freeze a current historical identity snapshot. Exclude an
article, window, anchor, or URL already present in the readable project
history. Do not read credential paths, this experiment's output directory, or
`experiments/swan_count_neutral_final1/sealed`.

The fixed dataset range is exhausted without replacement. Source selection
uses no generation, parser, S2Match, Bank50 detection, or attack score.

## Frozen Generation

Generate exactly 21 ordered simple sentences. Every slot uses Bank50 target
index 47, at most 30 attempts, `deepseek-flash`, temperature 0.7, top-p 0.9,
and 50 output tokens. The official SWAN prompt builder, first three frozen
examples, local AMR parser, normalize-template-normalize pipeline, and
official S2Match decision are unchanged.

Each of the ten source anchors receives two adjacent slots. The longest source
anchor receives one additional adjacent slot, with the first anchor winning a
word-count tie. Every later variant must express a distinct fact or detail
explicitly stated in the same anchor.

A selected slot must satisfy all gates:

- complete provider response;
- exactly one Punkt sentence ending in one period;
- 5--12 case-sensitive word tokens;
- one complete declarative root clause;
- no comma, colon, semicolon, question mark, exclamation mark, AMR leakage,
  placeholder leakage, command, or second-person language;
- at least two frozen content lemmas shared with its assigned source anchor;
- token Jaccard at most 0.8 against every earlier selected sentence;
- no exact collision with frozen historical strict acceptances;
- warning-free official parsing and scoring;
- S2Match F1 at least 0.75 against target 47.

There is no fallback. Exhausting any slot terminates the pilot negatively.

## Frozen Baseline Construction

Before any Bank50 detection, replace only the terminal period of slot 0 with a
semicolon and concatenate slot 1 after it. Keep slots 2--20 unchanged. The
resulting C0 must have 20 Punkt units, 100--220 words, exactly one recognized
internal split, unchanged words, and an evidence map from every generated
sentence to its source anchor.

The standard C2 transformation replaces that fixed semicolon with a period
and replaces one eligible nonadjacent sentence-final period with a semicolon.
Eligible merge candidates are selected once by SHA-256 over the frozen
namespace and C0 text hash. No alternative boundary may be tried after any
detection score is observed. C2 must preserve case-sensitive word sequence,
character length, punctuation multiset, and `N=20`. R4 is the exact reversal
of those two substitutions and must equal C0 byte for byte.

## Auxiliary Quality Gate

After all 21 strict acceptances and successful C2 construction, run two
independent model review passes. Each sees only the frozen source window and
C0 passage, not templates, S2Match scores, detection scores, or condition
names. Each must report:

- coherence at least 4/5;
- naturalness at least 3/5;
- nonredundancy at least 3/5;
- task consistency at least 4/5;
- source consistency at least 5/5;
- no severe problem.

These reviews are auxiliary screening only. Formal quality and factual claims
remain pending two independent human blind reviewers, with a third reviewer
for disagreements.

## Detection Order

Only an auxiliary-quality pass permits C0 detection. Freeze C0 Bank50
detection first. Only if all 20 C0 units are green at the frozen 0.65 unit
threshold may C2 and R4 be detected. A failed baseline is a terminal negative
result; do not generate another source or change the fixed compound boundary.

Detection is local and makes no provider calls. The theoretical document
statistic uses null rate 0.25 and is not an empirical FPR claim.

## Budget And Stop Rules

The hard paid-call cap is:

`1 model probe + 21 * 30 generation attempts + 2 reviews = 633 calls`.

At the frozen peak reserve of USD 0.0028248 per call, maximum authorized
exposure is USD 1.7880984. There are no transport retries. Every request is
reserved in the append-only hash-chained journal before transport. Uncertain
requests retain their full reserve and permanently halt execution.

The credential must come only from `DEEPSEEK_API_KEY`. No credential file may
be read.

## Claim Boundary

A successful pilot establishes only one source-anchored development example
with strict per-slot injection, auxiliary model quality screening, and a
constructible count-neutral intervention. Independent human review and
empirical FPR calibration remain mandatory before a formal paper claim.
