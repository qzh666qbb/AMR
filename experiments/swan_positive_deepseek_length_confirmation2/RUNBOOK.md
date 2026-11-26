# Terminal runbook

Run commands from `/Users/bytedance/AMR`. Preparation and checking do not
read the credential and do not call DeepSeek.

## 1. Freeze and inspect

```bash
source .venv-swan-positive/bin/activate
python scripts/run_swan_positive_deepseek_length_confirmation2.py prepare
python scripts/run_swan_positive_deepseek_length_confirmation2.py check
python scripts/run_swan_positive_deepseek_length_confirmation2.py status
```

Inspect `protocol.md`, `manifest.json`, `budget_estimate.json`, and
`pilot_authorization_template.json`. Do not authorize until the exact pilot
call and USD ceilings have been accepted explicitly.

## 2. Authorize the pilot

The key file must contain exactly one nonempty line beginning with `sk-` and
must have mode 600. Use a rotated key where possible.

```bash
chmod 600 /absolute/path/to/deepseek-key.txt
python scripts/run_swan_positive_deepseek_length_confirmation2.py authorize \
  --phase pilot \
  --credential-rotated \
  --statement "I authorize only length-confirmation2 pilot within its frozen call and USD caps."
```

If the credential has deliberately not been rotated, replace
`--credential-rotated` with `--acknowledge-credential-risk`.

## 3. Run the pilot

Use the `maximum_model_calls` value frozen in `budget_estimate.json` for a
single full-ceiling command:

```bash
python scripts/run_swan_positive_deepseek_length_confirmation2.py run \
  --phase pilot \
  --key-file /absolute/path/to/deepseek-key.txt \
  --max-new-calls 10241
python scripts/run_swan_positive_deepseek_length_confirmation2.py status
```

For checkpoints, the first command may use 129 calls, covering one probe and
one full worst-case slot. Later commands may use 128. Never edit or delete an
`in_flight` or `failed_or_uncertain` journal.

## 4. Freeze blind pilot quality

```bash
python scripts/run_swan_positive_deepseek_length_confirmation2.py \
  export-quality --phase pilot
```

Two distinct reviewers independently complete
`quality/pilot/reviewer-a.json` and `reviewer-b.json` without detector
information. Then run:

```bash
python scripts/run_swan_positive_deepseek_length_confirmation2.py \
  finalize-quality --phase pilot
python scripts/run_swan_positive_deepseek_length_confirmation2.py status
```

Stop permanently if no pilot document passes. Do not modify this experiment
and resume it.

## 5. Separately authorize and run main

Only after the pilot gate passes:

```bash
python scripts/run_swan_positive_deepseek_length_confirmation2.py authorize \
  --phase main \
  --credential-rotated \
  --statement "I authorize only length-confirmation2 main within its frozen call and USD caps."
python scripts/run_swan_positive_deepseek_length_confirmation2.py run \
  --phase main \
  --key-file /absolute/path/to/deepseek-key.txt \
  --max-new-calls 61440
```

After all 30 main allocations are terminal, export and finalize the two
independent blind reviews, then run `summarize`.
