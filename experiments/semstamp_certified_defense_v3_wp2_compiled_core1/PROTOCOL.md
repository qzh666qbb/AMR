# SemStamp Certified Defense v3 - Compiled Variable-N Core Protocol

Version: v1.0
Date: 2026-10-08
Stage: v3 WP2 compiled-core correctness and maximum-scale validation
Status: Frozen before formal correctness, Linux execution, or maximum-scale
measurement

## 1. Purpose

This independent v3 line addresses the two engineering failures that stopped
v2 WP4:

1. the prior compiled resource core solved fixed-`N` relocation only;
2. its factorized score cap was `50,000,000` unique pair scores.

The v3 core must solve each admissible final edge count exactly, aggregate all
final edge counts with the exact SemStamp statistic, and validate a
`200,000,000` factorized-pair ceiling. This protocol does not modify or erase
the v2 terminal
`WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP`.

## 2. Frozen Solver Contract

For original boundaries $B_0$, original edge count $m_0$, target edge count
$m$, and radius $b \le 3$, the compiled target solver covers exactly:

$$
\mathcal U_{b,m}(B_0)=
\{B: |B|=m,\ \max(|B\setminus B_0|,|B_0\setminus B|)\le b\}.
$$

The public variable-`N` result covers:

$$
\mathcal U_b(B_0)=
\bigcup_{m=\max(1,m_0-b)}^{\min(n-1,m_0+b)}
\mathcal U_{b,m}(B_0).
$$

For SemStamp hit count $H(B)$ and edge count $m$, candidates are compared
without floating-point ordering using:

$$
D(H,m)=\frac{4H-m}{\sqrt{3m}}.
$$

Exact ties use the frozen order:

```text
(operation_cost, insertions, deletions, edge_count, boundaries)
```

where `operation_cost=max(insertions,deletions)`. Within one target edge
count this reduces to insertion count and lexicographic boundary order.

The core input header is:

```text
token_count original_m target_m radius score_mode span_mode
normalization bias threshold
```

followed by the original boundaries and the mode-specific payload. A target
outside the radius-induced edge-count range must fail closed.

## 3. Formal Correctness Matrix

The same frozen source is compiled with:

```text
c++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Werror
```

Formal correctness must include:

| Family | Count | Required comparison |
|---|---:|---|
| deterministic systematic target problems | 5,000 | independent combinations oracle |
| seeded random legality target problems | 2,000 | independent combinations oracle, including empty fail-closed cases |
| seeded fixed-`N` reductions | 1,000 | byte-exact result equality with frozen v6 core |
| seeded SemStamp mode-5 variable problems | 200 | every admissible target plus exact cross-`m` aggregation against the Python variable-`N` oracle |

The systematic and random target checks compare clean score, target minimum,
threat-set size, insertion histogram, and canonical witness. The fixed-`N`
checks compare all 12 output fields. Mode 5 additionally compares the
cross-`m` exact score, global witness, operation histogram, and total
threat-set denominator.

Each platform runs two complete formal replays. On a platform, the canonical
observation-stream SHA256 must be byte-identical across replays. The required
platforms are local macOS and remote Linux x86-64.

No model, CUDA, network provider, detector document score, threshold fit,
certificate cohort, or generation is permitted during correctness.

## 4. Frozen Maximum-Scale Identity

Maximum-scale validation uses the unchanged v2 refined topology at
`plan_index=800`:

- raw text SHA256:
  `bcd44daf7325ffafccb45f6cb6d3d5dcc91012724800d65980054a175d588d68`;
- atom count: `5,554`;
- original unit count: `174`;
- original edge count: `173`;
- radius: `3`;
- target edge counts: `170,171,172,173,174,175,176`.

The runner first executes score-blind all-allowed topology for all seven
target counts. It then selects the row with the largest pair count satisfying:

```text
83,540,900 < unique_pair_scores <= 200,000,000
```

Ties select the smaller target edge count. Failure to find such a row is a
maximum-scale Stop. This selection rule is frozen before any v3 scale output
is observed.

For the selected target, the core must:

1. dump the exact queried span set as a synthetic mode-5 sidecar;
2. complete two fresh mode-5 replays;
3. produce byte-identical stdout across replays;
4. preserve all topology/count fields between dump and mode-5 runs;
5. remain at or below `2,000,000` span records and `200,000,000` pair scores;
6. keep peak resident memory at or below `16 GiB`;
7. finish each replay within `3,600` seconds.

The synthetic relation and regions are deterministic test features. They do
not read detector scores and do not produce a cohort certificate.

## 5. Platform and Integrity Gates

Mandatory gates:

1. source and runner SHA256 are bound before execution;
2. macOS and Linux compile with the frozen flags;
3. all formal correctness counts pass twice on both platforms;
4. fixed-`N` target output remains identical to v6;
5. maximum scale is strictly above the historical `83,540,900` pair count;
6. mode-5 maximum scale passes the frozen cap, memory, runtime, and replay
   gates;
7. Linux result and local independent audit agree;
8. all public artifacts contain hashes and structural counts only, never raw
   cohort text.

Passing this protocol permits a separate v3 WP4 resource preflight design. It
does not authorize WP5 unless the later full two-replay projection is also at
or below `72 GPU-hours`.

## 6. Required Outputs

```text
CONTRACT.json
CORRECTNESS_MACOS_REPLAY0.json
CORRECTNESS_MACOS_REPLAY1.json
CORRECTNESS_LINUX_REPLAY0.json
CORRECTNESS_LINUX_REPLAY1.json
MAXIMUM_SCALE_LINUX_REPLAY0.json
MAXIMUM_SCALE_LINUX_REPLAY1.json
AUDIT.json
CONCLUSION.md
SHA256SUMS
```

Machine-readable outputs use canonical JSON and mode `0600`.
