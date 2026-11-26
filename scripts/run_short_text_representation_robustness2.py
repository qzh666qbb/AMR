"""Offline paired robustness extension for sealed short-text A-B-A' rows."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import random
import statistics


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "experiments/short_text_representation_audit1"
SOURCE = SOURCE_DIR / "RESULT.json"
OUT = ROOT / "experiments/short_text_representation_robustness2"
PROTOCOL = OUT / "PROTOCOL.md"
TEST = ROOT / "scripts/test_short_text_representation_robustness2.py"
BOOTSTRAPS = 10_000
METRICS = ("detected", "z", "green_rate", "mean_max_match", "nodes", "edges", "triples")
COMPARISONS = (
    ("A_minus_B", "original", "merged_sentence"),
    ("B_minus_Aprime", "merged_sentence", "merged_exact_clause"),
    ("A_minus_Aprime", "original", "merged_exact_clause"),
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def quantile(values: list[float], q: float) -> float:
    xs = sorted(values)
    if not xs:
        return float("nan")
    position = (len(xs) - 1) * q
    left = int(math.floor(position))
    right = int(math.ceil(position))
    if left == right:
        return xs[left]
    return xs[left] * (right - position) + xs[right] * (position - left)


def bootstrap_mean_ci(differences: list[float], label: str) -> list[float]:
    if not differences:
        return [float("nan"), float("nan")]
    seed = int(hashlib.sha256(("robustness2:" + label).encode()).hexdigest()[:16], 16)
    rng = random.Random(seed)
    n = len(differences)
    samples = [sum(differences[rng.randrange(n)] for _ in range(n)) / n
               for _ in range(BOOTSTRAPS)]
    return [quantile(samples, .025), quantile(samples, .975)]


def exact_sign_p(differences: list[float], tolerance: float = 1e-15) -> float:
    positive = sum(value > tolerance for value in differences)
    negative = sum(value < -tolerance for value in differences)
    n = positive + negative
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(positive, negative) + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def binomial_cdf(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def clopper_pearson(k: int, n: int, alpha: float = .05) -> list[float]:
    if n <= 0:
        return [float("nan"), float("nan")]
    if k == 0:
        lower = 0.0
    else:
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            upper_tail = 1 - binomial_cdf(k - 1, n, mid)
            if upper_tail > alpha / 2:
                hi = mid
            else:
                lo = mid
        lower = (lo + hi) / 2
    if k == n:
        upper = 1.0
    else:
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if binomial_cdf(k, n, mid) > alpha / 2:
                lo = mid
            else:
                hi = mid
        upper = (lo + hi) / 2
    return [lower, upper]


def holm(pvalues: dict[str, float]) -> dict[str, float]:
    ordered = sorted(pvalues, key=lambda key: (pvalues[key], key))
    m = len(ordered)
    adjusted = {}
    running = 0.0
    for rank, key in enumerate(ordered):
        running = max(running, min(1.0, (m - rank) * pvalues[key]))
        adjusted[key] = running
    return adjusted


def metric_value(condition: dict, metric: str) -> float:
    if metric == "detected":
        return float(condition["z"] > 2.33)
    return float(condition[metric])


def describe(values: list[float]) -> dict:
    return {
        "n": len(values), "mean": statistics.fmean(values),
        "std": statistics.stdev(values) if len(values) > 1 else 0.0,
        "min": min(values), "q25": quantile(values, .25), "median": quantile(values, .5),
        "q75": quantile(values, .75), "q90": quantile(values, .9),
        "q95": quantile(values, .95), "max": max(values),
        "zero": sum(abs(value) <= 1e-15 for value in values),
    }


def paired(rows: list[dict], left: str, right: str, metric: str, label: str) -> dict:
    differences = [metric_value(row["conditions"][left], metric)
                   - metric_value(row["conditions"][right], metric) for row in rows]
    return {
        "n": len(differences), "mean_difference": statistics.fmean(differences),
        "bootstrap_95": bootstrap_mean_ci(differences, label),
        "positive": sum(value > 1e-15 for value in differences),
        "negative": sum(value < -1e-15 for value in differences),
        "zero": sum(abs(value) <= 1e-15 for value in differences),
        "exact_two_sided_p": exact_sign_p(differences),
    }


def stratum(nodes: int) -> str:
    if nodes <= 20:
        return "small_le_20"
    if nodes <= 25:
        return "medium_21_25"
    return "large_ge_26"


def write_json(path: Path, value) -> None:
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def main() -> None:
    for name in ("RESULT.json", "REPORT.md", "MANIFEST.json"):
        if (OUT / name).exists():
            raise FileExistsError(OUT / name)
    source_manifest = json.loads((SOURCE_DIR / "MANIFEST.json").read_text())
    if sha(SOURCE) != source_manifest["result_sha256"]:
        raise ValueError("sealed source result changed")
    source = json.loads(SOURCE.read_text())
    rows = source["rows"]
    if source["status"] != "PASS" or len(rows) != 30 or source["documents_completed"] != 30:
        raise ValueError("sealed n=30 source is incomplete")
    comparisons = {}
    raw_p = {}
    for label, left, right in COMPARISONS:
        comparisons[label] = {}
        for metric in METRICS:
            key = label + ":" + metric
            result = paired(rows, left, right, metric, key)
            comparisons[label][metric] = result
            raw_p[key] = result["exact_two_sided_p"]
    adjusted = holm(raw_p)
    for label, _, _ in COMPARISONS:
        for metric in METRICS:
            key = label + ":" + metric
            comparisons[label][metric]["holm_adjusted_p"] = adjusted[key]
    restoration_fields = {
        "max_abs_max_match_difference": [float(row["restoration"]["max_abs_max_match_difference"]) for row in rows],
        "max_abs_bank_score_difference": [float(row["restoration"]["max_abs_bank_score_difference"]) for row in rows],
        "graph_string_mismatch_units": [float(row["restoration"]["graphs_total"] - row["restoration"]["graphs_equal"]) for row in rows],
        "green_difference": [float(row["restoration"]["green_difference"]) for row in rows],
        "z_difference": [float(row["restoration"]["z_difference"]) for row in rows],
    }
    restoration = {name: describe(values) for name, values in restoration_fields.items()}
    for name, values in restoration_fields.items():
        exact = sum(abs(value) <= 1e-15 for value in values)
        restoration[name]["exact_zero_rate"] = exact / len(values)
        restoration[name]["exact_zero_rate_CP95"] = clopper_pearson(exact, len(values))
    strata = {}
    for label in ("small_le_20", "medium_21_25", "large_ge_26"):
        subset = [row for row in rows if stratum(int(row["conditions"]["original"]["nodes"])) == label]
        strata[label] = {"n": len(subset), "comparisons": {}}
        for comparison, left, right in COMPARISONS:
            strata[label]["comparisons"][comparison] = {
                metric: paired(subset, left, right, metric, "stratum:" + label + ":" + comparison + ":" + metric)
                for metric in ("z", "green_rate", "mean_max_match", "nodes", "edges", "triples")
            } if subset else {}
    result = {
        "schema": "short-text-representation-robustness-v2",
        "status": "PASS", "scope": "sealed n=30 paired association robustness",
        "source_result_sha256": sha(SOURCE), "documents": 30,
        "comparisons": comparisons, "holm_family_size": len(raw_p),
        "restoration_error_distribution": restoration,
        "original_graph_size_strata": {"fixed_boundaries": [20, 25], "exploratory": True, "results": strata},
        "new_parser_calls": 0, "new_detector_calls": 0, "new_scorer_calls": 0,
        "new_provider_calls": 0,
        "claim_boundary": ["association_only", "short_text_n30", "strata_exploratory",
                           "not_unique_mechanism", "not_normal_length"],
    }
    write_json(OUT / "RESULT.json", result)
    lines = [
        "# M2 短文本表示稳健性扩展", "", "终态：PASS。复用密封n=30结果，新增调用均为0。", "",
        "| 比较 | 指标 | 均值差 | bootstrap 95%区间 | 精确p | Holm p |", "|---|---|---:|---:|---:|---:|",
    ]
    for label, _, _ in COMPARISONS:
        for metric in METRICS:
            row = comparisons[label][metric]
            lines.append(f"| {label} | {metric} | {row['mean_difference']:.6g} | "
                         f"[{row['bootstrap_95'][0]:.6g}, {row['bootstrap_95'][1]:.6g}] | "
                         f"{row['exact_two_sided_p']:.6g} | {row['holm_adjusted_p']:.6g} |")
    lines += ["", "恢复误差分布、精确零比例及固定图规模分层见 `RESULT.json`。",
              "分层结果属于探索性分析。A-B同时改变检测单元数；结果只支持短文本中的关联，"
              "不支持唯一机制、正常长度或固定N主张。", ""]
    (OUT / "REPORT.md").write_text("\n".join(lines))
    manifest = {
        "protocol_sha256": sha(PROTOCOL), "script_sha256": sha(Path(__file__)),
        "test_sha256": sha(TEST), "source_manifest_sha256": sha(SOURCE_DIR / "MANIFEST.json"),
        "source_result_sha256": sha(SOURCE), "result_sha256": sha(OUT / "RESULT.json"),
        "report_sha256": sha(OUT / "REPORT.md"),
    }
    write_json(OUT / "MANIFEST.json", manifest)
    print(json.dumps({"status": "PASS", "n": 30, "holm_family": len(raw_p),
                      "strata": {k: v["n"] for k, v in strata.items()}}, indent=2))


if __name__ == "__main__":
    main()
