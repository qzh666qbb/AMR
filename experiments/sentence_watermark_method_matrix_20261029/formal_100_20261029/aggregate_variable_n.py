#!/usr/bin/env python3
"""Aggregate variable-N results and compare with fixed-N."""
import json
import os

FIXED = "/root/swan_pilot/pilot_generation/l3/formal"
VAR = "/root/swan_pilot/pilot_generation/l3/variable_n"
PATHS_FIXED = {
    "SwordStamp": f"{FIXED}/swordstamp/result.json",
    "SemStamp": f"{FIXED}/semstamp/result.json",
    "SAMark": f"{FIXED}/samark/result.json",
    "PMark": f"{FIXED}/pmark/detect/result.json",
    "AliMark": f"{FIXED}/alimark/result.json",
}
PATHS_VAR = {m: f"{VAR}/{m.lower()}/result.json" for m in PATHS_FIXED}


def load(p):
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))["summary"]


def main():
    lines = ["# Variable-N 正式跑批 vs Fixed-N", "",
             "variable-N：正例不截断（自然 N），空例按配对正例的 N 截断。阈值仍为 null 的 95% 分位。", "",
             "| 方法 | 规则 | n(min/med/max) | 平均 n | thr(5%) | 经验 FPR | TPR(5%) | TPR(1%) | AUROC |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    out = {}
    for m in PATHS_FIXED:
        f = load(PATHS_FIXED[m])
        v = load(PATHS_VAR[m])
        out[m] = {"fixed": f, "variable": v}
        if f:
            lines.append(
                f"| {m} | fixed-N | 10/10/10 | {f['mean_n_pos']:.1f} | {f['thr_5pct']:.3f} | "
                f"{f['fpr_emp_5pct']:.3f} | {f['tpr_5pct']:.3f} | {f['tpr_1pct']:.3f} | {f['auroc']:.3f} |"
            )
        if v:
            lines.append(
                f"| {m} | variable-N | {v['n_min']}/{v['n_median']:.0f}/{v['n_max']} | {v['mean_n']:.1f} | "
                f"{v['thr_5pct']:.3f} | {v['fpr_emp_5pct']:.3f} | {v['tpr_5pct']:.3f} | "
                f"{v['tpr_1pct']:.3f} | {v['auroc']:.3f} |"
            )
        if f and v:
            lines.append(
                f"| | ΔTPR | | | | | {v['tpr_5pct'] - f['tpr_5pct']:+.3f} | "
                f"{v['tpr_1pct'] - f['tpr_1pct']:+.3f} | {v['auroc'] - f['auroc']:+.3f} |"
            )
    with open(f"{VAR}/RESULTS_VARIABLE_N.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    with open(f"{VAR}/RESULTS_VARIABLE_N.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
