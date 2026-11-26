# SWAN length-gate tradeoff diagnostic

Status: retrospective specification with documented implementation amendments

Date: 2026-09-18

## Scope

This is a retrospective, offline mechanism diagnostic over the 606 immutable
generation-attempt traces from
`swan_positive_deepseek_length_confirmation2`. It does not continue that
pilot, alter its decisions, or create confirmation data.

Of those traces, 605 are complete candidate records with parsed template AMRs.
The final trace is the already documented uncertain transport call and has no
response or candidate AMR. It is retained as a censored trace but cannot be
scored.

The diagnostic asks:

1. How many candidates rejected before S2Match would have reached the frozen
   0.75 S2Match threshold?
2. Across observed candidates, how do lexical length, AMR graph size,
   S2Match precision, recall, and F1 vary together?
3. Do the 359 previously evaluated candidates reproduce exactly under the
   original per-attempt score seeds?

Because every candidate was generated under the same length-controlled
prompt, this diagnostic cannot identify a causal prompt effect or isolate
model capability. It can quantify the direct filtering effect of the
candidate gate and descriptive associations in this realized adaptive sample.

## Frozen inputs

- All JSON files under
  `experiments/swan_positive_deepseek_length_confirmation2/generation_attempts/`
- The length-confirmation2 manifest and source manifest
- The exact SWAN S2Match runtime built from amr-metric-suite commit
  `711a231d3600139662fe048460e10d773ff8e214`
- `vectors/glove.6B.100d.txt`
- The deterministic score-seed and random-state wrapper in
  `scripts/run_swan_positive_collection.py`

No generated text, parsed AMR, gate decision, target template, or historical
score may be edited.

## Computation

Every one of the 605 candidate template AMRs is scored against its recorded
target template,
including candidates whose saved `score` is the gate-rejection sentinel
`0.0`.

The argument order and parameters are:

```text
compute_s2match_from_strings(
    candidate_template_amr,
    target_template,
    similarity_function="cosine",
    cutoff=0.5,
    diffsense=0.5,
    mwp="split",
    do_not_mark_quotes=False,
    verbose=False,
)
```

Each attempt uses
`score_seed(allocation_id, slot, attempt)`. GloVe vectors may be loaded once
and reused read-only; this does not change matching inputs or parameters.

The run is valid only if all 359 historical S2Match F1 values reproduce
within absolute tolerance `1e-12`, their stored seeds agree with the derived
seeds, and their acceptance decisions reconstruct at threshold 0.75.

## Frozen summaries

The analysis reports:

- all 605 candidate-level precision, recall, F1, graph sizes, gate components,
  length class, template identity, allocation, slot, and attempt position;
- the one uncertain trace as censored input inventory, never as a candidate or
  zero score;
- groups `<7`, `7-12`, and `>12` lexical words;
- candidate-gate pass versus fail;
- each exact lexical word count;
- each allocation/slot and each sampled template;
- counterfactual threshold passes among gate-rejected candidates;
- descriptive Spearman correlations among word count, graph size, precision,
  recall, and F1;
- within-template median contrasts where both `7-12` and `>12` candidates
  exist.

The primary gate quantity is the count and proportion of gate-rejected
candidates with recomputed F1 at least 0.75. Precision/recall patterns are
mechanism diagnostics, not independent hypothesis tests. Attempts are
clustered and adaptively stopped, so no IID p-values or model-wide success
rates are reported.

## Resource boundary

The diagnostic defines exactly 605 unique candidate-score observations.
Deterministic implementation and integrity reruns may recompute those same
observations and are not treated as additional samples. It permits zero model,
generation, neural-parser, detector, attack, or network calls.
`swan_positive_deepseek_length_confirmation3` remains unauthorized and is
not executed.

## Amendment log

The initial specification was written before rescoring and incorrectly called
all 606 attempt traces candidates. Input validation stopped before loading the
matcher or scoring any AMR. Inspection established that one trace is the
already documented uncertain transport call without a response, leaving 605
scoreable candidates. The protocol and implementation were corrected to
retain that trace as censored.

After the first complete deterministic rescore, a slot-prefix summary was
added to prevent the four gate-rejected threshold passes from being
misinterpreted as four independent recoverable slots. This supplementary
summary is explicitly retrospective. The preregistered primary
candidate-level count, S2Match inputs, seeds, threshold, groups, and
interpretation boundary were not changed. Deterministic implementation reruns
used the same 605 immutable inputs; they are reproducibility checks, not new
observations.
