#!/bin/bash
# Sequential formal-100 pipeline: waits for SemStamp, then SwordStamp,
# SAMark, AliMark, PMark generation and PMark detection.
set -u
ROOT=/root/swan_pilot/pilot_generation/l3/formal
PY=/usr/local/miniconda3/envs/py312/bin/python
LOG=$ROOT/chain.log

echo "[chain] start $(date)" >> "$LOG"

# wait for the SemStamp formal run to finish all 100 positives
while true; do
  if [ -f "$ROOT/semstamp/result.json" ]; then
    n=$("$PY" -c "import json;print(json.load(open('$ROOT/semstamp/result.json'))['summary']['pos'])" 2>/dev/null || echo 0)
    if [ "${n:-0}" -ge 100 ]; then
      break
    fi
  fi
  sleep 60
done
echo "[chain] semstamp done $(date)" >> "$LOG"

cd "$ROOT/swordstamp" && "$PY" formal_100.py > run.log 2>&1
echo "[chain] swordstamp exit=$? $(date)" >> "$LOG"

cd "$ROOT/samark" && "$PY" formal_100.py > run.log 2>&1
echo "[chain] samark exit=$? $(date)" >> "$LOG"

cd "$ROOT/alimark" && "$PY" formal_100.py > run.log 2>&1
echo "[chain] alimark exit=$? $(date)" >> "$LOG"

cd "$ROOT/pmark" && PMARK_LOG_DIR="$ROOT/pmark/gen" "$PY" run_pmark_gen_v2.py 0 100 > gen.log 2>&1
echo "[chain] pmark gen exit=$? $(date)" >> "$LOG"

cd "$ROOT/pmark" && "$PY" detect_formal_100.py > detect.log 2>&1
echo "[chain] pmark detect exit=$? $(date)" >> "$LOG"

echo "[chain] all done $(date)" >> "$LOG"
