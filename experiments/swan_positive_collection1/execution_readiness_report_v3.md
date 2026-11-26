# SWAN execution contract v3 audit

The independent offline audit passed. The local execution environment is ready
but remote execution is not authorized.

- Official top-level package pins matched: 16
- Frozen installed distributions: 99
- Frozen dependency files: 30
- Frozen allocation: 5 pilot + 30 main
- AWS control-plane, probe, and generation calls: 0
- Parser, S2Match, detector, and attack calls: 0

The runner binds the clean official SWAN checkout, a clean pinned
amr-metric-suite checkout plus the official SWAN patch, deterministic ordered
template sampling, deterministic S2Match RNG handling, per-request journaling,
and explicit fallback/acceptance labels.

No `budget_authorization.json`, model profile evidence, model probe, call
journal, generated slot, or generated document exists. The next gate is
explicit user approval of both maximum USD and model-call budgets. Only then
may the profile lookup and one frozen probe run; pilot generation remains
separately gated by that probe.
