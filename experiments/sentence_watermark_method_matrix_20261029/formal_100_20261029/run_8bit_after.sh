#!/bin/bash
# Runs after the main formal-100 chain: aggregate results, then the SemStamp
# 8-bit LSH diagnostic, then the 3-bit vs 8-bit comparison.
set -u
ROOT=/root/swan_pilot/pilot_generation/l3/formal
PY=/usr/local/miniconda3/envs/py312/bin/python
LOG=$ROOT/chain_8bit.log

echo "[8bit] waiting for main chain $(date)" >> "$LOG"

while [ ! -f "$ROOT/pmark/detect/result.json" ]; do
  sleep 60
done
echo "[8bit] pmark detect present $(date)" >> "$LOG"

while pgrep -f "run_all.sh" > /dev/null; do
  sleep 30
done
echo "[8bit] main chain exited $(date)" >> "$LOG"

cd "$ROOT" && "$PY" aggregate.py > aggregate.log 2>&1
echo "[8bit] aggregate exit=$? $(date)" >> "$LOG"

cd "$ROOT/semstamp_8bit" && "$PY" formal_100_8bit.py > run.log 2>&1
echo "[8bit] semstamp 8bit exit=$? $(date)" >> "$LOG"

cd "$ROOT" && "$PY" compare_semstamp_lsh.py > compare.log 2>&1
echo "[8bit] compare exit=$? $(date)" >> "$LOG"

echo "[8bit] all done $(date)" >> "$LOG"
