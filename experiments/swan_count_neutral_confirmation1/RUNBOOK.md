# Terminal runbook

Run from `/Users/bytedance/AMR` after the DeepSeek main quality decision is
frozen. This runner never reads an API key.

## Prepare

```bash
source .venv-swan-positive/bin/activate
python scripts/run_swan_count_neutral_confirmation.py prepare-pairs
python scripts/run_swan_count_neutral_confirmation.py prepare-controls
python scripts/run_swan_count_neutral_confirmation.py check
python scripts/run_swan_count_neutral_confirmation.py status
```

`prepare-pairs` is local. `prepare-controls` downloads pinned public C4 shard
10 once; neither stage loads the AMR parser or runs S2Match.

Stop if the construction gate reports zero positive pairs. Do not relax the
boundary rule on this cohort.

## Detect calibration controls

Detection is local and checkpointed. Choose a chunk size suitable for the
machine:

```bash
python scripts/run_swan_count_neutral_confirmation.py detect \
  --cohort human_calibration --offset 0 --limit 25 --device cpu
```

Repeat with offsets `25, 50, ..., 225`, then freeze the common threshold:

```bash
python scripts/run_swan_count_neutral_confirmation.py calibrate
```

Calibration refuses to run until all 250 records are complete.

## Detect positive and independent test cohorts

```bash
python scripts/run_swan_count_neutral_confirmation.py detect \
  --cohort positive --offset 0 --limit 30 --device cpu
```

The positive command processes only constructed quality-qualified records, so
the actual count may be below 30.

```bash
python scripts/run_swan_count_neutral_confirmation.py detect \
  --cohort human_test --offset 0 --limit 25 --device cpu
```

Repeat test offsets `25, 50, ..., 225`, then freeze confirmatory results:

```bash
python scripts/run_swan_count_neutral_confirmation.py test
```

## Mechanism

Run the graph decomposition only after `test` is frozen:

```bash
python scripts/run_swan_count_neutral_confirmation.py mechanism \
  --offset 0 --limit 5
```

Advance offsets in chunks until all constructed positive pairs are complete,
then run:

```bash
python scripts/run_swan_count_neutral_confirmation.py summarize
python scripts/run_swan_count_neutral_confirmation.py status
```

Every stage is resumable through immutable per-record JSON checkpoints. A
frozen parser failure is part of the denominator and is not silently retried.
