#!/bin/bash
# Variable-N batch: four scalar detectors, then PMark detection, then summary.
set -u
PY=/usr/local/miniconda3/envs/py312/bin/python
L3=/root/swan_pilot/pilot_generation/l3
LOG=$L3/variable_n/chain.log
mkdir -p "$L3/variable_n"

echo "[vn] start $(date)" >> "$LOG"

cd "$L3" || exit 1
for m in swordstamp semstamp samark alimark; do
  "$PY" variable_n.py "$m" > "$L3/variable_n/${m}.log" 2>&1
  echo "[vn] $m exit=$? $(date)" >> "$LOG"
done

"$PY" pm_variable_n.py > "$L3/variable_n/pmark.log" 2>&1
echo "[vn] pmark exit=$? $(date)" >> "$LOG"

"$PY" aggregate_variable_n.py > "$L3/variable_n/aggregate.log" 2>&1
echo "[vn] aggregate exit=$? $(date)" >> "$LOG"
echo "[vn] all done $(date)" >> "$LOG"
