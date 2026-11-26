# SWAN positive collection pre-execution report

## Status

The independent offline audit passed all saved-evidence checks. Local
preparation is complete, but paid remote execution is not authorized.

## Frozen allocation

- Prior identity artifacts: 13732
- Prior normalized text identities: 18346
- Prior URL identities: 1293
- C4 rows screened: 35
- Pilot sources: 5
- Main sources: 30
- Final selected locator: `realnewslike/c4-train.00008-of-00512.json.gz:34`
- Frozen runtime dependency files: 54

The audit replayed every saved screening row in shard/row order and recovered
the exact first 35 eligible identities. The first five are pilot-only and the
next 30 are main-only. Replacement remains forbidden.

## Resource boundary

The only permitted remote operation was public C4 source retrieval
(1 HTTP request). Paid API calls,
model probes, generation, parser, S2Match, detector, and attack calls are all
zero.

No `model_probe.json`, generation trace, baseline, quality label, detection
result, or attack artifact exists. The next valid transition requires explicit
paid-budget authorization followed by one model-identity probe. This report
contains no watermarked-document, detector, attack, or ASR result.
