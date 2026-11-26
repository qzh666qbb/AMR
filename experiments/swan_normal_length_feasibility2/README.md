# SWAN Normal-Length Feasibility Pilot 2

This is an independent 20-source feasibility experiment. It does not modify,
extend, or reinterpret the frozen 5/8 result from `swan_source_anchored1`.

The experiment separates four quantities that older runs conflated:

1. normal-length prose structure;
2. human quality;
3. slot-level SWAN injection fidelity (`S2Match >= 0.75`);
4. document-level baseline detection TPR.

Run the setup commands in order with the frozen Python environment:

```bash
.venv-swan-positive/bin/python scripts/run_swan_normal_length_feasibility2.py prepare
.venv-swan-positive/bin/python scripts/run_swan_normal_length_feasibility2.py check
.venv-swan-positive/bin/python scripts/run_swan_normal_length_feasibility2.py status
```

Paid execution remains unavailable until a rotated environment-only API key,
fresh official price evidence, and an exact immutable authorization are all
present. Never read or use `api.txt`.
