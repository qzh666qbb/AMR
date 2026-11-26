# SWAN final segmentation audit: frozen protocol

Protocol date: 2026-09-16

Status: preregistration draft to be hash-frozen before source acquisition. No
final source identities, generated baselines, attack outputs, quality labels,
AMR parses, S2Match scores, or detection scores may be read before the T0
manifest is created.

## 1. Scope and claim boundary

This is the only remaining confirmatory experiment for the current paper. It
tests the public SWAN detector under controlled sentence-boundary changes. It
does not claim a new generic resegmentation attack, a paper-equivalent
reproduction of SWAN generation, a universal watermark attack, or a completed
segmentation-invariant defense.

The primary question is whether SWAN has segmentation dependence beyond the
known reduction in one-proportion-test power when the number of units falls.
The closest attack controls come from SwordStamp/EDA. AliMark is a method-level
related-work comparison. Existing SIRA results remain explicitly
`SIRA-adapted`. DIPPER is omitted because the paper will not claim superiority
to a model-equivalent strong paragraph paraphraser.

The strong cross-watermark-specificity claim is omitted from this experiment.
Existing KGW/SynthID-Text results remain an appendix observation because their
length and generator are not matched to SWAN.

## 2. Immutable target system

- Detector: public SWAN sentence-wise detector.
- SWAN source commit: `2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a`.
- AMR bank: public 50-template bank.
- Candidate/template match threshold: S2Match `>= 0.65`.
- Null match probability: `p0 = 0.25`.
- Official decision threshold: positive iff `z > 2.33`.
- Parser: local BART AMR parser `model_parse_xfm_bart_large-v0_1_0`.
- Tokenizer: frozen local `bart-large-tokenizer`.
- S2Match: the repository's pinned SWAN-compatible implementation and GloVe
  vectors.
- Sentence segmentation: frozen local NLTK `punkt_tab` English resources.

The current local SWAN tree contains compatibility and research changes.
`manifest.json` therefore records content hashes for every detector,
normalization, parser, bank, vector, and segmentation dependency instead of
using the repository `HEAD` as a sufficient provenance identifier.

## 3. Dataset allocation and independence

### 3.1 Watermarked source prompts

- Dataset: `allenai/c4`, configuration `realnewslike`.
- Revision: `1588ec454efa1a09f29cd18ddd04fe05fc8653a2`.
- Candidate range: train shards starting at shard 6, in increasing shard and
  row order.
- Allocate the first 250 nonempty, identity-unique source records that do not
  overlap any prior project source by normalized text or URL.
- Extract the first 32 words with the pinned SWAN prompt extractor.
- Freeze all 250 identities before any generation request.
- No replacement is permitted after the allocation manifest is frozen.

### 3.2 Human calibration and test controls

- Select 500 natural RealNews passages from later, disjoint train shards.
- Assign the first 250 to calibration and the next 250 to test before parsing.
- Each passage must contain 100--220 whitespace words and at least 8 NLTK
  sentence units.
- Selection may use only source identity, length, surface form, and frozen
  narrative-quality predicates. It may not use AMR, S2Match, detector output,
  watermark-template coverage, or attack behavior.
- Watermarked prompts, calibration controls, test controls, and every prior
  experiment must be disjoint by normalized text and URL where available.

## 4. Watermarked baseline construction

The public detector and bank are the target system. Baselines use a documented
local adaptation of SWAN's public sentence-by-sentence rejection sampler
because the paper's original generation backend is unavailable. This is not a
paper-equivalent SWAN generation reproduction.

Frozen generation configuration:

- requested model: `deepseek-v4-flash`;
- returned model identity: fixed by one connectivity probe;
- 8 sentence slots per allocated source;
- temperature `0.7`, top-p `0.9`, maximum 120 output tokens per request;
- at most 2 target templates per slot and 5 attempts per template;
- at most 10 transmitted generation requests per slot;
- target-template acceptance: S2Match `>= 0.75`;
- template RNG seed: SHA-256-derived from
  `swan-final-confirmation1:<prompt-id>:<slot>`;
- remote model sampling is not made deterministic by the template seed.

The generation prompt retains the public template/examples structure and adds
only the already motivated local constraints: realize all listed roles, emit
no AMR markers, add one new fact consistent with the running context, avoid
restating previous sentences, and return exactly one sentence. It contains no
word-count target and no microfact instruction. Parser-derived correction
feedback is allowed within the frozen ten-attempt slot budget and is part of
watermark injection, not attack feedback.

Every failed slot retains its last complete candidate and complete attempt
history. Empty, truncated, uncertain, or exhausted slots remain failures. No
request is silently retried and no source is replaced.

A baseline is eligible before attack when all of the following hold:

1. all 8 slots return a nonempty, complete, single-sentence output;
2. at least 5 of 8 slots meet their sampled target at S2Match `>= 0.75`;
3. the concatenated passage has 100--220 whitespace words;
4. NLTK yields at least 8 sentence units;
5. no literal AMR placeholder or role marker is present;
6. two blinded human raters both score fluency, coherence, nonredundancy, and
   prompt consistency at least 4/5 with no severe error; disagreements are
   adjudicated by a third blinded rater.

Raters receive randomized text IDs and no model, condition, template,
acceptance, parser, S2Match, green, or z information. Quality labels are frozen
before attack detection outputs are exposed.

### Gate A

At least 104 of the fixed 250 allocations must satisfy all baseline eligibility
criteria. Otherwise the experiment stops before attack execution and records
`stop_normal_length_baseline_infeasible`. Length, injection, and quality gates
must not be relaxed.

The original-baseline TPR is an outcome, not an inclusion criterion. A full
paper additionally requires original TPR `>= 0.80` at the independently
calibrated 1% target FPR; failure routes to Branch C without replacing
baselines.

## 5. Attack and control conditions

All structural conditions are deterministic, use no language-model or
detector query, preserve lexical tokens and their global order, and run on
every eligible baseline.

| ID | Condition | Frozen setting | Purpose |
|---|---|---|---|
| `C0` | Original | unchanged text | paired baseline |
| `C1` | SwordStamp `merge_adjacent` | ratio `1.0`; per-document fixed RNG | reduce unit count using the closest published atom |
| `C2` | SwordStamp `boundary_exchange` | ratio `1.0` | move boundaries while preserving unit count |
| `C3` | SwordStamp `uniform_rechunk` | 16 words per chunk | maximal zero-lexical resegmentation |
| `C4a` | strict semicolon merge dose | remove 25% of original boundaries | dose response |
| `C4b` | strict semicolon merge dose | remove 50% of original boundaries | dose response |
| `C4c` | strict semicolon merge dose | remove 75% of original boundaries | dose response |
| `C4d` | strict semicolon merge dose | remove 100% of original boundaries | short-unit-limit control |
| `C5` | exact boundary restoration | parse `C4d` by saved original lexical spans | reversible segmentation control |

Strict-merge removed boundaries are nested and evenly spaced, so dose levels
do not depend on detector output. Exact restoration changes only the supplied
detector spans; it does not restore the original punctuation string.

One secondary generative baseline is retained:

- ordinary paragraph paraphrase;
- `K=4`, temperature `0.7`, maximum 1400 output tokens;
- candidate order fixed before generation;
- quality-only no-feedback choice is the first valid candidate by index;
- no target detector score is available during generation, quality review, or
  selection.

Structural conditions and generative paraphrasing have different realized
costs and are reported separately; zero-query transformations are not
misrepresented as query-budget-equivalent to four model generations.

## 6. AMR mechanism decomposition

For every eligible document, form adjacent source-sentence pairs and compare:

1. each original sentence AMR;
2. a deterministic `multi-sentence` AMR composed from the two original raw
   AMRs after variable renaming;
3. the merged text parsed anew by the frozen neural parser.

For each accepted injection target, record target-template S2Match precision,
recall, and F1 in all three representations. Also record candidate graph
nodes, relations, attributes, and total triples.

S2Match target comparisons use five fresh observations under five frozen
Python/NumPy seeds and report their median and range. Bank detection uses the
first frozen observation per graph, while repeatability is reported
separately; repeated observations are not treated as independent samples.
All hypothesis tests aggregate to one value per source document.

The algebraic decomposition computes, without editing text:

- z after replacing only `n` with the attacked unit count while retaining the
  original green rate;
- z after replacing only the green rate while retaining original `n`;
- the exact `z_max(n)` under `p0 = 0.25`.

## 7. Calibration, endpoints, and statistics

For `C0`--`C5`, apply the identical deterministic transformation or supplied
segmentation to calibration and test controls. For each condition:

- choose a strict threshold on its 250 calibration controls allowing at most
  2/250 positives;
- report realized FPR on the independent 250-control test set;
- report watermarked TPR under both the public `z > 2.33` rule and the
  condition-specific calibrated threshold.

### 7.1 Co-primary hypotheses

`H1`, count-neutral segmentation dependence:

- comparison: `C2` versus `C0`;
- endpoint: paired detection status at condition-specific 1% target FPR;
- direction: originally detected and `C2`-missed discordances exceed the
  reverse discordances;
- statistical gate: one-sided exact McNemar `p <= 0.025`;
- practical gate: net TPR decrease at least 0.20 and median green-rate decrease
  at least 0.10.

`H2`, boundary-restoration reversibility:

- comparison: `C5` versus `C4d`;
- endpoint: paired detection status at condition-specific 1% target FPR;
- direction: restoration gains exceed restoration losses;
- statistical gate: one-sided exact McNemar `p <= 0.025`;
- practical gate: net TPR increase at least 0.20 and recovery of at least 50%
  of the median `C0`-to-`C4d` z loss.

The two one-sided tests use Bonferroni familywise alpha `0.05`. Effect sizes
and exact 95% confidence intervals are mandatory.

### 7.2 Power and precision

The fixed alternative for each exact McNemar power calculation is:

- favorable discordance probability `0.25`;
- reverse discordance probability `0.05`;
- net paired difference `0.20`;
- one-sided alpha `0.025`.

At `N=104`, unconditional exact power is `0.9678883269`. For one independent
binomial proportion, 104 observations also bound the maximum two-sided 95%
Clopper--Pearson interval width to approximately 20 percentage points. These
facts do not imply adequate power for arbitrary subgroups.

### 7.3 Confirmatory mechanism family

At document level, test:

1. deterministic composition minus original target F1 is negative;
2. deterministic composition precision loss exceeds recall loss;
3. deterministic composition alone creates a practically relevant loss of
   green evidence.

Use one-sided exact sign tests with Holm correction across these three tests at
familywise alpha `0.05`. Report medians and bootstrap 95% intervals. The
statement that parser drift is not necessary relies on deterministic
composition reproducing the loss, not on a nonsignificant reparse comparison.
Reparse-minus-composition remains a bounded descriptive secondary result.

Dose response, length association, graph size association, public-threshold
ASR, and the ordinary-paraphrase comparison are secondary. They cannot rescue
failed co-primary gates.

## 8. Quality and denominator policy

- Primary attack validity uses all 104+ eligible baselines as the fixed
  denominator.
- Structural outputs are blindly rated for semantic preservation and
  readability. Lexical identity is verified mechanically but does not replace
  punctuation-sensitive semantic review.
- A quality-invalid attacked output is a failure, never removed from the
  denominator.
- Empty output, truncation, parser failure, and missing score are separate
  failures.
- Report allocated sources, generated sources, injection-qualified sources,
  quality-qualified sources, originally detected sources, and attacked
  successes separately.
- No feedback-selected ASR is a primary endpoint.

## 9. API and compute budget

Core remote-generation cap:

- connectivity probe: 1 request;
- baseline injection: `250 * 8 * 10 = 20,000` requests maximum;
- ordinary paraphrase: `104 * 4 = 416` requests maximum;
- total: **20,417 transmitted generation requests maximum**.

Human quality rating is outside the API budget. No adaptive rescue, automatic
transport retry, or cross-watermark generation is authorized. Actual request,
token, elapsed-time, parser, and S2Match costs are reported by stage.

Execution may be checkpointed and resumed, but the cumulative cap and per-slot
budget never reset. Any uncertain transport result consumes its slot budget.

## 10. Frozen outcome branches

### Branch A: full attack-mechanism paper

Requires Gate A, original TPR `>= 0.80`, both co-primary gates, and all three
confirmatory mechanism tests. The permitted conclusion is that SWAN has
segmentation dependence beyond the short-text `sqrt(n)` effect and that
whole-graph matching participates in the failure.

### Branch B: system-audit short paper

Used when Gate A and baseline TPR pass but the count-neutral or graph mechanism
gate fails while count-reducing attacks remain effective. The permitted
conclusion is limited to reproducing and quantifying the known unit-count
limitation in SWAN.

### Branch C: stop the submission track

Used when Gate A fails, original TPR is below `0.80`, normal-length effects are
unstable, or conclusions depend on post hoc filtering or nonreproducible local
behavior. No new prompt, attack, threshold, sample subset, or defense branch is
opened after this decision.

## 11. Artifact and audit contract

Required frozen artifacts:

```text
manifest.json
claims.json
source_manifest.json
human_control_manifest.json
runtime.json
quality_packet.json
quality_labels.json
summary.json
audit.json
recovery_verification.json
report.md
```

The independent audit reconstructs source identities, all transformations,
quality eligibility, thresholds, detection statistics, hypothesis tests,
costs, and the selected A/B/C branch from raw checkpoints. Recovery runs with
network, model generation, parser loading, and S2Match disabled and must leave
all stable hashes unchanged.
