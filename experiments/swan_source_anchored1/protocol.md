# Source-Anchored SWAN Confirmation Protocol

Date: 2026-09-19  
Experiment ID: `swan_source_anchored1`  
Status: preregistered before source allocation or model execution

## 1. Scope and independence

This experiment tests whether source-anchored generation can first produce a
normal-length, coherent SWAN-positive cohort and, only if it can, whether a
count-neutral sentence-boundary exchange lowers detection.

It is independent of the stopped `swan_count_neutral_final1` route:

- no final1 source, generated text, prompt decision, or candidate is reused;
- final1 `sealed/` is an unreadable path for the new history scanner;
- positive sources use the C4 validation split, disjoint from final1's train
  shards 13--16;
- source allocation, budget authorization, manifest, journal, and quality
  evidence are new;
- any API key previously exposed in conversation or logs must be rotated
  before an authorized request.

The method is a preregistered SWAN system variant, not an exact reproduction
of the paper's generation algorithm. The official prompt builder, Bank50,
AMR parser, candidate templating, S2Match implementation, and threshold are
retained. Source-anchor context, the surface gate, and deterministic fallback
selection are new and must be reported.

## 2. Allocation

Use `allenai/c4` RealNews-like revision
`1588ec454efa1a09f29cd18ddd04fe05fc8653a2`. Read rows through the Hugging
Face dataset-server endpoint and require its `x-revision` response header to
equal that commit on every page. Scan validation rows 0--13,862 for pilot and
main. Human controls are fixed as train row locators 1,700,000--1,707,999 but
their content is not retrieved until the positive main quality gate passes.
Allocate once:

| Cohort | Count |
|---|---:|
| pilot | 8 |
| main | 500 |
| human calibration | 4,000 |
| human test | 4,000 |

For each row choose the first contiguous ten-sentence window satisfying:

- each sentence has 8--35 words under the frozen tokenizer;
- the ten-sentence total has 100--220 words;
- at least 95% of alphabetic characters are ASCII;
- article, window, all anchors, and URL do not exactly collide with the
  readable historical identity snapshot or another allocation.

No replacement is allowed. The allocator may hash/write all new cohorts, but
main/calibration/test content cannot be loaded by later commands until the
evidence-derived pilot gate passes.

The 8,000 human locators are fixed before generation. On later materialization,
an exact historical identity collision, an incomplete source window, or any
other eligibility failure is recorded as attrition and is not replaced. This
keeps the allocation fixed while avoiding premature exposure of human-control
content.

Every request uses verified TLS, a fixed maximum page of 100 rows, explicit
dataset/config/split/range/revision parameters, and rejects truncated cells,
missing rows, changed row indexes, or a changed revision header. HTTP 429 may
retry the identical page at most eight times using `Retry-After` or bounded
exponential delay; no row, range, or selection decision changes.

## 3. Generation

The backend is `deepseek-flash`, currently resolving to
DeepSeek-V4.1-Flash. Use non-thinking mode, temperature 0.7, top-p 0.9, and
maximum output 50 tokens. The vendor does not provide an immutable model
revision, so identity drift or a changed returned model stops execution.

Each document has exactly ten slots. Slot `i` is bound to source anchor `i`.
Its context contains:

1. the unchanged ten-sentence source window;
2. the current source anchor;
3. at most the previous two selected generated sentences;
4. the frozen instruction to produce one factual declarative 10--22-word
   sentence with an explicit subject and finite predicate, no second-person
   or imperative wording, and no repetition.

For each slot, sample ten Bank50 templates with replacement from a seed
derived from experiment ID, allocation ID, and slot. Try each template
exactly three times in order, for at most 30 provider calls.

### 3.1 Surface gate

A candidate is surface-qualified only if all conditions hold:

- nonempty and exactly one frozen Punkt sentence;
- terminal punctuation and 10--22 words;
- frozen spaCy syntax evidence contains an explicit subject and finite root
  predicate;
- no second-person or command marker;
- no AMR syntax or `NE`/`N`/`X` placeholder leakage;
- at least one content lemma overlaps the current source anchor;
- token-set Jaccard similarity to every earlier selected sentence is at most
  0.8;
- provider termination is not `length`.

Surface-rejected candidates do not enter AMR parsing or S2Match. This prevents
the detector-side score from rescuing obviously unsuitable prose.

### 3.2 S2Match and fallback

For a surface-qualified candidate, compute `R(s)` and `T(R(s))` with the
frozen local parser and compare it to the current target Bank50 template.
The first candidate with `S2Match >= 0.75` is selected immediately.

If none reaches 0.75 after all 30 attempts, select the surface-qualified
candidate with highest S2Match; ties use earliest attempt. If no candidate is
surface-qualified, the document terminates as failed. There is no source
replacement, extra attempt, prompt repair, or detector-informed retry.

A structurally eligible document has ten selected slots, exactly ten Punkt
units, 100--220 words, no leakage or provider truncation, and an identity not
previously observed. Accepted/fallback counts are descriptive, not inclusion
criteria.

## 4. Quality and intervention order

After every pilot allocation is terminal:

1. export only structurally eligible source window/document pairs;
2. freeze two independent human baseline reviews;
3. derive C1--C4 with the unchanged detector-blind final1 transform;
4. freeze two independent human pair reviews;
5. recompute the pilot gate from original evidence.

Reviewers receive no template, parser, S2Match, green, z-score, detector,
condition identity, or candidate-rank information. The executing model cannot
be represented as either reviewer.

Pilot passes only if all 8 allocations are terminal, at least 6 are
structurally eligible, at least 6 pass both human baseline reviews, and at
least one C2 construction passes both pair reviews.

Main requires a new authorization and cannot inherit pilot consent. Main
gates remain: at least 320/500 baseline-quality documents, C2 construction
coverage at least 80%, C2 pair-quality pass at least 80%, and at least 200
common C0--C4 quality-qualified pairs.

## 5. Downstream endpoints

If the main gates pass, use the already frozen final1 intervention, quality,
matching, calibration, parser/S2Match, and statistical definitions:

- primary H1: C0 detection minus C1 detection;
- primary H2: C0 detection minus count-neutral C2 detection;
- primary H3: oracle-restored C4 detection minus C2 detection;
- condition-specific calibration and independent human test, each with at
  least 400 controls and one-sided 95% FPR upper bound at most 0.03;
- C0 TPR at least 0.80;
- common paired cohort at least 200;
- actual `R(s)` and `T(R(s))` vectors only for mechanism evidence.

No final detection may be produced before all required baseline, pair, and
human-control quality labels and matching lists are frozen.

## 6. Accounting and recovery

Request JSON is capped at 8,192 bytes. Every request reserves the UTF-8 body
byte count plus 1,024 input tokens and 50 output tokens at peak cache-miss
prices. The request reservation is fsynced before transport. There are no
transport retries; uncertain requests retain full reserve and terminate the
current document. An interrupted started slot is never retried.

Pilot ceiling: 2,401 calls and USD 6.7823448.  
Main ceiling: 150,000 calls and USD 423.72.

`prepare`, `check`, and `status` must run sequentially under the same
single-writer lock. Paid execution additionally requires a matching immutable
authorization record and official price evidence no older than 24 hours.
