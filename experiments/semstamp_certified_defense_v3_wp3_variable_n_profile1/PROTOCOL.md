# SemStamp Certified Defense v3 Variable-N Profile Protocol

Date: 2026-10-08  
Stage: `semstamp_certified_defense_v3_wp3_variable_n_profile1`

## 1. Purpose and authorization

This stage profiles the exact score-blind workload required before a new WP4.
The user has authorized continuous execution through WP4 and WP5, but this
profile itself does not compute detector scores, regions, thresholds, or
certificates. A new WP4 may start only if this stage retains all 3,000 rows and
its conservative two-replay upper bound is at most 72 GPU-hours.

The v2 terminal
`WP4_RESOURCE_PREFLIGHT_READINESS_STOP_CORE_CAP` remains immutable. No v2
prefix, fixed-N substitution, sample deletion, or reduced radius is admissible.

## 2. Frozen denominator and renderer

- Denominator: 3 cohorts x 1,000 rows in the frozen v17/v2 plan.
- Renderer: v2 refined NLTK-boundary atom renderer.
- Required retained risks: all 42 refinement rows and all 59 zero-byte gaps.
- Radii: requested `b in {0,1,2,3}` with the already-frozen effective-radius
  rule `min(b, original_edge_count)`.
- Native SemStamp unit limit: 512 MPNet tokens, including special tokens.
- Tokenizer batches are exactly 64. Feature content may not cross or change
  semantic batches.

Every rebuilt document must match the frozen raw SHA, units, atom count,
boundaries, topology SHA, gap-table SHA, and byte-reconstruction SHA.

## 3. Complete variable-N topology

For original edge count `m0`, atom count `n`, and effective radius `b`, solve
every legal final edge layer

```text
target_m = max(1, m0-b) ... min(n-1, m0+b)
```

using the compiled v3 core. For each row and radius:

1. dump the all-allowed queried spans for every `target_m`;
2. union spans across all target layers;
3. require each layer to have at most 200,000,000 pair scores;
4. require each radius union to have at most 2,000,000 spans;
5. prove every lower-radius union is a subset of the maximum-radius union.

The core option `--allow-unused-feature-records` only permits a radius-union
sidecar to be reused by one target layer. Default exact-sidecar validation
remains fail-closed. Existing exact-sidecar outputs must remain byte-identical.

## 4. Native legality and exact-text reuse

Only the maximum-radius union is rendered and tokenized. Each span uses the
complete UTF-8 bytes returned by `render_unit_bytes(start,end)`.

Reuse is allowed only after:

1. SHA256 bucketing of the complete UTF-8 bytes; and
2. exact byte equality inside the bucket.

Any SHA collision bucket is a protocol failure. The runner records both the
deduplicated feature-text count and deduplicated legal input-token count.
Lower radii inherit legality only by exact span-code subset mapping.

For each distinct effective radius, write one mode-5 sidecar containing the
full radius union and native allowed flags. Every target layer is rerun with
that sidecar. Pair and queried-span counts from these native-pruned compiled
calls are the profile's actual core counts.

## 5. Runtime projection

Feature, sidecar, and pair rates use the maximum rate among adjacent frozen v6
provider profiles. Those profiles were measured with canonical batch 64.
The failed batch-128 throughput result is never used.

Let totals over all 3,000 rows be:

- `F`: adjacent-profile feature rate times exact-text-deduplicated legal input
  tokens;
- `S_rate`: adjacent-profile sidecar rate times distinct-radius union spans;
- `S_measured`: measured union-sidecar construction time;
- `C_measured`: measured native-pruned compiled-core time;
- `C_rate`: adjacent-profile pair rate times native-pruned pair counts;
- `T`: measured all-layer topology time;
- `L`: maximum inherited model-load time.

The two independently reported replay projections are:

```text
A = L + 2 * (F + max(S_rate, S_measured) + C_measured + T)
B = L + 2 * (F + S_rate + C_rate + T)
```

The frozen upper bound is `max(A,B)`. The gate is
`max(A,B) / 3600 <= 72`. Including `T` is deliberately conservative even
though a production certificate replay can avoid a separate topology pass.

## 6. Resource and execution gates

- exactly 3,000 rows, balanced 1,000/1,000/1,000;
- all 42 refinement rows and 59 zero-byte gaps retained;
- every target layer pair count <= 200,000,000;
- every radius union span count <= 2,000,000;
- every sidecar <= 50 GiB;
- worker and child peak RSS <= 16 GiB;
- exact-text SHA collision buckets = 0;
- RTX 3090 hardware identity exact;
- no score, threshold, region, certificate, generation, or network-provider
  computation;
- conservative two-replay upper bound <= 72 GPU-hours.

Run with six spawned workers. Results are emitted in plan-index order and
checkpointed after every completed row. A failure preserves the exact prefix;
resume may continue only that prefix under the same protocol, runner, core,
inputs, and selected indices.

## 7. Smoke and terminal rules

Before the full run:

1. run plan index 800 twice in separate output directories;
2. require all deterministic row fields to match after excluding timing/RSS;
3. run a small multi-cohort subset;
4. then start the complete 3,000-row profile.

If all full gates pass, terminal status is
`V3_VARIABLE_N_PROFILE_GO_FOR_NEW_WP4` and the agent immediately freezes and
executes the new score-blind WP4. Otherwise terminal status is
`V3_VARIABLE_N_PROFILE_READINESS_STOP`; WP5 remains forbidden.

