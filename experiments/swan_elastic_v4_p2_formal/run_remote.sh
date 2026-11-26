#!/usr/bin/env bash
set -euo pipefail

cd /workspace/swan-elastic-reconstruct
task_root="experiments/swan_elastic_v4_p2_formal"
exec 9>"/var/lock/swan-elastic-v4-p2-formal.lock"
flock -n 9

if [[ ! -f "$task_root/RESULT.json" ]]; then
  .venv/bin/python -u -m src.core.elastic_v4_p2_formal run \
    --output-root "$task_root" \
    --cache-db build/swan_elastic_v3_development1.db \
    --device cpu \
    --model-batch-size 16 \
    --request-batch-size 128 \
    --document-batch-size 16 \
    --max-boundary-hops 3 \
    --max-span-words 80 \
    --capitalization-gap-words 12 \
    --long-gap-stride-words 40 \
    --score-center 0.65 \
    --green-threshold 0.75
fi

echo "P2 formal evaluation completed."
