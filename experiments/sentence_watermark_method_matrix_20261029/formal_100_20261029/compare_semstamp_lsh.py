#!/usr/bin/env python3
"""Compare SemStamp 3-bit vs 8-bit LSH diagnostics."""
import json
import os

ROOT = "/root/swan_pilot/pilot_generation/l3/formal"


def load(p):
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))["summary"]


def gen_stats(doc_dir):
    """Aggregate acceptance / fallback from per-document files if missing."""
    trials = accepted = maxed = 0
    for name in os.listdir(doc_dir):
        stem, ext = os.path.splitext(name)
        if ext != ".json" or not stem.isdigit():
            continue
        st = json.load(open(os.path.join(doc_dir, name), encoding="utf-8"))["stats"]
        trials += st["total_trials"]
        accepted += st["success_trials"]
        maxed += st["maxedout_trials"]
    return accepted / trials if trials else None, maxed, accepted


def fill(summary, doc_dir):
    if summary is None:
        return None
    if "acceptance_rate" not in summary:
        rate, maxed, accepted = gen_stats(doc_dir)
        summary = dict(summary)
        summary["acceptance_rate"] = rate
        summary["maxed_out_units"] = maxed
        summary["units_total"] = accepted
    return summary


def main():
    a = fill(load(f"{ROOT}/semstamp/result.json"), f"{ROOT}/semstamp")
    b = fill(load(f"{ROOT}/semstamp_8bit/result.json"), f"{ROOT}/semstamp_8bit")
    lines = ["# SemStamp LSH 维度诊断：3-bit vs 8-bit", "",
             "同一协议（C4 0–99 正例 / 100–199 空例、前 10 单元、64 候选、205 token），只改 `lsh_dim`。", ""]
    if not a or not b:
        lines.append("数据不完整，等待两侧 result.json。")
    else:
        lines += [
            "| 指标 | 3-bit | 8-bit |", "|---|---:|---:|",
            f"| 平均接受率 | {a['acceptance_rate']:.4f} | {b['acceptance_rate']:.4f} |",
            f"| 回退单元数 / 总单元 | {a['maxed_out_units']} / {a['units_total']} | {b['maxed_out_units']} / {b['units_total']} |",
            f"| 平均 n | {a['mean_n_pos']:.2f} | {b['mean_n_pos']:.2f} |",
            f"| thr(5%) | {a['thr_5pct']:.3f} | {b['thr_5pct']:.3f} |",
            f"| 经验 FPR 5% | {a['fpr_emp_5pct']:.3f} | {b['fpr_emp_5pct']:.3f} |",
            f"| TPR 5% | {a['tpr_5pct']:.3f} | {b['tpr_5pct']:.3f} |",
            f"| TPR 1% | {a['tpr_1pct']:.3f} | {b['tpr_1pct']:.3f} |",
            f"| AUROC | {a['auroc']:.3f} | {b['auroc']:.3f} |",
            f"| mean z (pos) | {a['mean_z_pos']:.3f} | {b['mean_z_pos']:.3f} |",
            f"| mean z (null) | {a['mean_z_null']:.3f} | {b['mean_z_null']:.3f} |",
            "",
            "解读口径：接受率显著回升即说明 3-bit 的低接受率主要是分箱占用（哈希集中）造成的；"
            "若 8-bit 的 TPR 仍低，则说明该方法在 chat 模型 C4 续写上本身难以写入足够信号。"
            "两侧都无 human-null 之外的新校准，阈值均为经验分位数。",
        ]
    with open(f"{ROOT}/SEMSTAMP_LSH_COMPARISON.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
