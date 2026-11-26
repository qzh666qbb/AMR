#!/usr/bin/env python3
"""SemStamp fallback-bucket analysis.

Buckets the 100 positives by their share of MAX_TRIALS fallback units and
reports TPR at the clean 5% threshold per bucket. If TPR falls monotonically
with fallback share, the 36% fallback rate is the mechanism behind the missed
positives.
"""
from __future__ import annotations

import json
import numpy as np

L3 = "/root/swan_pilot/pilot_generation/l3/formal"
OUT = f"{L3}/semstamp/fallback_buckets.json"


def main():
    res = json.load(open(f"{L3}/semstamp/result.json", encoding="utf-8"))
    thr = res["summary"]["thr_5pct"]
    buckets = {"0": [], "0-0.3": [], "0.3-1": []}
    for row in res["pos_rows"]:
        i = row["index"]
        doc = json.load(open(f"{L3}/semstamp/{i}.json", encoding="utf-8"))
        st = doc["stats"]
        units = st["success_trials"]
        ratio = st["maxedout_trials"] / units if units else 0.0
        key = "0" if ratio == 0 else ("0-0.3" if ratio <= 0.3 else "0.3-1")
        buckets[key].append({"index": i, "z": row["z"], "ratio": ratio,
                             "units": units, "fallback": st["maxedout_trials"]})

    out = {"thr_5pct": thr, "buckets": {}}
    for k, rows in buckets.items():
        z = np.array([r["z"] for r in rows])
        out["buckets"][k] = {
            "docs": len(rows),
            "mean_fallback_ratio": float(np.mean([r["ratio"] for r in rows])) if rows else None,
            "mean_z": float(z.mean()) if len(z) else None,
            "tpr_5pct": float(np.mean(z > thr)) if len(z) else None,
            "z_ge_2_33": int(np.sum(z >= 2.33)),
        }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
