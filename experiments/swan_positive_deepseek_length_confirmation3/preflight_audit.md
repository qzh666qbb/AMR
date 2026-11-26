# Length-confirmation3 preflight audit

Audit date: 2026-09-18

## Frozen design

- Workflow: `swan_positive_deepseek_length_confirmation3`
- Source: C4 realnewslike train shard 12, rows 0--34
- Allocation: 5 pilot plus 30 main, no replacement
- Candidate gate: 7--12 lexical words, one NLTK sentence unit, terminal
  punctuation, then S2Match `>= 0.75`
- Document gate: 16 accepted slots, 100--220 words, 16 sentence units, no
  AMR leakage, two independent blind reviews
- Uncertain call: never retry; current document is an operational failure;
  later preallocated documents continue; charge full reserve
- State: remote execution unauthorized

## Independence evidence

```text
dataset_shard: realnewslike/c4-train.00012-of-00512.json.gz
rows_scanned: 35
sources: 35
pilot: 5
main: 30
unique_text_ids: 35
unique_url_ids: 35
prior_text_overlap: 0
prior_url_overlap: 0
history_artifacts: 15393
history_text_ids: 19407
history_url_ids: 1398
```

## Budget

Peak all-cache-miss prices were verified from the official DeepSeek pricing
page on 2026-09-18.

```text
pilot maximum_model_calls: 10241
pilot conservative_total_bound_usd: 14.628629
pilot authorization max_cost_usd: 18.29
main maximum_model_calls: 61440
main conservative_total_bound_usd: 87.719117
main authorization max_cost_usd: 109.65
combined maximum_model_calls: 71681
combined conservative bound: 102.347746
```

Main remains blocked until at least one pilot document passes the frozen
structural and two-reviewer quality gate.

## Verification

```text
$ PYTHONPATH=scripts python -m unittest \
    scripts.test_swan_positive_deepseek_length_confirmation3 \
    scripts.test_swan_positive_deepseek_length_confirmation2 \
    scripts.test_swan_positive_deepseek_confirmation
....................................
Ran 36 tests in 3.924s
OK
```

The tests verify that an uncertain call cannot be retransmitted, its full
reserve is charged, a new call ID can proceed, and an uncertain first
document does not prevent the next fixed source from running. The old
length-confirmation2 stop-on-uncertainty behavior remains unchanged.

```text
deepseek_calls: 0
generation_attempts: 0
pilot_authorized: false
main_authorized: false
credential file mode: -rw-------
```

`check` reproduced all frozen source, protocol, runner, SWAN, parser,
tokenizer, GloVe, S2Match, and NLTK hashes without mismatch.
