#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"

task="experiments/swan_elastic_v2_development1"
allowlist="$task/DEPLOY_FILES.txt"
status_file="$task/WAIT_REMOTE_STATUS.json"
remote_root="/workspace/swan-elastic-reconstruct"
program="swan-elastic-v2-development1"
retry_seconds="${RETRY_INTERVAL_SECONDS:-300}"
max_attempts="${MAX_ATTEMPTS:-864}"

sha256_file() {
  .venv/bin/python - "$1" <<'PY'
import hashlib
from pathlib import Path
import sys

path = Path(sys.argv[1])
digest = hashlib.sha256()
with path.open("rb") as stream:
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
print(digest.hexdigest())
PY
}

require_sha() {
  local expected="$1"
  local path="$2"
  local actual
  actual="$(sha256_file "$path")"
  if [[ "$actual" != "$expected" ]]; then
    printf 'SHA mismatch: %s expected=%s actual=%s\n' \
      "$path" "$expected" "$actual" >&2
    return 1
  fi
}

write_status() {
  local status="$1"
  local phase="$2"
  local attempt="$3"
  local detail="$4"
  local temporary="${status_file}.tmp"
  .venv/bin/python - "$temporary" "$status" "$phase" "$attempt" \
    "$max_attempts" "$retry_seconds" "$detail" <<'PY'
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

path = Path(sys.argv[1])
payload = {
    "schema_version": 1,
    "scope": "operational_auto_resume_not_experiment_result",
    "updated_at_utc": datetime.now(timezone.utc).isoformat(),
    "status": sys.argv[2],
    "phase": sys.argv[3],
    "attempt": int(sys.argv[4]),
    "max_attempts": int(sys.argv[5]),
    "retry_interval_seconds": int(sys.argv[6]),
    "detail": sys.argv[7],
}
path.write_text(
    json.dumps(payload, indent=2, sort_keys=True) + "\n",
    encoding="utf-8",
)
PY
  mv "$temporary" "$status_file"
}

check_local() {
  test -x .venv/bin/python
  test -f "$allowlist"
  if grep -Eq '(^|/)(results|RESULT|HEARTBEAT|FAILURE|RUN\.log|STDERR\.log)' \
      "$allowlist"; then
    echo "Deployment allowlist contains runtime output" >&2
    return 1
  fi
  while IFS= read -r path; do
    test -f "$path" || {
      printf 'Deployment allowlist entry is missing: %s\n' "$path" >&2
      return 1
    }
  done < "$allowlist"

  require_sha \
    "1b9014bcfabd2dd30b4909a3d8b7c67671a4d04b6fac93ce6c3492f7ad3d4ac3" \
    "experiments/swan_elastic_v2_preflight1/PRECHECK.json"
  require_sha \
    "78add0bc0d7282e43681ae557ec51620c440304810832bd3819094a91f748c12" \
    "src/core/elastic_v2.py"
  require_sha \
    "2b3e9ce46df0f9b1680ec0f22def76a5fb647d85b698778e5b41f8ca253b9fc7" \
    "src/core/elastic_v2_development.py"
  require_sha \
    "5c7a170e05260d77b0efc78707c982e9691d6bc947fb76ed2e461a93e82a421a" \
    "$task/INPUT_MANIFEST.json"
  require_sha \
    "754aae94f4210a681f3caa62449248a497595fc62af3ad024674367c1ed0e2ae" \
    "$task/inputs/calibration_rows.jsonl"
  require_sha \
    "50177525d7d4f823536db69248c0caa3fbe4bbf38a6d1b7e8cb0c685bfdc72fb" \
    "$task/inputs/development_rows.jsonl"
}

remote_preflight_and_start() {
  rsync -a --relative --files-from="$allowlist" \
    ./ "$GPU_HOST:${remote_root}/"

  ssh -o BatchMode=yes "$GPU_HOST" 'bash -s' <<'REMOTE'
set -euo pipefail
cd /workspace/swan-elastic-reconstruct

test -x .venv/bin/python
.venv/bin/python --version | grep -q '^Python 3\.10\.'
gpu_name="$(nvidia-smi --query-gpu=name --format=csv,noheader | head -n 1)"
case "$gpu_name" in
  *"RTX 3090"*) ;;
  *)
    printf 'Unexpected GPU: %s\n' "$gpu_name" >&2
    exit 1
    ;;
esac
available_kib="$(df -Pk . | awk 'NR == 2 {print $4}')"
if [[ "$available_kib" -lt 12582912 ]]; then
  printf 'Insufficient disk: %s KiB available\n' "$available_kib" >&2
  exit 1
fi

.venv/bin/python -m unittest discover -s tests -p 'test_swan_*.py'
.venv/bin/python -m src.core.elastic_v2_development prepare \
  --output-root experiments/swan_elastic_v2_development1 >/dev/null

cat <<'SHA256' | sha256sum -c -
78add0bc0d7282e43681ae557ec51620c440304810832bd3819094a91f748c12  src/core/elastic_v2.py
2b3e9ce46df0f9b1680ec0f22def76a5fb647d85b698778e5b41f8ca253b9fc7  src/core/elastic_v2_development.py
5c7a170e05260d77b0efc78707c982e9691d6bc947fb76ed2e461a93e82a421a  experiments/swan_elastic_v2_development1/INPUT_MANIFEST.json
754aae94f4210a681f3caa62449248a497595fc62af3ad024674367c1ed0e2ae  experiments/swan_elastic_v2_development1/inputs/calibration_rows.jsonl
50177525d7d4f823536db69248c0caa3fbe4bbf38a6d1b7e8cb0c685bfdc72fb  experiments/swan_elastic_v2_development1/inputs/development_rows.jsonl
SHA256

install -m 0644 \
  experiments/swan_elastic_v2_development1/supervisor.conf \
  /etc/supervisor/conf.d/swan-elastic-v2-development1.conf
supervisorctl reread
supervisorctl update
state="$(supervisorctl status swan-elastic-v2-development1 2>&1 || true)"
if ! grep -Eq 'RUNNING|STARTING' <<<"$state"; then
  supervisorctl start swan-elastic-v2-development1
fi

for attempt in $(seq 1 30); do
  if [[ -s experiments/swan_elastic_v2_development1/HEARTBEAT.json ]]; then
    break
  fi
  sleep 1
done
test -s experiments/swan_elastic_v2_development1/HEARTBEAT.json
.venv/bin/python - <<'PY'
import json
from pathlib import Path

heartbeat = json.loads(Path(
    "experiments/swan_elastic_v2_development1/HEARTBEAT.json"
).read_text(encoding="utf-8"))
if heartbeat["stage"] not in {"calibration", "development", "complete"}:
    raise SystemExit(f"Unexpected heartbeat stage: {heartbeat['stage']}")
PY
supervisorctl status swan-elastic-v2-development1 || true
cat experiments/swan_elastic_v2_development1/HEARTBEAT.json
REMOTE
}

sync_runtime_outputs() {
  rsync -a --prune-empty-dirs \
    --include='/RESULT.json' \
    --include='/REPORT.md' \
    --include='/DECISION.md' \
    --include='/AUDIT.json' \
    --include='/HEARTBEAT.json' \
    --include='/FAILURE.json' \
    --include='/RUNTIME_MANIFEST.json' \
    --include='/RUN.log' \
    --include='/STDERR.log' \
    --include='/results/' \
    --include='/results/***' \
    --exclude='*' \
    "$GPU_HOST:${remote_root}/${task}/" "$task/"
}

if [[ "${1:-}" == "--check" ]]; then
  check_local
  echo "Local auto-resume preflight passed."
  exit 0
fi

: "${GPU_HOST:?Set GPU_HOST to the configured compute node}"
if ! [[ "$retry_seconds" =~ ^[1-9][0-9]*$ ]]; then
  echo "RETRY_INTERVAL_SECONDS must be a positive integer" >&2
  exit 2
fi
if ! [[ "$max_attempts" =~ ^[1-9][0-9]*$ ]]; then
  echo "MAX_ATTEMPTS must be a positive integer" >&2
  exit 2
fi

check_local
write_status "waiting" "connectivity" 0 "Local preflight passed"

connected_attempt=0
for attempt in $(seq 1 "$max_attempts"); do
  if ssh -o BatchMode=yes -o ConnectTimeout=12 "$GPU_HOST" \
      "test -d '$remote_root' && test -x '$remote_root/.venv/bin/python'"; then
    connected_attempt="$attempt"
    break
  fi
  write_status "waiting" "connectivity" "$attempt" \
    "Compute node is not reachable"
  if [[ "$attempt" -lt "$max_attempts" ]]; then
    sleep "$retry_seconds"
  fi
done

if [[ "$connected_attempt" -eq 0 ]]; then
  write_status "expired" "connectivity" "$max_attempts" \
    "Retry budget exhausted before the compute node became reachable"
  exit 124
fi

write_status "deploying" "remote_preflight" "$connected_attempt" \
  "Compute node reachable; deploying frozen allowlist"
if ! remote_preflight_and_start; then
  write_status "failed" "remote_preflight" "$connected_attempt" \
    "Remote test, SHA, environment, or Supervisor start failed"
  exit 1
fi

write_status "running" "P1" "$connected_attempt" \
  "Supervisor started and heartbeat observed"

for monitor_attempt in $(seq 1 "$max_attempts"); do
  probe="$(ssh -o BatchMode=yes -o ConnectTimeout=12 "$GPU_HOST" "
    cd '$remote_root'
    if test -f '$task/RESULT.json' && test -f '$task/AUDIT.json'; then
      echo complete
    elif test -f '$task/FAILURE.json'; then
      echo failed
    else
      supervisorctl status '$program' 2>/dev/null || true
    fi
  " 2>/dev/null || true)"

  if grep -q '^complete$' <<<"$probe"; then
    sync_runtime_outputs
    .venv/bin/python -m src.core.elastic_v2_development audit \
      --output-root "$task" >/dev/null
    decision="$(
      .venv/bin/python - "$task/RESULT.json" <<'PY'
import json
from pathlib import Path
import sys

print(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["decision"])
PY
    )"
    write_status "complete" "P1" "$monitor_attempt" \
      "Remote result synchronized and local no-model audit passed: ${decision}"
    exit 0
  fi

  if grep -Eq '^failed$|FATAL|BACKOFF|EXITED' <<<"$probe"; then
    sync_runtime_outputs || true
    write_status "failed" "P1" "$monitor_attempt" \
      "P1 stopped without a complete audited result"
    exit 1
  fi

  write_status "running" "P1" "$monitor_attempt" \
    "P1 remains active or the compute node is temporarily unreachable"
  if [[ "$monitor_attempt" -lt "$max_attempts" ]]; then
    sleep "$retry_seconds"
  fi
done

write_status "expired" "P1" "$max_attempts" \
  "Monitoring budget exhausted before a terminal result was observed"
exit 124
