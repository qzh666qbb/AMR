# WP2-v9 SimMark Exploratory Long-Run Protocol

Date: 2026-09-23

Status: **frozen before the first formal gamma fit or certificate score**.

This is a new exploratory protocol. It does not modify or retroactively pass
WP2-v6, WP2-v7, or WP2-v8. The user explicitly authorizes an approximately
three-day RTX 3090 run and withdraws the earlier 48 GPU-hour stopping rule for
this protocol only.

## 1. Scope

- Run the frozen SimMark system only.
- Fit the official SimMark `gamma` on the 200 frozen `detector_fit` null
  documents.
- Compute exact certificates for the 400 calibration null, 400 independent
  test null, and 1,000 clean positive documents.
- Report radii `k=0,1,2,3`, using `min(k, original_boundary_count)` when a
  document has fewer than `k` boundaries.
- Do not run SemStamp in this stage. A SimMark pass is therefore not an
  overall WP2 or WP3 pass.
- Do not generate or paraphrase text and do not call an external API.

## 2. Frozen Inputs

The inherited detector and data contract is
`../certified_resegmentation_wp2_readiness1/PROTOCOL.md` with SHA256:

`9e3017c1d6645452d232d191ec95e3b127c1ba7d31d1082a7793d9347b08d2ec`

The ordered SimMark identity manifest is:

`../certified_resegmentation_wp2_v3_readiness1/system/simmark_v3_readiness_rows.jsonl`

with SHA256:

`cdc7140b774b5dc5f4e1c30c719f3cc65f36f6974190eaea20555f87f09aa668`

The score-blind workload manifest is:

`../certified_resegmentation_wp2_v6_feature1/simmark_workload_rows.jsonl`

with SHA256:

`04f17eb7c73f6ca9a8e379615e1062eaee37a63a3794ae39ff81b835929de6eb`

The ordered rows are frozen as:

| Manifest indices | Cohort | Count | Use |
|---|---:|---:|---|
| 0--199 | `detector_fit` null | 200 | `gamma` only |
| 200--599 | `certificate_calibration` null | 400 | thresholds only |
| 600--999 | `independent_test` null | 400 | FPR only |
| 1000--1999 | clean `positive` | 1000 | non-vacuity only |

All 2,000 rows must match the frozen raw-text and structural-tape identities.
All 1,800 certificate rows must remain eligible and must have all queried
SimMark spans legal under the native 512-token limit, as established by the
frozen workload manifest. Any mismatch stops the runner.

Frozen SimMark identities:

- code revision:
  `8b91c97cc1d8cc4a219917cdff628ae750f8dd5a`;
- embedder:
  `hkunlp/instructor-large@54e5ffb8d484de506e59443b07dc819fb15c7233`;
- instruction: `Represent the sentence for cosine similarity:`;
- cosine interval: `[0.68,0.76]`;
- soft-count scale: `K=250`;
- PCA: disabled;
- `fix_space=True`;
- embeddings: normalized float32.

The existing WP2-v6 C++ source remains frozen with SHA256:

`d77d23c0e44a343c154e93d9897ee3e40c1a05194d9200108ff7e619f52e1360`

The executable SHA256 is recorded at launch and may differ by compiler and
platform. It must pass the existing v6 tests before formal execution.

## 3. Gamma Fit

Only original P0 adjacent-unit cosine similarities from rows 0--199 enter the
fit. For each document, SimMark preprocessing is applied once and all P0
embeddings are computed by the frozen model. The distances from all 200
documents are pooled in frozen manifest order.

The official estimator is reproduced exactly:

1. `counts, bins = np.histogram(distances, bins=1000)`;
2. `centers = (bins[:-1] + bins[1:]) / 2`;
3. select centers satisfying `0.68 <= center <= 0.76`;
4. `gamma = counts[selected].sum() / len(distances)`.

Calibration, test, and positive data cannot enter `gamma`. Each fit document
is atomically checkpointed with its complete distance vector. The aggregate
gamma artifact records the ordered fit-row digest.

## 4. Exact Certificates

For each certificate document:

1. Reconstruct the frozen `StructuredDocument` and verify raw, tape, atom, and
   unit identities.
2. Ask the frozen C++ core for the exact queried-span topology at each
   effective radius using compact synthetic mode 5.
3. Verify nesting of the queried-span sets and independently enforce the
   native 512-token bound.
4. Encode every radius-3 queried span once with batch size 128 into a float32
   disk-backed array. No FP16, quantization, approximate search, or random
   sampling is allowed.
5. Stream one exact mode-6 sidecar per distinct effective radius and invoke
   the frozen C++ dynamic program.
6. Recompute both the P0 raw sum and the returned worst-witness raw sum from
   stored embeddings. The maximum allowed absolute disagreement with the core
   is `1e-8`.
7. Convert each minimum raw sum to the official fixed-unit-count statistic:

$$
C_k =
\frac{G_k-\gamma m}
{\sqrt{m\gamma(1-\gamma)+10^{-12}}},
$$

where `m` is the number of original boundaries and `G_k` is the minimum
soft-count sum over all legal partitions within radius `k`.

The exact DP covers every legal resegmentation in the frozen threat set.
Random candidates, detector calls on joined strings, and post-score changes
to eligibility or topology are prohibited.

## 5. Calibration and Endpoints

For each radius, use only the 400 calibration scores and target
`alpha=0.05`:

$$
r_k=\left\lceil(400+1)(1-0.05)\right\rceil,
\qquad \tau_k=C_{k,(r_k)}.
$$

Detection is strictly `C_k > tau_k`.

For the 400 independent test nulls:

- primary `k=1` FPR gate: one-sided 97.5% Clopper--Pearson upper bound
  `<=0.08`;
- secondary `k=0,2,3`: one-sided 95% intervals, without a project gate.

For the 1,000 positives:

- baseline `k=0` point estimate must be `>=0.80`;
- primary `k=1` point estimate must be `>=0.20`;
- primary `k=1` one-sided 95% Clopper--Pearson lower bound must be `>0.10`;
- report all radius rates, `C0-Ck`, raw-positive conditional retention, and
  threat-set sizes.

These are SimMark-stage gates only. Test and positive rows cannot alter
`gamma`, thresholds, eligibility, or the threat set.

## 6. Recovery and Resource Contract

- The 48 GPU-hour gate is explicitly absent.
- Expected wall time is approximately 60--72 hours on the available RTX
  3090; elapsed time is descriptive, not a stopping rule.
- Before launch, require CUDA, frozen input hashes, the official repository
  revisions and model-weight hashes, at least 10 GiB free scratch space, and
  a passing no-model/unit preflight.
- Exactly one runner holds a `flock` lock.
- The model is loaded once per process.
- Fit and certificate checkpoints are written by temp-file, `fsync`, and
  atomic rename. A restart validates and skips only complete checkpoints.
- Scratch topology, sidecar, and memmap files are per-document and are
  deleted before and after each attempt.
- A heartbeat records stage, manifest index, completed counts, process ID,
  and timestamp.
- The container's resident `supervisord` starts the runner automatically,
  restarts unexpected failures, and limits initial failed starts to three.
- The supervised command uses `flock`, process-group termination, and a
  120-second stop grace period.
- No manual monitoring is required after launch. A machine reboot or process
  failure that preserves the container filesystem resumes from the last
  atomic document checkpoint.

## 7. Failure Rules

Stop without silent replacement or resampling if any frozen hash, identity,
cohort size, CUDA requirement, token limit, finite-vector check, topology
nesting check, core validation, witness replay, checkpoint validation, or
statistical denominator check fails.

The runner may retry after an infrastructure interruption. A deterministic
validation failure is not repaired by changing data, model, batch size,
radius, precision, thresholds, or the numerical tolerance.
