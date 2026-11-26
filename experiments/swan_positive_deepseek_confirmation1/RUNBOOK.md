# Terminal runbook

Run all commands from `/Users/bytedance/AMR`. The preparation and check stages
do not read the credential and do not call DeepSeek.

## 1. Freeze sources, manifest, budget, and templates

```bash
source .venv-swan-positive/bin/activate
python scripts/run_swan_positive_deepseek_confirmation.py prepare
python scripts/run_swan_positive_deepseek_confirmation.py check
python scripts/run_swan_positive_deepseek_confirmation.py status
```

`prepare` downloads the pinned public C4 shard once. Stop and inspect
`budget_estimate.json`, `manifest.json`, and
`pilot_authorization_template.json`.

## 2. Protect and authorize the pilot

Use a rotated DeepSeek key where possible. The key file must contain exactly
one nonempty line beginning with `sk-`.

```bash
chmod 600 /absolute/path/to/deepseek-key.txt
python scripts/run_swan_positive_deepseek_confirmation.py authorize \
  --phase pilot \
  --credential-rotated \
  --statement "I authorize only the frozen pilot within its recorded call and USD caps."
```

If the known credential has deliberately not been rotated, replace
`--credential-rotated` with `--acknowledge-credential-risk`. The artifact will
record that fact rather than claiming rotation.

## 3. Run the pilot

One command may consume the full authorized pilot ceiling. Execution is
journaled and resumable:

```bash
python scripts/run_swan_positive_deepseek_confirmation.py run \
  --phase pilot \
  --key-file /absolute/path/to/deepseek-key.txt \
  --max-new-calls 10241
python scripts/run_swan_positive_deepseek_confirmation.py status
```

For smaller checkpoints, use `--max-new-calls 129` for the first invocation
(one probe plus one full worst-case slot) and `--max-new-calls 128` for later
invocations. Re-run until all five pilot documents are terminal. Do not edit
or delete an `in_flight` or `failed_or_uncertain` journal; inspect it and stop.

## 4. Freeze blind pilot quality

```bash
python scripts/run_swan_positive_deepseek_confirmation.py export-quality \
  --phase pilot
```

Two different people independently complete `quality/pilot/reviewer-a.json`
and `quality/pilot/reviewer-b.json`. They must not inspect detector output.
Then run:

```bash
python scripts/run_swan_positive_deepseek_confirmation.py finalize-quality \
  --phase pilot
python scripts/run_swan_positive_deepseek_confirmation.py status
```

Stop if zero pilot documents pass. Do not tune and resume this experiment.

## 5. Separately authorize and run main

Only after the pilot gate passes:

```bash
python scripts/run_swan_positive_deepseek_confirmation.py authorize \
  --phase main \
  --credential-rotated \
  --statement "I authorize only the frozen main phase within its recorded call and USD caps."
python scripts/run_swan_positive_deepseek_confirmation.py run \
  --phase main \
  --key-file /absolute/path/to/deepseek-key.txt \
  --max-new-calls 61440
python scripts/run_swan_positive_deepseek_confirmation.py status
```

The same smaller-checkpoint option uses `--max-new-calls 128`. When all 30
main allocations are terminal:

```bash
python scripts/run_swan_positive_deepseek_confirmation.py export-quality \
  --phase main
```

After two independent reviewers complete both main review files:

```bash
python scripts/run_swan_positive_deepseek_confirmation.py finalize-quality \
  --phase main
python scripts/run_swan_positive_deepseek_confirmation.py summarize
```

## 6. Prepare the count-neutral study

The downstream runner remains blocked until main quality is frozen:

```bash
python scripts/run_swan_count_neutral_confirmation.py prepare-pairs
python scripts/run_swan_count_neutral_confirmation.py prepare-controls
python scripts/run_swan_count_neutral_confirmation.py status
```

`prepare-controls` downloads pinned public C4 shard 10 and makes no model
calls. Follow the separate count-neutral runbook for local parser, S2Match,
calibration, testing, and mechanism stages.
