# SWAN Claim-to-Evidence Matrix

Updated: 2026-09-18

This document resolves the restart gate in `RESEARCH_STATE.md` and includes the
subsequent count-neutral construction, positive-asset audits, independent
DeepSeek collection attempts, and retrospective length-gate diagnostic. The
last diagnostic made no new API, parser, detector, or attack calls and did not
tune the threshold.

## Decision

The existing evidence does **not** close the preregistered full
attack-mechanism paper or its Branch B system-audit paper. It does support a
narrower empirical case study: on short locally generated SWAN examples, the
public detector's decision can be changed by punctuation-only sentence
boundary manipulation and reversed by supplying the saved boundaries.

Separately, a synthetic graph-composition diagnostic shows that S2Match scores
fall when exact component graphs are placed under an artificial larger graph.
That diagnostic is not a natural-text parser counterfactual, does not identify
the cause of the real attack, and does not show that parser drift is
unnecessary for real merged text.

That narrower statement must not be generalized to normal-length,
quality-qualified text or to other watermark systems.

## Evidence Matrix

| ID | Candidate claim | Best available evidence | Verdict | Permitted scope |
|---|---|---|---|---|
| C1 | Structural rewriting exposes a practical SWAN attack surface. | Historical 250-document run: fixed `K=4` Valid ASR `191/250` (76.4%); adaptive rescue `218/250` (87.2%). | **Supported as historical motivation.** | Practical attack surface under that generation, review, and feedback protocol; not the final causal result. |
| C2 | SWAN decisions depend on sentence boundaries when tokens and order are held fixed. | Independent short-text set: original escape `1/30`, strict semicolon merge `30/30`, exact saved-boundary restoration `1/30`; paired two-sided McNemar `p=3.73e-9` in both directions. | **Supported for short examples.** | Five-sentence, 17--46 word local SWAN baselines under the public or reused threshold. |
| C3 | Sentence-boundary changes reduce detection beyond the known loss from fewer detection units. | Short-set decomposition attributes most mean z loss to green-rate loss; retrospective normal-total-length batching gives pair z below its count-only counterfactual in `6/6` batches and threshold loss in `5/6`. A detector-blind construction audit found `0/30` conservative split points in the frozen short cohort, so no count-neutral detector comparison was run. | **Suggestive, not confirmatory.** | Mechanism motivation only. The batching uses low-quality, cross-topic oracle assets; construction failure on the short cohort is not a detector result or a general impossibility claim. |
| C4 | Exact boundary restoration reverses the effect at independently controlled FPR. | Short-set restoration recovers 29 detections, but the "calibrated" analysis reuses an existing common threshold rather than estimating condition-specific thresholds on transformed controls. | **Partially supported.** | Decision reversibility under the saved detector spans; not a condition-specific-FPR robustness claim. |
| C5 | S2Match is sensitive to the scope of a synthetically enlarged candidate graph. | Across 108 accepted targets, median F1 is `0.8197` on component graphs, `0.4502` on artificial deterministic compositions, and `0.5200` after merged-text reparsing. Median precision and recall changes are `-0.5048` and `-0.1123`; all 30 document-level precision-loss contrasts are negative. In 605 length2 candidates, >12-word outputs had median graph size `29 vs 19` triples and precision `0.2804 vs 0.3636` relative to 7--12-word outputs, while recall was `0.6471 vs 0.6667`; graph excess correlated with precision at `rho=-0.6722`. | **Supported as a scorer implementation diagnostic.** | The artificial composition is neither a gold AMR nor a parser output for natural text. It cannot establish the causal mechanism of the real attack. |
| C6 | Neural parser drift is not required for the real sentence-boundary attack. | Artificial deterministic composition lowers F1 in `30/30` documents; reparsing then raises F1 in `25/30`. | **Unsupported for real text.** | The constructed graph only shows that the scorer can lose evidence without a parser call on that synthetic input. It is not the no-drift counterfactual AMR of the merged natural text. |
| C7 | The same effect holds on normal-length, quality-qualified watermarked text at controlled FPR. | No completed qualifying experiment. A four-gate audit found 0 existing documents with traceable SWAN injection, independence, normal form, and detector-blind human quality. The frozen final run stopped before Gate A and before attacks, quality review, calibration, or mechanism tests. | **Unsupported and still open.** | Must not appear as a result. |
| C8 | The effect is specific to SWAN rather than text watermarks generally. | Existing KGW and SynthID-Text no-feedback Valid ASR is `0/30` and `1/30`, with unmatched generator and length. | **Supporting observation only.** | No strong cross-watermark specificity claim. |
| C9 | A segmentation-invariant AMR defense is effective. | Local multi-instance, template-specificity, and relation-motif routes all missed their preregistered development gates. | **Unsupported; negative result.** | May document failed approaches and design constraints only. |
| C10 | The contribution is the first generic sentence-boundary attack or unit-count analysis. | AliMark and SwordStamp already cover sentence splitting/merging, resegmentation, and detection-unit effects. | **Contradicted by prior work.** | The novelty claim is limited to a SWAN-specific causal and implementation audit. |
| C11 | A qualifying normal-length SWAN positive set is already available in the checked official release or local artifacts. | Official commit `2ca0c207...` has 36 tracked files, 0 releases, 0 tags, and no pre-generated watermarked-text file; the reconstructed local four-gate inventory has 0 jointly qualifying documents. | **Not supported in the checked scope.** | Bounded asset-availability statement only; not universal nonexistence. |
| C12 | The strict 7--12-word candidate gate is the sole explanation for the low positive yield. | Offline rescoring found 4/246 gate-rejected candidates above 0.75, affecting the first observed threshold pass in 2 slot prefixes. However, 355/359 gate-eligible candidates and 242/246 gate-rejected candidates remained below threshold. | **Gate contribution supported; sole-cause claim unsupported.** | Candidate and observed-slot-prefix evidence only. Adaptive later slots and document completion are unobserved. |
| C13 | Generator choice is irrelevant, so the remaining failure can be attributed causally to the official prompt or length rule. | The 605-candidate diagnostic holds DeepSeek and the prompt fixed. There is no matched randomized generator or prompt ablation; generic model capability does not identify task-specific AMR-template fidelity. | **Unsupported and unresolved.** | Treat model as a controlled constant in this diagnostic, not as an eliminated causal factor. |

## Closure Gate

The strongest existing package can support a bounded technical report or
short empirical case study with C2 as its behavioral center and C5 as a
separate implementation diagnostic. It cannot use C6 as a real-text causal
claim, and it cannot support
the frozen paper claims because all of the following remain missing:

1. a quality-qualified normal-length watermarked denominator;
2. the count-neutral `C2` versus `C0` paired test;
3. condition-specific calibration and independent test FPR;
4. graph-level replication on that same final cohort;
5. the preregistered baseline TPR and quality gates.

Under `experiments/swan_final_confirmation1/protocol.md`, Branch A and Branch B
both require Gate A and original TPR at least 0.80. Neither quantity was
evaluated. Existing evidence therefore cannot be relabeled as either branch.

## Final Confirmation Disposition

The frozen run is **terminated transparently as an incomplete feasibility
run**.

- Gate A required at least 104 eligible baselines among 250 fixed allocations.
- Sixty-six documents completed all eight slots. Their accepted-slot counts
  were 48 with zero, 12 with one, 5 with two, and 1 with three.
- Because at least five accepted slots are necessary, `0/66` completed
  documents could become eligible even before length and blinded quality
  review.
- Reaching Gate A would require at least `104/184` (56.5%) of all remaining
  allocations to become eligible after an observed `0/66`.
- As a descriptive, non-preregistered diagnostic only, `0/66` has a one-sided
  95% binomial upper bound of 4.44% under an IID assumption. The ordered source
  stream and model calls need not be IID, so this is not a formal Gate A test.

The run did not reach its registered endpoint. It must be reported neither as
Gate A success nor as formal Gate A failure. Termination is a resource and
feasibility decision made after inspecting partial checkpoints, not a
confirmatory result.

No continuation, replacement protocol, or API generation is authorized by
this decision. Any future normal-length study must be separately justified
and preregistered; it cannot retroactively complete or tune this run.

## Separate Asset-Collection Gate

`experiments/swan_positive_asset_audit1/` is a new, non-continuation protocol.
It freezes 5 pilot and 30 main allocations from C4 train shard 8 or later,
excluding all prior identities. The exact public SWAN injection path and the
repository's current Claude Sonnet 4.5 default are fixed and declared
non-paper-equivalent. All 35 source identities must be frozen before
generation; pilot data cannot enter main or select parameters; original
detection cannot select documents.

Execution is not authorized because the backend requires a paid API. The only
valid transition requires a frozen pre-execution identity/runtime manifest,
resolution of the pinned local execution dependencies, explicit budget
authorization, and then a returned-model identity probe before generation. A
failed pilot stops this protocol; it does not permit tuning from pilot or
terminated-run checkpoints.

`experiments/swan_positive_collection1/` completes the source-allocation part
of this gate. Its prior snapshot includes the terminated run and contains
18,346 normalized text plus 1,293 URL identities from 13,732 identity-bearing
JSON/JSONL artifacts. The exact first 35 eligible records are C4 shard 8 rows
0--34: 5 pilot followed by 30 main, with no replacement. No historical shard-8
locator or CSV identity collision was found. Independent offline replay
recovered all 35 selections exactly.

A subsequent provenance audit showed that the v1 runtime's local
`third_party/SWAN` tree differs from the official commit at 5 of 36 tracked
paths. Its runtime, pre-execution, and audit artifacts are preserved but
superseded for execution claims. The correction does not invalidate source
selection: the allocation used C4 ordering, identity rules, and
`utils/text_utils.py`, and that extractor is byte-identical to the official
blob. `runtime_v2.json` freezes a separate clean official checkout, exact HEAD
and tree IDs, all 36 blob IDs and SHA-256 hashes, and the unchanged 5+30 source
lineage.

This is not evidence for a SWAN positive, detector TPR, attack success, or ASR.
At the v3 contract freeze, paid API, model-probe, generation, parser, S2Match,
detector, and attack counts were all zero.

`protocol_amendment_v3.md` and its independently audited execution contract
resolve those pre-execution defects without observing model output. The
dedicated environment matches all 16 official pins; 99 installed
distributions and 30 code/control/resource files are frozen. The exact SWAN
checkout is paired with a clean amr-metric-suite commit plus the official SWAN
patch. The wrapper deterministically orders and samples the unchanged bank,
controls S2Match's internal no-argument reseeding, journals each request before
transport, and records parsed AMR, score, acceptance, and fallback status.
Declared `top_p=0.9` is distinguished from the effective Claude 4.5 request,
which omits it.

Local execution readiness is now true; remote execution authorization remains
false. Bedrock profile metadata and one model probe require explicit approval
of both a maximum US-dollar budget and maximum model-call count. The
`InvokeModel` response has no top-level returned `modelId`, so the probe is
defined as requested-profile routing evidence, not an independently returned
model identity. The conservative all-retry estimate is $89.14; the inactive
template proposes a $115/4,001-call ceiling. The runner enforces both limits
before transport, but no active authorization file exists. This remains
pre-execution evidence, not a positive, generation failure, detector result,
or attack result.

The separately frozen local-Qwen backend preflight subsequently executed 50
local generations, 50 parser calls, and 50 S2Match calls across one slot for
each of the five pilot sources. All 50 scores were below 0.75
(maximum 0.5911, mean 0.2765), so 0/5 slots were accepted and the
preregistered >=3/5 gate fixed `stop_local_qwen_route`. DeepSeek and Bedrock
calls, detector calls, and attack calls remained zero. This is narrow
backend-feasibility evidence: it does not show that local generators in
general cannot inject SWAN, and rejected fallbacks are not positive documents.

The non-equivalent DeepSeek-V4.1-Flash preflight completed under a documented
post-warning credential-risk override and the frozen $0.08/51-call ceiling.
One probe and 41 generations cost a conservative peak-price $0.0062358; all 42
journals are complete. Only 1/5 first slots was accepted (41 candidate scores,
maximum 0.75, mean 0.3378), so the preregistered >=3/5 gate fixes
`stop_deepseek_route`. The exposed credential is absent from artifacts and
should still be revoked. No detector or attack was run, and the single
accepted slot is not a complete positive document.

The independent shard-9 DeepSeek pilot later completed under its own frozen
protocol. It produced one 16/16 document, but that document had only 69 words,
so 0/5 passed the complete structural gate and main remained unauthorized.
The separate shard-11 length-controlled run then stopped on a journaled
uncertain request. Its 606 attempt traces contain 605 complete candidates and
one censored trace with no candidate AMR; 359 candidates passed the
length/structure gate and four slots were accepted.

`experiments/swan_length_gate_tradeoff1/` rescored all 605 available AMRs
offline. It reproduced all 359 historical scores exactly and found four
additional threshold passes among the 246 gate-rejected candidates. Those
four occur in two slot prefixes, whose first threshold-passing candidates
were both six words. This supports a real gate tradeoff, but not the claim
that the gate explains most failures or that a different model is unnecessary.
No document-level counterfactual is available because earlier acceptance
would alter subsequent adaptive generation.
