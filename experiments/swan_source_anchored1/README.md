# swan_source_anchored1

Status: preregistered implementation; no paid call authorized or made.

This is a new experiment, not a continuation of
`swan_count_neutral_final1`. It addresses that pilot's document-quality
failure by grounding each of ten generated sentences in a different sentence
from one unseen RealNews-like source window. It does not reopen, inspect, or
reuse final1 sealed sources.

## Frozen route

- Dataset: `allenai/c4`, `realnewslike`, revision
  `1588ec454efa1a09f29cd18ddd04fe05fc8653a2`.
- Source scan: RealNews-like validation rows for positives and a disjoint
  high-offset train locator range for deferred human controls, all bound to
  the revision-pinned Hugging Face dataset server.
- Cohorts: 8 pilot, 500 main, 4,000 calibration, and 4,000 test.
- Window: first contiguous ten-sentence window whose sentences each contain
  8--35 words and whose total contains 100--220 words.
- Generation: exactly ten slots, one source anchor per slot, ten deterministically
  sampled Bank50 templates, and three candidates per template.
- Selection: first candidate passing both the frozen surface screen and
  `S2Match >= 0.75`; otherwise the highest-S2Match surface-qualified candidate,
  with earliest attempt breaking ties.
- Quality: two different independent human reviewers. Model-generated labels
  cannot satisfy this gate.

The unchanged Bank50, official SWAN prompt builder, local AMR parser, S2Match
runtime, boundary transform, quality rubric, and downstream analysis routines
are hash-bound by the execution manifest.

## Commands

Use `.venv-swan-positive/bin/python`. Run `prepare`, `check`, and `status`
sequentially in the same terminal:

```bash
.venv-swan-positive/bin/python scripts/run_swan_source_anchored1.py prepare
.venv-swan-positive/bin/python scripts/run_swan_source_anchored1.py check
.venv-swan-positive/bin/python scripts/run_swan_source_anchored1.py status
```

`prepare` performs source allocation and environment hashing but no model,
parser, S2Match, or detector call. Paid pilot execution additionally requires
a separately created authorization file, a current official price check, a
rotated `DEEPSEEK_API_KEY` supplied through the environment, and an explicit
per-command call cap. No code reads `api.txt`.

After pilot generation, the order is:

1. export baseline review packets;
2. obtain and freeze two independent human reviews;
3. construct frozen C1--C4 transforms;
4. export and freeze pair reviews;
5. recompute the pilot gate;
6. authorize main only if the evidence-derived pilot gate passes.

See `protocol.md`, `quality_protocol.md`, `analysis_plan.md`, and
`STOP_RULES.md` for the binding rules.
