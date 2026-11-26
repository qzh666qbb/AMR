# Unified TMLR Submission Packet

Date: 2026-10-06

Use: reviewer-facing summary for the single unified manuscript. The SWAN
audit and certified-resegmentation work are two evidence streams in one
submission, not separate papers.

Compiled anonymous draft:
`../swan_branch_c_final_literature_refresh_20261002/tmlr_submission/main.pdf`.

## Working Title

**Sentence Boundaries Are Part of the Watermark Interface: A SWAN Audit and
an Exact Resegmentation Framework**

Chinese title:

**句界是水印接口的一部分：SWAN 系统审计与精确重分句认证框架**

## Abstract

Sentence-level semantic watermarks treat a segmentation of text as detector
input, yet robustness is usually reported for a single segmentation. We study
this interface at behavioral, algorithmic, and systems levels. First, we audit
SWAN. On 30 saved five-unit texts, replacing four sentence-final punctuation
marks with semicolons while preserving lexical tokens and order changed the
number of below-threshold decisions from 1/30 to 30/30; restoring the saved
five spans returned it to 1/30. This establishes a reversible short-text
interface dependence, but SWAN's one-unit score ceiling already explains the
fixed-threshold outcome, and two normal-length count-neutral routes stopped
before detection. Second, we formalize fixed-token, fixed-unit-count boundary
relocation and give exact dynamic programs for independent-span and
first-order adjacent-span detectors. The pairwise program agrees with brute
force on 7,669 systematic and random instances, agrees with the additive
program on 1,000 reductions, and solves a 300-token case containing
14,606,509 legal segmentations in 0.8054 seconds. A compiled factorized
implementation exactly processes a synthetic real-data shape representing
$3.94\times10^{19}$ segmentations. Third, we stress-test the full path on
SemStamp and SimMark. A final frozen SemStamp detector-health run obtained
4.7% test FPR and 95.4% positive TPR, but exact-certificate readiness stopped
before scoring because one document required 78.6 million pruned span pairs
and the two-replay budget was 86.65 GPU-hours. We therefore report no real
certified rate. Together, the results show why segmentation must be specified
as part of the detector contract, what exact certification can guarantee, and
where an audited implementation still becomes impractical.

## Keywords

semantic watermarking; sentence segmentation; certified robustness; dynamic
programming; SWAN; SemStamp; SimMark; reproducibility audit

## Reviewer-Facing Claims

| ID | Claim | Status |
|---|---|---|
| U1 | SWAN's decision changes reversibly under the saved short-text A-B-A intervention | Supported on 30 saved texts |
| U2 | The declared fixed-token, fixed-`N` threat set has an exact DP solution for local detector classes | Supported by oracle tests |
| U3 | The pairwise DP applies to the frozen SemStamp/SimMark score interfaces | Supported by code-interface and equivalence audits |
| U4 | The final SemStamp detector-health setting is usable | Supported by v17 |
| U5 | A real SemStamp certified rate was obtained | Not claimed; v18 stopped before scoring |
| U6 | SimMark is robust or non-robust to resegmentation | Not claimed; its frozen baseline was unhealthy |
| U7 | SWAN's normal-length count-neutral AMR mechanism is established | Not claimed |

## Reviewer-Facing Structure

| Question | Location |
|---|---|
| What empirically changes under SWAN resegmentation? | Part I |
| What is the exact threat set and guarantee? | Part II |
| Why is the DP exact? | Equation 7 and soundness paragraph |
| How is post-certificate FPR controlled? | Calibration subsection |
| Which results use real official detectors? | Systems validation |
| Why is there no final certified rate? | SemStamp v18 readiness table |
| How are all historical stages represented? | Appendices A--E |

## Expected Reviewer Objections

| Objection | Required answer |
|---|---|
| The SWAN result is driven by unit-count collapse | Agree; it is an interface boundary, not an AMR-specific mechanism |
| The certificate does not cover arbitrary text edits | Agree; it covers a declared fixed-token, fixed-`N` finite lattice |
| There is no healthy real-system certified rate | Agree; this is the central empirical limitation |
| The SimMark run should be reported as robustness evidence | Reject; baseline detector health failed |
| The paper combines different watermark systems | They answer one interface question, while all system-specific claims remain separated |
| The engineering history is too long | Keep the decisive stages in the body and the complete WP1--v18 sequence in the appendix |

## Artifact Boundary

Include:

- exact-DP, calibration, adapter and audit code;
- claim registry and evidence matrix;
- frozen aggregate summaries and non-sensitive SHA manifests;
- synthetic oracle tests and environment revisions.

Exclude until license and privacy review:

- sealed source or generated text;
- credentials and local configuration;
- third-party payloads without redistribution permission.

## Submission Gate

TMLR remains the only peer-review target. The manuscript includes all research
streams and has not been externally submitted. External submission still
requires author, affiliation, conflict, ethics, funding, and artifact-license
confirmation. No new experiment is authorized by publication preparation.
