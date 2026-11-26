#!/usr/bin/env bash
set -euo pipefail
cd /workspace/swan-elastic-reconstruct
task_root=experiments/swan_elastic_length_boundary1
if [[ -f "$task_root/STOP.json" ]]; then
  echo "Stopped partial experiment: resume is forbidden; see $task_root/STOP.json." >&2
  exit 1
fi
exec 9>"/var/lock/swan-elastic-length-boundary1.lock"
flock -n 9
if [[ ! -f "$task_root/results/RESULT.json" ]]; then
  .venv/bin/python -u -m src.core.length_boundary_validation run \
    --output-root "$task_root" \
    --cache-db build/length_boundary_v1.db \
    --device cuda \
    --model-batch-size 16 \
    --request-batch-size 128 \
    --document-batch-size 16 \
    --max-boundary-hops 3 \
    --max-span-words 80 \
    --score-center 0.65 \
    --green-threshold 0.75
fi
.venv/bin/python -m src.core.length_boundary_validation audit \
  --output-root "$task_root" > "$task_root/AUDIT.json.tmp"
mv "$task_root/AUDIT.json.tmp" "$task_root/AUDIT.json"
echo "Evaluation and no-model audit completed."
