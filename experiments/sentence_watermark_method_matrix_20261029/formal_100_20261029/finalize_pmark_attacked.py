#!/usr/bin/env python3
"""Assemble PMark attacked-null results (reorder only) from the per-row cache
and write them in the same schema as the other methods' attacked_null.json."""
import json
import os

import numpy as np

PM = "/root/swan_pilot/pilot_generation/l3/formal/pmark"
CACHE = f"{PM}/attacked_null"
FORMAL = f"{PM}/detect/result.json"
OUT = f"{PM}/attacked_null.json"
N = 100


def main():
    formal = json.load(open(FORMAL, encoding="utf-8"))
    thr = formal["summary"]["thr_5pct"]

    def clean_rows(side):
        rows = formal[f"{side}_rows"]
        key = "z" if "z" in rows[0] else "score"
        return [{"index": r["index"], "n": r["n"], "score": float(r[key])} for r in rows]

    def cached_rows(cond, split, indices):
        rows = []
        for idx in indices:
            p = f"{CACHE}/{cond}_{split}_{idx}.json"
            if not os.path.exists(p):
                continue
            d = json.load(open(p, encoding="utf-8"))
            if d["z"] is None:
                continue
            rows.append({"index": idx, "n": d["n"], "score": float(d["z"])})
        return rows

    def summarize(pos, null):
        p = np.array([r["score"] for r in pos])
        q = np.array([r["score"] for r in null])
        return {
            "n_pos": int(len(p)), "n_null": int(len(q)),
            "tpr_vs_clean_thr": float(np.mean(p > thr)),
            "fpr_vs_clean_thr": float(np.mean(q > thr)),
            "mean_pos": float(p.mean()), "mean_null": float(q.mean()),
            "pos": pos, "null": null,
        }

    out = {"method": "pmark", "clean_thr_5pct": thr,
           "note": "merge/split not run for PMark (cost); reorder full 100+100",
           "rows": {"clean": summarize(clean_rows("pos"), clean_rows("null"))}}
    pos = cached_rows("reorder", "pos", range(N))
    null = cached_rows("reorder", "null", range(100, 100 + N))
    if pos or null:
        out["rows"]["reorder"] = summarize(pos, null)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    for c, r in out["rows"].items():
        print(c, r["n_pos"], r["n_null"], round(r["tpr_vs_clean_thr"], 3),
              round(r["fpr_vs_clean_thr"], 3), round(r["mean_pos"], 2), round(r["mean_null"], 2))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
