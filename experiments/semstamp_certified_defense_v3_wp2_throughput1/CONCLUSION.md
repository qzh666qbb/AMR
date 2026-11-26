# SemStamp Certified Defense v3 WP2 Throughput Conclusion

Date: 2026-10-08  
Terminal status: **`THROUGHPUT_STOP_BATCH_DEPENDENT_REGION`**

## Decision

The fixed batch sweep completed, but the selected batch failed the mandatory
long-workload semantic-equivalence gate. Increasing SemStamp batch size is not
an admissible throughput optimization for the certified pipeline.

This Stop does not rewrite the v2 WP4 Stop or the v3 compiled-core Go. It
means all subsequent score-blind profiling must use canonical batch 64 and
must not claim the measured probe speedup.

## Probe Results

All four `nearest_300` candidates passed identity, topology, replay, reference
region, VRAM, and RSS gates.

| batch | two-replay feature seconds | seconds/input token | peak CUDA reserved |
|---:|---:|---:|---:|
| 64 | 36.2958 | 0.0000408991 | 1,220,542,464 B |
| 128 | 35.1250 | 0.0000395798 | 1,904,214,016 B |
| 256 | 34.9641 | 0.0000393985 | 3,282,042,880 B |
| 512 | 35.0422 | 0.0000394865 | 5,425,332,224 B |

All probe region arrays had SHA256
`218d1ed9f5683e0053953a3d429f57c0cf4d282e78775a326ddd3808871684dc`.
All query sequences had SHA256
`756c7a4dab2dc068a15b82302aafea21ea3affe83e7df7a2e9b8a5c7c8a0f41f`.

The minimum observed rate was batch 256. Under the frozen 0.5% tie rule,
batch 128 was selected because its rate was within 0.5% of that minimum.
Its probe speedup over batch 64 was `1.0333335399x`.

## Maximum Confirmation Failure

Batch 128 then completed two full `maximum_remaining` replays:

- `239,534` deduplicated feature texts;
- `13,781,770` input tokens;
- replay times `263.8007s` and `265.0551s`;
- total feature time `528.8557s`;
- peak CUDA reserved `2,569,011,200` bytes;
- peak process RSS `3,781,566,464` bytes.

The two new replays were exactly deterministic with region SHA256:

```text
00d3ebbf5328b576913b5d584df6722c4beeb2a5a0e28d8842e62bf015a8552a
```

They differed from the frozen canonical batch-64 region SHA256:

```text
704a4724b48f6d49faaad8e21592524568c619c85cda93abaf2b5f32f5518f43
```

All topology, identity, resource, and replay-stability gates passed. The only
failed candidate gate was `reference_region_sha256_exact`. This is a scorer
input change, not timing noise, and therefore invalidates the optimization.

## Corrective Audit

The original sweep summary omitted the failed confirmation's feature seconds
because it only copied timing from passing child summaries. The independent
auditor preserved the original artifact and corrected accounting to:

| component | feature seconds |
|---|---:|
| four probe candidates | 141.4271 |
| failed maximum confirmation | 528.8557 |
| corrected total | 670.2828 |

The corrected total remains below the frozen 3,600-second measurement budget,
so the omission does not change the semantic Stop.

Independent model-free audit:

- local: `20/20` checks Pass;
- remote: `20/20` checks Pass;
- both audit artifacts SHA256:
  `efbe45c4a47ba541cdbd4fe2e4ecaf406070a3bf95e7adc0372ed64da3eae7fd`.

Detector score, threshold, certificate, generation, and network provider call
counts remained zero.

## Next Authorized Stage

Proceed with a score-blind variable-`N` topology/runtime profile over the
complete 3,000-row denominator using canonical batch 64 rates only. That
profile must:

1. sum all legal target-edge layers for each radius;
2. union span features across target-edge layers within each document/radius;
3. retain all rows and radii `0..3`;
4. use the compiled v3 core for actual topology/core timing;
5. recompute the full two-replay upper bound;
6. start a new WP4 only if the bound is at most 72 GPU-hours.

No WP5 certificate is authorized by this throughput result.
