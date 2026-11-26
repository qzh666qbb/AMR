# Normal-Length SWAN Feasibility Protocol

Date: 2026-09-20  
Experiment: `swan_normal_length_feasibility2`  
Design: fixed before source allocation and model execution

## Question

Estimate, without a favorable-result gate, whether official SWAN injection can
produce a normal-length cohort that is readable to humans and detectable by
the frozen baseline detector.

## Sources

Allocate 20 unseen sources from `allenai/c4`, config `realnewslike`, revision
`1588ec454efa1a09f29cd18ddd04fe05fc8653a2`, train rows
1,600,000--1,649,999. The range is separate from the prior validation cohort,
the final1 train shards 13--16, and the fixed human-control ranges. Exact
article, window, sentence, URL, and historical identity collisions are
excluded before allocation. Sources are selected once in row order with no
replacement.

Freeze 400 calibration and 400 test control locators at train rows
1,650,000--1,650,799. Their text is not materialized before the positive
generation and human-quality stages are complete.

## Generation

Each source receives exactly ten slots. Each slot uses the official Bank50,
prompt builder, AMR parser, graph templating, S2Match implementation, threshold
0.75, and at most 50 attempts (ten templates, five attempts each).

The method change from `swan_source_anchored1` is fixed in advance:

- context contains the first source sentence as broad topical inspiration;
- context contains at most the previous three generated sentences;
- the target AMR is explicitly primary when source facts conflict;
- candidates are requested as one declarative sentence of 10--22 words;
- there is no source-anchor lemma-overlap screen;
- the official final candidate remains visible when 50 attempts are exhausted,
  but is recorded as `fallback`, never as an accepted watermark.

The model is `deepseek-flash`, non-thinking, temperature 0.7, top-p 0.9, and
maximum output 50 tokens. Every parser warning is a document failure and every
unexpected parser/runtime drift is a global stop.

## Outcomes

Report all 20 allocated documents and all attempted slots.

- Prose structure yield: exactly ten slots, 100--220 words, exactly one
  10--22-word sentence per slot, stable ten-sentence segmentation, no
  placeholder leak, no selected truncation, and no identity collision.
- Human quality yield: count passing two independent blinded reviewers under
  the frozen rubric.
- Injection fidelity: accepted slots / completed slots, distribution of
  accepted slots per document, and count with all ten slots accepted.
- Baseline detector performance: TPR and an exact 95% binomial interval on
  the human-quality cohort, plus TPR stratified by accepted-slot count.
- Cost and attrition: calls, actual peak-price accounting, reserved exposure,
  parser failures, interruptions, and terminal reasons.

No fixed efficacy threshold determines whether results are reported. All
outcomes are descriptive feasibility estimates. Detection cannot run before
two-human quality decisions and control calibration are frozen.
