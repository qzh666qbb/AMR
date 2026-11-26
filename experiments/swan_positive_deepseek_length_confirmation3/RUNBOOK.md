# Terminal runbook

Run from `/Users/bytedance/AMR`. Preparation and checking do not read the
credential and do not call DeepSeek.

## 1. Freeze and inspect

```bash
source .venv-swan-positive/bin/activate
python scripts/run_swan_positive_deepseek_length_confirmation3.py prepare
python scripts/run_swan_positive_deepseek_length_confirmation3.py check
python scripts/run_swan_positive_deepseek_length_confirmation3.py status
```

Inspect `protocol.md`, `manifest.json`, `budget_estimate.json`,
`pilot_authorization_template.json`, and `preflight_audit.md`.

## 2. Authorize and run pilot

Use a rotated key. The key file must contain exactly one nonempty line
beginning with `sk-` and have mode 600.

```bash
chmod 600 /absolute/path/to/deepseek-key.txt
python scripts/run_swan_positive_deepseek_length_confirmation3.py authorize \
  --phase pilot \
  --credential-rotated \
  --statement "I authorize only length-confirmation3 pilot within its frozen call and USD caps."

python scripts/run_swan_positive_deepseek_length_confirmation3.py run \
  --phase pilot \
  --key-file /absolute/path/to/deepseek-key.txt \
  --max-new-calls 10241
```

For checkpoints, the first command may use 129 calls and later commands 128.

An uncertain call is never retried. The runner records the current document
as `operational_failure`, charges the call's full reserve against the
authorization, and proceeds to the next preallocated document.

## 3. Freeze blind pilot quality

After all five documents are terminal:

```bash
python scripts/run_swan_positive_deepseek_length_confirmation3.py \
  export-quality --phase pilot
```

Two distinct reviewers complete the generated review files without detector
information. Then run:

```bash
python scripts/run_swan_positive_deepseek_length_confirmation3.py \
  finalize-quality --phase pilot
python scripts/run_swan_positive_deepseek_length_confirmation3.py status
```

Stop permanently if no pilot document passes.

## 4. Main

Main requires a separate authorization after the pilot gate passes. Use the
exact main call ceiling in `budget_estimate.json`, then apply the same
generation, blind-review, and finalization sequence. Main authorization is
not implied by pilot authorization.
