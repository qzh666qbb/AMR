#!/bin/bash
# Waits for the PMark reorder attacked-null run, then assembles its result and
# regenerates all figures/tables.
set -u
PY=/usr/local/miniconda3/envs/py312/bin/python
L3=/root/swan_pilot/pilot_generation/l3
LOG=$L3/finalize_pmark.log
echo "[finalize] waiting $(date)" >> "$LOG"

while pgrep -f "bin/python pm_attacked_null.py" > /dev/null; do
  sleep 60
done
echo "[finalize] run finished $(date)" >> "$LOG"

cd "$L3" && "$PY" finalize_pmark_attacked.py >> "$LOG" 2>&1
echo "[finalize] assemble exit=$? $(date)" >> "$LOG"

cd "$L3" && "$PY" make_artifacts.py >> "$LOG" 2>&1
echo "[finalize] artifacts exit=$? $(date)" >> "$LOG"

echo "[finalize] done $(date)" >> "$LOG"
