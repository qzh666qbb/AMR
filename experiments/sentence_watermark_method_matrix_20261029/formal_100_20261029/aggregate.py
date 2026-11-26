#!/usr/bin/env python3
"""Aggregate the five formal-100 results into one table."""
import json
import os

ROOT = "/root/swan_pilot/pilot_generation/l3/formal"
PATHS = {
    "SwordStamp": f"{ROOT}/swordstamp/result.json",
    "SemStamp": f"{ROOT}/semstamp/result.json",
    "SAMark": f"{ROOT}/samark/result.json",
    "PMark": f"{ROOT}/pmark/detect/result.json",
    "AliMark": f"{ROOT}/alimark/result.json",
}


def main():
    rows = []
    for name, path in PATHS.items():
        if not os.path.exists(path):
            rows.append({"method": name, "status": "missing"})
            continue
        s = json.load(open(path, encoding="utf-8"))["summary"]
        rows.append({
            "method": name, "status": "ok",
            "n_pos": s.get("pos"), "n_null": s.get("null"),
            "mean_n_pos": s.get("mean_n_pos"),
            "thr_5pct": s.get("thr_5pct"), "fpr_5pct": s.get("fpr_emp_5pct"),
            "tpr_5pct": s.get("tpr_5pct"),
            "thr_1pct": s.get("thr_1pct"), "tpr_1pct": s.get("tpr_1pct"),
            "auroc": s.get("auroc"),
            "mean_pos": s.get("mean_z_pos", s.get("mean_score_pos")),
            "mean_null": s.get("mean_z_null", s.get("mean_score_null")),
            "degenerate": s.get("degenerate_docs"),
        })
    out = {"rows": rows}
    with open(f"{ROOT}/RESULTS.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    lines = ["# 正式 100 篇 + human null：汇总", "",
             "阈值 = null 分数的 95% / 99% 经验分位数（strict >）；TPR 只在正例上读。",
             "1% 一列在 n=100 时只有 1 个 null 样本支撑，仅作指示。", "",
             "| 方法 | n_pos | n_null | 平均 n | thr(5%) | 经验 FPR | TPR(5%) | TPR(1%) | AUROC | 退化 |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        if r["status"] != "ok":
            lines.append(f"| {r['method']} | — | — | — | — | — | — | — | — | missing |")
            continue
        lines.append(
            f"| {r['method']} | {r['n_pos']} | {r['n_null']} | {r['mean_n_pos']:.1f} | "
            f"{r['thr_5pct']:.3f} | {r['fpr_5pct']:.3f} | {r['tpr_5pct']:.3f} | "
            f"{r['tpr_1pct']:.3f} | {r['auroc']:.3f} | {r['degenerate']} |"
        )
    with open(f"{ROOT}/RESULTS.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
