# Independent DeepSeek SWAN Positive Confirmation: Pilot Terminal Report

## Decision

The preregistered five-document pilot is terminal and failed its continuation
gate. Main generation is not authorized and must not run.

This is a generation-feasibility result for the non-equivalent
`deepseek-flash` backend. It is not a detector, attack, TPR, or ASR result.

## Frozen design

- Sources: C4 realnewslike train shard 9, rows 0--4.
- Required per document: 16/16 accepted slots at S2Match >= 0.75.
- Slot budget: at most 128 candidates, with no fallback acceptance.
- Structural gate: 100--220 words, exactly 16 sentence units, one sentence
  per slot, and no AMR leakage.
- Continuation gate: at least one of five documents must pass injection,
  structure, and two independent blind reviews.

No prompt, model, source, retry budget, threshold, or structural rule changed
after results were observed.

## Results

| Source | Attempts | Accepted slots | Maximum S2Match | Terminal result |
|---|---:|---:|---:|---|
| `dsconf-pilot-000` | 128 | 0/16 | 0.722222 | Failed at slot 0 |
| `dsconf-pilot-001` | 290 | 16/16 | 1.000000 | Injection complete; structural failure |
| `dsconf-pilot-002` | 128 | 0/16 | 0.734694 | Failed at slot 0 |
| `dsconf-pilot-003` | 131 | 1/16 | 0.857143 | Failed at slot 1 |
| `dsconf-pilot-004` | 227 | 1/16 | 0.758621 | Failed at slot 1 |

The sole injection-complete document had 69 words and 16 sentence units. It
passed the sentence-count, one-sentence-per-slot, and AMR-leakage checks, but
failed the frozen 100--220 word gate. Therefore:

- injection complete: 1/5;
- structural pass: 0/5;
- blind-review eligible: 0/5;
- continuation-gate pass: 0/5.

The exported blind packet contains zero documents. Reviewer templates remain
empty and no reviewer identities or judgments were fabricated. A quality
decision was not frozen because there was nothing eligible to review; the
main gate is already necessarily false at the structural stage.

## Execution audit

- DeepSeek journal entries: 905, all `complete`.
- Calls by purpose: 1 model probe and 904 generation calls.
- Prompt tokens: 421,527.
- Completion tokens: 15,840.
- Conservative peak-price cost: $0.1454661.
- Authorized ceiling: $17.49 and 10,241 calls.
- Main calls: 0.
- Uncertain calls: 0.
- Credential-shaped JSON strings in experiment artifacts: 0.

The repeated `gid=x ... is not a new concept` and duplicate-triple console
messages were AMR/S2Match diagnostics. They did not interrupt execution or
alter acceptance decisions.

## Artifact hashes

- `manifest.json`: `e4a15f77db2f1af3134d14402e936bb4a3fe2e8b02bc2128fa944ab75af48cda`
- `budget_estimate.json`: `0134b2d2f3cc3db89ee9780b70dcec9b94f50c3b68a1f2ff4537f2768db9abdc`
- `pilot_authorization.json`: `cb1dd41ecd4110e46b1df0b5fac5562b2a7c23d1e0f7022256b068722edc5542`
- `summary.json`: `bcd9463a583beaa98ad9fd7d2fecc80ea46224eeb1710dee08c71b7e7f3d0a4b`
- `quality/pilot/blind_packet.json`: `a48f48fc65913662340aabdc52a7194cc8d1f40090672641d74887daf6cf4d0c`

## Consequence

The preregistered main and downstream normal-length count-neutral A/B
confirmation do not start. Changing the prompt, length gate, S2Match
threshold, or trial budget on these observed sources would be post-hoc
tuning. Any future attempt must be a separately named experiment with a new
historical snapshot and wholly unseen sources.
