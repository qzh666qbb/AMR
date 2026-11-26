#!/usr/bin/env python3
"""Summarize the SwordStamp contract pilot without producing FPR/TPR."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "pilot/result.json"


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def main():
    data = json.load(open(RESULT, encoding="utf-8"))
    rows = data["rows"]
    by_cond = defaultdict(list)
    for r in rows:
        by_cond[r["condition"]].append(r)

    summary = {}
    for cond, items in sorted(by_cond.items()):
        summary[cond] = {
            "n_texts": len(items),
            "mean_n_units": mean([i["fixed"]["n_units"] for i in items]),
            "mean_n_test": mean([i["fixed"]["n_test"] for i in items]),
            "mean_hits": mean([i["fixed"]["n_hits"] for i in items]),
            "mean_z_fixed": mean([i["fixed"]["z"] for i in items]),
            "mean_z_context": mean([i["context"]["z"] for i in items]),
        }

    # Reorder invariance under the fixed-key detector.
    by_id = defaultdict(dict)
    for r in rows:
        by_id[r["source_id"]][r["condition"]] = r
    invariance = []
    for sid, conds in by_id.items():
        for base, reordered in (
            ("clean_sentence", "reorder_sentence"),
            ("clean_semspan", "reorder_semspan"),
        ):
            if base in conds and reordered in conds:
                a = conds[base]["fixed"]
                b = conds[reordered]["fixed"]
                invariance.append({
                    "source_id": sid,
                    "pair": f"{base}->{reordered}",
                    "fixed_z_equal": abs(a["z"] - b["z"]) < 1e-12,
                    "fixed_hits_equal": a["n_hits"] == b["n_hits"],
                    "context_z_changed": abs(
                        conds[base]["context"]["z"] - conds[reordered]["context"]["z"]
                    ) > 1e-12,
                })

    out = HERE / "pilot/summary.json"
    out.parent.mkdir(exist_ok=True)
    json.dump({
        "model": data["model"],
        "device": data["device"],
        "lsh_dim": data["lsh_dim"],
        "lambda": data["lambda"],
        "by_condition": summary,
        "reorder_invariance": invariance,
        "fixed_key_reorder_all_equal": all(i["fixed_hits_equal"] for i in invariance),
    }, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({
        "by_condition": summary,
        "fixed_key_reorder_all_equal": all(i["fixed_hits_equal"] for i in invariance),
        "context_changed_count": sum(i["context_z_changed"] for i in invariance),
        "pairs": len(invariance),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
