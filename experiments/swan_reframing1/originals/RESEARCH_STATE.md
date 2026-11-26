# AMR-SWAN Research State

Updated: 2026-09-18

This is the active project entry point. `CURRENT_RESULTS.md` is the historical
evidence ledger; experiment directories remain the reproducibility source.

## Core Question

On normal-length, quality-qualified SWAN text, does changing sentence-boundary
placement still lower detection when the number of detection units is held
constant? If so, is the loss accompanied by changes in the actual candidate
template graphs produced by the frozen parser and their matches to the fixed
AMR bank?

The project is a SWAN-specific mechanism audit. It is not a claim of a new
generic sentence-boundary attack, a universally strongest watermark attack,
an attack on "AMR semantics," or a completed segmentation-invariant defense.
The AMR bank is fixed. Synthetic deterministic compositions are scorer
diagnostics only; they are not natural-text parser outputs or causal
counterfactuals.

## Evidence That Survives The Reset

1. The historical 250-document study establishes a practical SWAN attack
   surface: fixed `K=4` Valid ASR was `191/250` (76.4%), and adaptive rescue
   reached `218/250` (87.2%). These results do not establish the final causal
   mechanism or normal-length generality.
2. On an independent 30-document short-text set, boundary-only rewriting
   reached `29/30` no-feedback Valid ASR. In the strict punctuation control,
   the public threshold escape count changed from `1/30` for the original
   five units to `30/30` after merging and returned to `1/30` when the saved
   five boundaries were supplied again. This is strong evidence for
   short-text segmentation dependence.
3. In the saved 108-target scorer audit, median target S2Match F1 changed from
   `0.8197` on original component graphs to `0.4502` after synthetic
   deterministic composition and `0.5200` after merged-text reparsing. This
   quantifies S2Match sensitivity to the constructed graph scope. It does not
   establish the causal mechanism of the natural-text attack, and it cannot
   show that parser drift is unnecessary for real merged text.
4. AliMark and SwordStamp already cover generic sentence splitting/merging,
   unit-count effects, and resegmentation-aware detection. The remaining
   defensible contribution is the system-specific SWAN causal audit.
5. A detector-blind count-neutral construction audit found that `0/30` frozen
   short documents contain a conservative natural split point, although
   `23/30` contain at least one related adjacent merge. It stopped before AMR
   parsing and S2Match. This is a cohort-feasibility negative result, not a
   detector result and not evidence against count-neutral effects on normal
   prose.

## Questions Still Open

- Whether count-neutral boundary exchange lowers SWAN detection on
  normal-length, quality-qualified watermarked text.
- Whether exact boundary restoration reverses that loss under independently
  calibrated condition-specific thresholds.
- Whether the actual parser-produced candidate template graphs and their
  fixed-bank matches change on that same final quality set.
- Whether a matched-length, matched-generator comparison supports a strong
  SWAN-specificity claim. Existing KGW/SynthID results are supporting only.

## Claim-to-Evidence Decision

`CLAIM_EVIDENCE_MATRIX.md` is the active decision record. Existing evidence
supports a narrow short-text SWAN segmentation case study and a separate
synthetic S2Match implementation diagnostic. It does not establish an AMR-
specific natural-text failure mechanism and does not close the preregistered
full paper or its Branch B because the normal-length, quality, calibration,
and count-neutral detector-comparison gates were not evaluated.

## Terminated Partial Confirmation Run

`experiments/swan_final_confirmation1/` is preserved and terminated as an
incomplete feasibility run.

- 250 watermarked sources and 500 human controls were frozen.
- 66 complete eight-slot baselines and 558 slot checkpoints were produced.
- 27/558 slots met the target; per-document accepted-slot counts were
  0 (48 documents), 1 (12), 2 (5), and 3 (1).
- 0/66 baselines met the frozen minimum of five accepted slots.
- 5,510/5,510 recorded API calls are complete; no request is in flight.

This is not a Gate A result because the fixed 250 allocations were not
completed. It must not be reported as either experimental success or formal
Gate A failure. Reaching Gate A would require at least 104 of the remaining
184 allocations to become eligible after 0 of the first 66 complete
allocations met even the five-accepted-slot prerequisite. The run will not be
resumed; any future study requires a separately justified preregistration and
must not tune this protocol from the observed checkpoints.

## Positive-Asset Audit

`experiments/swan_positive_asset_audit1/` freezes the public and local asset
inventory. At official SWAN commit
`2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a`, the checked 36-file tree,
releases, tags, full public git history, paper links, and targeted dataset
searches contain no pre-generated watermarked-text release. This is a bounded
statement about the checked public locations, not universal nonexistence.

No existing local candidate satisfies all four saved-evidence gates:
traceable SWAN injection, document independence, 100--220 words with at least
8 sentence units, and detector-blind human quality. The closest quality asset
has 14/30 automated-quality C4 windows but no injection; the closest traceable
cohort has 30 independent SWAN baselines but only 17--46 words. Six
normal-length oracle batches are cross-topic statistical containers. In the
terminated run, 56/66 complete baselines had normal form, but 0/66 met its
minimum injection prerequisite and no quality review ran.

A separate collection protocol is frozen for 5 pilot plus 30 disjoint main
allocations beginning at C4 train shard 8. It uses the exact public injection
path and the repository's current Claude Sonnet 4.5 default, explicitly not
the paper's retired Claude 3.5 model. Pilot data cannot tune or enter main,
source replacement is forbidden, quality is frozen before detection, and
original detector response is an outcome rather than an inclusion gate.
Execution remains unauthorized because it requires a paid API.

`experiments/swan_positive_collection1/` now freezes the source side of that
protocol. A fresh scan considered 29,160 JSON/JSONL artifacts, parsed 13,732
identity-bearing files, and retained 18,346 normalized text identities plus
1,293 URL identities; the terminated final run is explicitly included. The
first 35 eligible records were C4 shard 8 rows 0--34, so the first 5 are frozen
as pilot and the next 30 as main. A supplemental scan found no prior shard-8
locator and no collision in 1,327 identity-like values from 70 CSV files.

The original pre-execution manifest hashed 54 files, but a provenance
correction found that its `third_party/SWAN` root is not byte-identical to the
claimed official commit. Five of the 36 tracked paths differ:
`detection/parse_machine_text.py`, both injection files, `utils/amr_utils.py`,
and `utils/bedrock_utils.py`. The v1 `runtime.json`,
`pre_execution_manifest.json`, and `audit.json` are preserved but superseded
for execution provenance.

`runtime_v2.json` now points to a separate clean checkout with exact HEAD
`2ca0c207...`, tree `2195cce...`, and all 36 official blob IDs and SHA-256
hashes frozen. The source allocation remains valid because
`utils/text_utils.py`, the only upstream code used by allocation, is
byte-identical. Independent v2 audit again recovers 5 pilot plus 30 main.

The pre-execution defects are now resolved by
`protocol_amendment_v3.md` and `execution_contract_v3.json`. A dedicated
`.venv-swan-positive` matches all 16 official package pins and freezes 99
installed distributions. A clean amr-metric-suite checkout at
`711a231d...` is combined mechanically with the official SWAN S2Match patch;
the parser/tokenizer, GloVe, NLTK, and spaCy model are bound and hashed.

The external runner preserves the official prompt, parse, normalization,
matching, threshold, and retry logic while adding deterministic JSON-order
bank sampling, isolated slot seeds, deterministic S2Match RNG handling,
single-attempt transport journaling, and explicit acceptance/fallback
evidence. For Claude Sonnet 4.5, `top_p=0.9` remains the declared parameter but
the effective request records `top_p=null`, matching official behavior.
Bedrock's top-level `InvokeModel` response does not return `modelId`, so the
old returned-identity claim is replaced by frozen inference-profile metadata,
requested profile ID, AWS request ID, and provider response metadata.

Independent v3 audit verifies local execution readiness, but remote execution
remains unauthorized. The one prior public C4 request is unchanged; AWS
control-plane, model-probe, generation, parser, S2Match, detector, and attack
counts remain zero. No watermarked positive exists yet.

A separately frozen, non-equivalent local-backend preflight used
Qwen2.5-0.5B-Instruct on the first slot of each of the five pilot sources.
All 50 local generations completed and received one parser and S2Match call.
No candidate reached the 0.75 injection threshold: 0/5 slots were accepted,
the maximum candidate score was 0.5911, and the preregistered >=3/5 gate
failed. Independent audit therefore fixes `stop_local_qwen_route`. These are
backend-feasibility results, not detector or attack results. DeepSeek and
Bedrock calls remain zero.

A separate, non-equivalent DeepSeek-V4.1-Flash preflight completed on the same
five first slots. A user-directed credential-risk override was recorded
without falsely claiming that the exposed credential had been rotated. The
run used one probe and 41 generation calls; all 42 API journals are complete,
with conservative peak-price cost $0.0062358 under the $0.08/51-call ceiling.
Only 1/5 slots was accepted, so the preregistered >=3/5 gate failed and
`stop_deepseek_route` is fixed. No detector or attack was run.

## Independent DeepSeek Confirmation: Pilot Stopped

`experiments/swan_positive_deepseek_confirmation1/` is a new experiment, not
a continuation or retuning of the failed five-source preflight. Its
preregistered five-document pilot is now terminal:

- source allocation used previously unseen C4 realnewslike train shard 9,
  with a fresh full-history identity snapshot;
- 5 pilot and 30 main sources were allocated together before model output;
- each document requires 16/16 accepted slots at S2Match >=0.75, 100--220
  words, exactly 16 sentence units, no AMR leakage, and two independent blind
  quality passes;
- each slot has a fixed 128-trial ceiling, 26 templates, and at most 5 retries
  per template; fallback never passes;
- pilot and main have separate immutable authorization files, call ceilings,
  and USD ceilings; main remains blocked until at least one pilot document
  passes the complete quality gate;
- every transmitted DeepSeek request is journaled before transport, and an
  uncertain request blocks continuation.

"Tuning after observing results" is now explicitly defined as designing a
separate future experiment with a new name and wholly unseen sources. It does
not permit changing this experiment's prompt, model, source order, template
count, retry count, threshold, length gate, or quality rule and resuming on
the same data.

`experiments/swan_count_neutral_confirmation1/` is the prepared downstream
protocol. For each quality-qualified 16-sentence main document it selects two
nonadjacent syntactically valid boundaries by a detector-blind hash. A changes
only boundary a from period to semicolon; B changes only boundary b. Both have
15 detector units and identical case-sensitive lexical sequence, order, and
punctuation multiset, so A to B is exactly one split plus one merge. The
runner also preregisters 250 calibration and 250 test controls from unseen C4
train shard 10, a common <=1% calibration-FPR threshold, independent test FPR,
and deterministic composition versus merged-text-reparse precision/recall/F1
decomposition.

Shard 9 rows 0--34 remain frozen as 5 pilot plus 30 main sources. The pilot
used one probe plus 904 generation calls; all 905 journals are complete, with
421,527 prompt tokens, 15,840 completion tokens, and conservative peak-price
cost $0.1454661 under the $17.49/10,241-call authorization.

One of five documents completed 16/16 accepted slots. It had 69 words and
exactly 16 sentence units, so it failed the frozen 100--220 word gate. The
other four documents exhausted slot 0 or slot 1. Thus injection completion
was 1/5, structural eligibility was 0/5, and the exported blind packet is
empty. No reviewer judgments were fabricated. The pilot continuation gate
failed before quality review, main remains unauthorized with zero calls, and
the downstream count-neutral confirmation remains blocked. No detector,
attack, shard-10 control, or mechanism run occurred.

## Length-Controlled DeepSeek Follow-up: Operationally Stopped

`experiments/swan_positive_deepseek_length_confirmation2/` is a separately
preregistered follow-up motivated by the closed pilot's 69-word failure. It
does not reuse or relabel any shard-9 output. Before seeing new model output,
the experiment froze an appended 7--12-word prompt instruction and a
candidate gate requiring 7--12 lexical words, exactly one NLTK sentence unit,
terminal punctuation, and then S2Match >=0.75.

All 35 shard-11 sources were allocated before generation as 5 pilot plus 30
main. The complete history snapshot found zero text or URL identity overlap.
The frozen pilot ceiling is 10,241 calls and $18.19 including contingency
(conservative bound $14.551215).

The pilot stopped after a journaled request returned `ReadTimeout`.
There are 607 call journals: 606 complete and one
`failed_or_uncertain`. The complete calls contain 312,462 prompt tokens and
8,962 completion tokens. Complete-call peak-price cost is $0.104493; charging
the uncertain request at its full reserve gives $0.1055448 authorization
accounting.

The 606 attempt traces comprise 605 complete candidates and one uncertain
request with no response or candidate AMR. Among the complete candidates, 359
passed the 7--12-word gate and four slots were accepted, but no document
completed 16/16 slots. Three documents are terminal injection failures, the
fourth is censored by the uncertain call, and the fifth was not started. This
is an operationally incomplete pilot, not a five-document structural-gate
estimate. The uncertain request is not retried, main remains unauthorized,
and no detector, attack, or count-neutral stage ran.

## Retrospective Length-Gate Diagnostic

`experiments/swan_length_gate_tradeoff1/` rescored all 605 available
candidate AMRs offline with the original per-attempt seeds. It reports 605
unique candidate-score observations and made zero model, parser, network,
detector, or attack calls. Deterministic implementation reruns are not treated
as new samples. All 359 historical scores reproduced exactly.

Four of 246 gate-rejected candidates had F1 >=0.75. They occur in two observed
slot prefixes: without applying the gate to the already observed prefix, the
first threshold pass would have appeared at a six-word candidate in each
slot. This is direct evidence that the strict per-slot length gate reduced
candidate and observed-prefix yield. It is not a document-level
counterfactual because accepting either candidate would have changed all
later generation.

The gate is not the sole or dominant candidate-level explanation:
355/359 gate-eligible candidates still failed S2Match, and 242/246 rejected
candidates also scored below threshold. Overlong candidates had median graph
size 29 triples, precision 0.2804, recall 0.6471, and F1 0.3889, versus 19
triples, precision 0.3636, recall 0.6667, and F1 0.4762 in the 7--12-word
group. Candidate-minus-target graph size correlated with precision at
`rho=-0.6722`, recall at `rho=0.1053`, and F1 at `rho=-0.5250`. These
descriptive results are consistent with whole-graph precision dilution for
overlong candidates. They do not isolate a prompt effect, compare models, or
show that generator choice is irrelevant.

## Resilient Length Confirmation: Frozen, Awaiting Authorization

`experiments/swan_positive_deepseek_length_confirmation3/` is a new
prospective experiment on unseen C4 realnewslike train shard 12. It preserves
all length-confirmation2 generation and quality parameters. The sole design
change is operational: an uncertain request is never retried, its full
reserve is charged, the current document becomes an operational failure in
the denominator, and later preallocated documents continue.

The complete history snapshot contains 19,407 normalized text identities and
1,398 URL identities. All 35 newly allocated identities are unique and have
zero historical overlap. Network-free tests and both prior-runner regressions
pass 36/36. The frozen pilot ceiling is 10,241 calls and $18.29 including
contingency (conservative bound $14.628629). Current DeepSeek calls,
generation attempts, and phase authorizations are all zero. Main remains
separately blocked.

## Archived Directions

The following are historical evidence or negative results, not active work:

- Plan E prompt expansion, best-of-k ASR optimization, and adaptive rescue;
- microfact, span compiler, dependency pruning, and natural-window searches;
- local multi-instance, template-specificity, and relation-motif defenses;
- unmatched KGW/SynthID transfer as a strong causal specificity claim;
- the superseded strict-30 paper and pre-unification plans.

Raw artifacts remain available for reproducibility. They should be opened only
when a current claim requires their exact evidence.

## Current Work Rule

No API experiment is active. The old five-source Qwen2.5-0.5B and
DeepSeek-V4.1-Flash preflight routes are closed and must not be retuned on
their observed sources. The independent DeepSeek confirmation pilot is also
closed after its preregistered structural gate failed at 0/5. Its 30 main
sources remain frozen but unauthorized and must not be run.

The exposed old DeepSeek credential remains excluded from artifacts and
should be revoked. The official Claude path remains an alternative locally
ready route, not an active run. The frozen 30-document short cohort remains
exhausted for its prior conservative count-neutral construction: its `0/30`
coverage cannot be changed by post-hoc rule relaxation. The new A/B protocol
cannot begin because no independent main quality decision exists. The
terminated DeepSeek pilot must not be resumed or retuned on shard 9, and
historical attack optimization and failed defense branches remain closed.
