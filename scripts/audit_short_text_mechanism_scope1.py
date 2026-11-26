"""Freeze the supported scope of the existing short-text A-B-A evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "experiments/confirmation_mechanism30/summary.json"
OUT = ROOT / "experiments/short_text_mechanism_scope1"
PROTOCOL = OUT / "PROTOCOL.md"


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    summary = json.loads(SOURCE.read_text())
    expected = summary["input_sha256"]
    mismatches = []
    for name, digest in expected.items():
        if name == "analysis_script":
            path = ROOT / "scripts/analyze_confirmation_mechanism.py"
        elif name.startswith(("experiments/", "scripts/")):
            path = ROOT / name
        else:
            path = SOURCE.parent / name
        if not path.is_file() or sha(path) != digest:
            mismatches.append(name)

    fixed = summary["punctuation_control"]["fixed_2_33"]
    calibrated = summary["punctuation_control"]["calibrated"]
    rows = summary["rows"]["punctuation"]
    checks = {
        "source_status_complete_verified": summary["status"] == "complete_verified",
        "all_saved_inputs_sha256_match": not mismatches,
        "punctuation_rows_30": len(rows) == 30,
        "all_unit_counts_are_5_1_5": all(
            (row["original_n"], row["merged_sentence_n"], row["merged_exact_clause_n"])
            == (5, 1, 5) for row in rows
        ),
        "fixed_escape_pattern_is_1_30_1": (
            fixed["escape_rates"]["original"]["count"],
            fixed["escape_rates"]["merged_sentence"]["count"],
            fixed["escape_rates"]["merged_exact_clause"]["count"],
        ) == (1, 30, 1),
        "calibrated_escape_pattern_is_1_30_1": (
            calibrated["escape_rates"]["original"]["count"],
            calibrated["escape_rates"]["merged_sentence"]["count"],
            calibrated["escape_rates"]["merged_exact_clause"]["count"],
        ) == (1, 30, 1),
        "exact_recovery_restores_each_saved_z": all(
            row["original_z"] == row["merged_exact_clause_z"] for row in rows
        ),
    }
    result = {
        "schema": "short-text-mechanism-scope-audit-v1",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "mismatched_inputs": mismatches,
        "source_summary_sha256": sha(SOURCE),
        "n": 30,
        "word_range": [17, 46],
        "unit_path": [5, 1, 5],
        "fixed_escape_counts": [1, 30, 1],
        "calibrated_escape_counts": [1, 30, 1],
        "mcnemar_exact_two_sided_p": fixed["original_to_merged"]["mcnemar_exact_two_sided_p"],
        "supported_claim": "short_text_sentence_boundary_interface_dependence",
        "unsupported_claims": [
            "normal_length_generalization",
            "effect_beyond_unit_count",
            "parser_is_unique_cause",
            "whole_graph_normalization_is_primary_cause",
            "deployment_defense",
        ],
        "new_parser_calls": 0,
        "new_detector_calls": 0,
        "new_provider_calls": 0,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
    report = f"""# 短文本句界机制范围审计

终态：{result['status']}。

现有30篇短文本的词元不变 A-B-A 证据经输入 SHA256 复核：检测逃逸计数为
`1/30 -> 30/30 -> 1/30`，检测单元数为 `5 -> 1 -> 5`，原始与精确恢复后的
逐篇 z 值完全相同；原始到合并条件的精确 McNemar 双侧 p 值为
`{result['mcnemar_exact_two_sided_p']:.12g}`。

该证据支持短文本范围内的句界接口依赖。正常长度外推、超出检测单元数的效应、
解析器唯一归因、整图归一化主因和部署防御均不在支持范围内。

本次仅复核既有密封结果，没有新增 parser、detector 或 provider 调用。
"""
    (OUT / "REPORT.md").write_text(report)
    manifest = {
        "protocol_sha256": sha(PROTOCOL),
        "audit_script_sha256": sha(Path(__file__)),
        "source_summary_sha256": sha(SOURCE),
        "result_sha256": sha(OUT / "RESULT.json"),
        "report_sha256": sha(OUT / "REPORT.md"),
    }
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
