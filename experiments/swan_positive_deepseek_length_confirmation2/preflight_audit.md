# Length-confirmation2 preflight audit

Audit time: 2026-09-18

## Frozen design

- Workflow: `swan_positive_deepseek_length_confirmation2`
- Source: C4 realnewslike train shard 11, rows 0--34
- Allocation: 5 pilot plus 30 main, no replacement
- Candidate gate: 7--12 lexical words, exactly one NLTK sentence unit,
  terminal punctuation, then S2Match `>= 0.75`
- Document gate: 16 accepted slots, 100--220 words, exactly 16 sentence
  units, no AMR leakage, two independent blind reviews
- Model: `deepseek-flash`, thinking disabled
- State: remote execution unauthorized

## Source-independence evidence

The complete pre-allocation history scan covered 14,774 identity-bearing
artifacts, 19,017 normalized text identities, and 1,363 URL identities.

```text
dataset_shard: realnewslike/c4-train.00011-of-00512.json.gz
rows_scanned: 35
sources: 35
pilot: 5
main: 30
unique_text_ids: 35
unique_url_ids: 35
prior_text_overlap: 0
prior_url_overlap: 0
```

## Budget evidence

The estimate uses peak all-cache-miss pricing verified from the official
DeepSeek pricing page on 2026-09-18.

```text
pilot maximum_model_calls: 10241
pilot conservative_total_bound_usd: 14.551215
pilot authorization max_cost_usd: 18.19
main maximum_model_calls: 61440
main conservative_total_bound_usd: 87.438950
main authorization max_cost_usd: 109.30
combined maximum_model_calls: 71681
combined conservative bound: 101.990165
```

Main is not authorized by a pilot authorization and remains blocked until at
least one pilot document passes the frozen structural and dual-review gate.

## Test and state evidence

```text
$ PYTHONPATH=scripts python -m unittest \
    scripts.test_swan_positive_deepseek_length_confirmation2 \
    scripts.test_swan_positive_deepseek_confirmation
.....................
Ran 21 tests in 3.471s
OK
```

The new tests include an instrumented official rejection-loop check showing
that a six-word candidate is rejected without calling S2Match even when the
mock matcher would return `1.0`. A valid seven-word single sentence reaches
the matcher and can be accepted.

```text
deepseek_calls: 0
generation_attempts: 0
pilot_authorized: false
main_authorized: false
credential file mode: -rw-------
```

`check` reproduced the frozen manifest, budget, source manifest, protocol,
runner, SWAN wrapper, official code, model, tokenizer, GloVe, S2Match, and
NLTK dependency hashes without mismatch. The closed shard-9 pilot runner
also passed its own frozen `check`.
