# SemStamp Certified Defense v2 - WP4 Corrective Core-Cap Protocol

Version: v1.0
Date: 2026-10-08
Stage: WP4 corrective score-blind lower-bound audit
Status: Frozen for execution

## 1. Purpose

The first authorized WP4 execution is invalid because its runner enumerates
only fixed-`N` relocation topology, while the frozen v2 threat model requires
variable-`N` insertion, deletion, and relocation. The invalid run stopped
after an exact 83-row prefix and may not resume.

This correction decides whether a valid variable-`N` WP4 can pass the frozen
50,000,000-pair core gate. It does not load SBERT, initialize CUDA, compute
regions, hits, detector scores, thresholds, certificates, or generation.

## 2. Lower-Bound Argument

For original boundary set $B_0$ and radius $b$:

$$
\mathcal U_b^{\mathrm{fixed}} =
\{B\in\mathcal U_b^{\mathrm{variable}}: |B|=|B_0|\}
\subseteq \mathcal U_b^{\mathrm{variable}}.
$$

Therefore the complete variable-`N` exact calculation must cover the
fixed-`N` relocation branch. If the all-allowed query topology of that branch
alone exceeds the frozen core cap, the variable-`N` workload cannot pass WP4.

## 3. Frozen Identity

The sole decisive identity is frozen calibration row `plan_index=800`:

- raw text SHA256:
  `bcd44daf7325ffafccb45f6cb6d3d5dcc91012724800d65980054a175d588d68`;
- refined atom count: `5,554`;
- original unit count: `174`;
- original edge count: `173`;
- refinement count: `0`;
- zero-byte gap count: `0`;
- radius: `3`.

The corrective runner must obtain atom count and original boundaries from the
v2 WP3 P0 renderer evidence, not from the historical result. It must verify
that the same identity and structural counts appear in the historical v18
workload row before using that row as a consistency check.

## 4. Fresh Execution

The runner invokes the frozen Linux v6 factorized core exactly once in
all-allowed synthetic topology mode:

```text
token_count=5554
original_edge_count=173
radius=3
score_mode=3
span_mode=1
```

No raw text or tokenizer is needed. The fresh core output must be parsed
independently and compared with the historical v18 all-allowed span and pair
counts.

## 5. Gates

All checks below are mandatory:

1. v2 WP1 states `max(insertions,deletions) <= b`;
2. v2 WP2 Algorithm Go remains exact and score-blind;
3. the first WP4 execution is bound to the 83-row invalidation record;
4. the decisive v2 identity has unchanged atom count, unit count, edge count,
   refinement count, and zero-byte-gap count;
5. the fresh core run succeeds and reproduces the historical all-allowed
   topology counts;
6. no model, CUDA, score, threshold, certificate, generation, or WP5 call
   occurs;
7. public output contains no raw text.

The frozen core gate remains `50,000,000` pairs and may not be raised here.
If the fresh fixed-`N` subset count exceeds it, the only valid terminal is:

```text
WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP
```

That terminal prohibits WP5 baseline certificate execution under the current
core and resource contract. It does not make a robustness claim about
SemStamp.

## 6. Outputs

The execution creates:

```text
CORRECTION_EXECUTION_AUTHORIZATION.json
CORRECTIVE_RESULT.json
CORRECTIVE_AUDIT.json
CONCLUSION.md
SHA256SUMS
```

All machine-readable outputs are canonical JSON with mode `0600`.
