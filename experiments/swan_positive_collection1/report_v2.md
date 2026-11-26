# SWAN positive collection provenance correction

## Status

The v2 offline audit passed. The 35-source allocation remains frozen and
valid, but execution is neither ready nor authorized.

## Corrected provenance

- Official commit: `2ca0c2071c8d0c6bb3739b2b2bcfb34cfe63eb2a`
- Official tree: `2195cce5bb83eb2c965c8753f00e899324c8d0eb`
- Official tracked files: 36
- Legacy vendor mismatches: 5
- Frozen allocation: 5 pilot + 30 main

The old `runtime.json`, `pre_execution_manifest.json`, and `audit.json` are
preserved but superseded for execution provenance. They hashed a local vendor
with five files that differ from the official commit. Source allocation is
unchanged because `utils/text_utils.py`, the only upstream code used for
prompt allocation, is byte-identical.

## Readiness blockers

Official requirement mismatches: datasets, scikit-learn, boto3, matplotlib, pandas, tqdm.

The official path also has these unresolved protocol/implementation gaps:

- `template_rng_unseeded`
- `per_attempt_trace_unavailable`
- `acceptance_state_not_persisted`
- `claude_4_5_top_p_omitted`

The clean official checkout has no installed S2Match runtime, the parser model
is not wired to amrlib's default `model_stog` path, and frozen GloVe/NLTK
environment bindings are absent. Installing one missing package would not make
the protocol execution-ready.

## Resource boundary

The prior public C4 retrieval count is 1. Paid API, model probe, generation,
parser, S2Match, detector, and attack counts remain 0. No downstream result is
reported. Execution stays blocked pending a frozen protocol correction,
dependency completion, explicit paid-budget authorization, and a returned
model identity probe.
