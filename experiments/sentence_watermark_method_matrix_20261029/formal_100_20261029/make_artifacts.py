#!/usr/bin/env python3
"""Build paper-ready figures (PNG+PDF) and LaTeX tables from the formal run.

Inputs (all JSON already on disk):
  fixed-N  : l3/formal/<method>/result.json, l3/formal/pmark/detect/result.json
  attacked : l3/formal/<method>/attacked_null.json (4 methods)
  8-bit    : l3/formal/semstamp_8bit/result.json
  buckets  : l3/formal/semstamp/fallback_buckets.json
  variable : l3/variable_n/<method>/result.json

Outputs: l3/artifacts/fig_*.png/.pdf and tab_*.tex
"""
from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import roc_curve, roc_auc_score

L3 = "/root/swan_pilot/pilot_generation/l3"
OUT = f"{L3}/artifacts"
os.makedirs(OUT, exist_ok=True)

METHODS = ["swordstamp", "semstamp", "samark", "pmark", "alimark"]
LABEL = {"swordstamp": "SwordStamp", "semstamp": "SemStamp", "samark": "SAMark",
         "pmark": "PMark", "alimark": "AliMark"}
COLOR = {"swordstamp": "#1f77b4", "semstamp": "#d62728", "samark": "#2ca02c",
         "pmark": "#9467bd", "alimark": "#ff7f0e"}

FIXED = {m: f"{L3}/formal/{m}/result.json" for m in METHODS}
FIXED["pmark"] = f"{L3}/formal/pmark/detect/result.json"
VAR = {m: f"{L3}/variable_n/{m}/result.json" for m in METHODS}


def load(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(f"{OUT}/{name}.{ext}", dpi=200, bbox_inches="tight")
    plt.close(fig)


def scores(d, side):
    """pos_rows / null_rows use 'z' for z-statistic methods and 'score' for AliMark."""
    rows = d[f"{side}_rows"]
    key = "z" if "z" in rows[0] else "score"
    return np.array([r[key] for r in rows])


def fig_roc():
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    for m in METHODS:
        d = load(FIXED[m])
        if not d:
            continue
        pos = scores(d, "pos")
        null = scores(d, "null")
        labels = np.concatenate([np.ones(len(pos)), np.zeros(len(null))])
        scores_all = np.concatenate([pos, null])
        fpr, tpr, _ = roc_curve(labels, scores_all)
        auc = roc_auc_score(labels, scores_all)
        ax.plot(fpr, tpr, color=COLOR[m], lw=1.8, label=f"{LABEL[m]} (AUC={auc:.3f})")
    ax.plot([0, 1], [0, 1], "k--", lw=1)
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("Clean detection ROC (100 pos vs 100 human null)", fontsize=10)
    save(fig, "fig_roc_clean")


def fig_distributions():
    fig, axes = plt.subplots(2, 3, figsize=(9.6, 5.2), sharey=False)
    for ax, m in zip(axes.flat, METHODS):
        d = load(FIXED[m])
        if not d:
            ax.axis("off")
            continue
        pos = scores(d, "pos")
        null = scores(d, "null")
        bins = np.histogram_bin_edges(np.concatenate([pos, null]), bins=18)
        ax.hist(null, bins=bins, alpha=0.55, color="#7f7f7f", label="human null")
        ax.hist(pos, bins=bins, alpha=0.60, color=COLOR[m], label="watermarked")
        ax.set_title(LABEL[m], fontsize=9)
        ax.set_xlabel("score")
        ax.set_ylabel("count")
        ax.legend(frameon=False, fontsize=7)
    axes.flat[-1].axis("off")
    fig.suptitle("Score distributions (fixed-N, clean)", fontsize=10)
    fig.tight_layout()
    save(fig, "fig_score_dist")


def fig_attacked():
    conds = ["clean", "reorder", "merge", "split"]
    methods = [m for m in METHODS
               if os.path.exists(f"{L3}/formal/{m}/attacked_null.json")]
    tpr, fpr = {}, {}
    for m in methods:
        a = load(f"{L3}/formal/{m}/attacked_null.json")
        tpr[m] = [a["rows"].get(c, {}).get("tpr_vs_clean_thr", np.nan) for c in conds]
        fpr[m] = [a["rows"].get(c, {}).get("fpr_vs_clean_thr", np.nan) for c in conds]
    fig, ax = plt.subplots(figsize=(7.6, 4.0))
    width = 0.15
    xs = np.arange(len(conds))
    k = len(methods)
    for j, m in enumerate(methods):
        offset = (j - (k - 1) / 2) * width
        ax.bar(xs + offset, tpr[m], width, color=COLOR[m], label=f"{LABEL[m]} TPR")
    for j, m in enumerate(methods):
        offset = (j - (k - 1) / 2) * width
        ax.scatter(xs + offset, fpr[m], marker="x", color=COLOR[m], s=26)
    ax.axhline(0.05, color="k", ls=":", lw=1)
    ax.text(3.5, 0.055, "5% FPR", fontsize=7, ha="right")
    ax.set_xticks(xs)
    ax.set_xticklabels(["clean", "reorder", "merge", "split"])
    ax.set_ylabel("rate at fixed clean-5% threshold")
    ax.set_ylim(0, 1.05)
    ax.set_title("Conditional TPR (bars) and FPR (x) under boundary interventions", fontsize=10)
    ax.legend(frameon=False, fontsize=7, ncol=3, loc="upper center")
    save(fig, "fig_attacked_tpr_fpr")


def fig_8bit():
    a = load(f"{L3}/formal/semstamp/result.json")
    b = load(f"{L3}/formal/semstamp_8bit/result.json")
    if not a or not b:
        return
    trials = ok = mx = 0
    for name in os.listdir(f"{L3}/formal/semstamp"):
        if not name.endswith(".json") or not name[:-5].isdigit():
            continue
        st = load(f"{L3}/formal/semstamp/{name}")["stats"]
        trials += st["total_trials"]
        ok += st["success_trials"]
        mx += st["maxedout_trials"]
    acc3 = ok / trials
    fb3 = mx / ok
    s3, s8 = a["summary"], b["summary"]
    metrics = ["acceptance", "fallback share", "TPR@5%", "AUROC"]
    v3 = [acc3, fb3, s3["tpr_5pct"], s3["auroc"]]
    v8 = [s8["acceptance_rate"], s8["maxed_out_units"] / s8["units_total"],
          s8["tpr_5pct"], s8["auroc"]]
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    xs = np.arange(len(metrics))
    ax.bar(xs - 0.18, v3, 0.34, color="#9ecae1", label="3-bit LSH")
    ax.bar(xs + 0.18, v8, 0.34, color="#08519c", label="8-bit LSH")
    ax.set_xticks(xs)
    ax.set_xticklabels(metrics)
    ax.set_ylim(0, 1.05)
    ax.set_title("SemStamp LSH dimensionality diagnostic", fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    for x, v in zip(xs - 0.18, v3):
        ax.text(x, v + 0.02, f"{v:.2f}", ha="center", fontsize=7)
    for x, v in zip(xs + 0.18, v8):
        ax.text(x, v + 0.02, f"{v:.2f}", ha="center", fontsize=7)
    save(fig, "fig_semstamp_8bit")


def fig_buckets():
    d = load(f"{L3}/formal/semstamp/fallback_buckets.json")
    if not d:
        return
    keys = ["0", "0-0.3", "0.3-1"]
    names = ["0%", "1-30%", ">30%"]
    tpr = [d["buckets"][k]["tpr_5pct"] for k in keys]
    docs = [d["buckets"][k]["docs"] for k in keys]
    fig, ax = plt.subplots(figsize=(4.8, 3.4))
    ax.bar(names, tpr, color=["#238b45", "#74c476", "#cb181d"], width=0.55)
    for i, (t, n) in enumerate(zip(tpr, docs)):
        ax.text(i, t + 0.03, f"{t:.2f}\n(n={n})", ha="center", fontsize=8)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("TPR at clean 5% threshold")
    ax.set_xlabel("share of MAX_TRIALS fallback units")
    ax.set_title("SemStamp: detection vs fallback share", fontsize=10)
    save(fig, "fig_fallback_buckets")


def fig_fixed_vs_variable():
    pairs = [m for m in METHODS if load(VAR[m]) and load(FIXED[m])]
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.4))
    for ax, key, title in [(axes[0], "tpr_5pct", "TPR@5%"),
                           (axes[1], "auroc", "AUROC")]:
        xs = np.arange(len(pairs))
        f = [load(FIXED[m])["summary"][key] for m in pairs]
        v = [load(VAR[m])["summary"][key] for m in pairs]
        ax.bar(xs - 0.18, f, 0.34, color="#bdbdbd", label="fixed-N")
        ax.bar(xs + 0.18, v, 0.34, color="#636363", label="variable-N")
        ax.set_xticks(xs)
        ax.set_xticklabels([LABEL[m] for m in pairs], rotation=15, fontsize=8)
        ax.set_title(title, fontsize=10)
        lo = 0 if key == "auroc" else 0
        ax.set_ylim(lo, 1.05)
        ax.legend(frameon=False, fontsize=8)
    fig.suptitle("Fixed-N vs variable-N", fontsize=10)
    fig.tight_layout()
    save(fig, "fig_fixed_vs_variable")


def fig_attacked_dist():
    """Before/after score distributions per available condition (pos vs null)."""
    conds = ["clean", "reorder", "merge", "split"]
    methods = [m for m in METHODS
               if os.path.exists(f"{L3}/formal/{m}/attacked_null.json")]
    if not methods:
        return
    fig, axes = plt.subplots(2, 3, figsize=(11.0, 6.2))
    for ax, m in zip(axes.flat, methods):
        a = load(f"{L3}/formal/{m}/attacked_null.json")
        thr = a["clean_thr_5pct"]
        avail = [c for c in conds if c in a["rows"] and "pos" in a["rows"][c]]
        for c in avail:
            x = conds.index(c)
            data_pos = [r["score"] for r in a["rows"][c]["pos"]]
            data_null = [r["score"] for r in a["rows"][c]["null"]]
            bp = ax.boxplot([data_pos], positions=[x - 0.18], widths=0.28, patch_artist=True,
                            showfliers=False, medianprops={"color": "black"})
            bp["boxes"][0].set_facecolor(COLOR[m])
            bp["boxes"][0].set_alpha(0.75)
            bn = ax.boxplot([data_null], positions=[x + 0.18], widths=0.28, patch_artist=True,
                            showfliers=False, medianprops={"color": "black"})
            bn["boxes"][0].set_facecolor("#bdbdbd")
            bn["boxes"][0].set_alpha(0.8)
        ax.axhline(thr, color="#cb181d", ls="--", lw=1)
        ax.set_xticks(range(len(conds)))
        ax.set_xticklabels(["clean", "reorder", "merge", "split"], fontsize=8)
        ax.set_title(LABEL[m], fontsize=9)
        ax.set_ylabel("score")
    for ax in axes.flat[len(methods):]:
        ax.axis("off")
    handles = [plt.Rectangle((0, 0), 1, 1, fc="#1f77b4", alpha=0.75),
               plt.Rectangle((0, 0), 1, 1, fc="#bdbdbd", alpha=0.8),
               plt.Line2D([0], [0], color="#cb181d", ls="--")]
    fig.legend(handles, ["watermarked", "human null", "clean 5% thr"],
               loc="upper right", frameon=False, fontsize=8, ncol=3)
    fig.suptitle("Score distributions under boundary interventions", fontsize=10)
    fig.tight_layout()
    save(fig, "fig_attacked_dist")


def tex_tables():
    def fmt(x):
        return f"{x:.3f}" if isinstance(x, float) else str(x)

    rows = []
    for m in METHODS:
        d = load(FIXED[m])
        if not d:
            continue
        s = d["summary"]
        rows.append(f"{LABEL[m]} & {s['mean_n_pos']:.1f} & {s['thr_5pct']:.3f} & "
                    f"{s['fpr_emp_5pct']:.3f} & {s['tpr_5pct']:.3f} & "
                    f"{s['tpr_1pct']:.3f} & {s['auroc']:.3f} \\\\")
    with open(f"{OUT}/tab_main.tex", "w", encoding="utf-8") as f:
        f.write("\\begin{tabular}{lrrrrrr}\n\\toprule\n"
                "Method & $n$ & thr(5\\%) & FPR & TPR(5\\%) & TPR(1\\%) & AUROC \\\\\n\\midrule\n"
                + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    rows = []
    for m in METHODS:
        a = load(f"{L3}/formal/{m}/attacked_null.json")
        if not a:
            continue
        cells = []
        for c in ["clean", "reorder", "merge", "split"]:
            r = a["rows"].get(c)
            cells.append(f"{r['tpr_vs_clean_thr']:.2f}/{r['fpr_vs_clean_thr']:.2f}" if r else "---")
        rows.append(f"{LABEL[m]} & " + " & ".join(cells) + " \\\\")
    with open(f"{OUT}/tab_attacked.tex", "w", encoding="utf-8") as f:
        f.write("\\begin{tabular}{lrrrr}\n\\toprule\n"
                "Method & clean & reorder & merge & split \\\\\n\\midrule\n"
                + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    rows = []
    for m in METHODS:
        v = load(VAR[m])
        if not v:
            continue
        s, fs = v["summary"], load(FIXED[m])["summary"]
        rows.append(f"{LABEL[m]} & {s['n_min']}--{s['n_max']} & {s['tpr_5pct']:.3f} & "
                    f"{fs['tpr_5pct']:.3f} & {s['auroc']:.3f} & {fs['auroc']:.3f} \\\\")
    with open(f"{OUT}/tab_variable.tex", "w", encoding="utf-8") as f:
        f.write("\\begin{tabular}{lrrrrr}\n\\toprule\n"
                "Method & $N$ range & TPR var & TPR fixed & AUC var & AUC fixed \\\\\n\\midrule\n"
                + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")


def main():
    fig_roc()
    fig_distributions()
    fig_attacked()
    fig_attacked_dist()
    fig_8bit()
    fig_buckets()
    fig_fixed_vs_variable()
    tex_tables()
    print("artifacts ->", OUT)
    for n in sorted(os.listdir(OUT)):
        print(" ", n)


if __name__ == "__main__":
    main()
