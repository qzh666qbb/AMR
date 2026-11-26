"""Audit saved short-text A-B-A representations without recomputation."""

from __future__ import annotations

import hashlib
import json
import logging
import statistics
from pathlib import Path

import penman


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "experiments/confirmation_mechanism30"
OUT = ROOT / "experiments/short_text_representation_audit1"
PROTOCOL = OUT / "PROTOCOL.md"
CONDITIONS = ("original", "merged_sentence", "merged_exact_clause")
PENMAN_WARNINGS: list[str] = []


class PenmanWarningCollector(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        if record.levelno >= logging.WARNING:
            PENMAN_WARNINGS.append(record.getMessage())


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def graph_counts(text: str) -> dict[str, int]:
    graph = penman.decode(text)
    return {
        "nodes": len(graph.instances()),
        "edges": len(graph.edges()),
        "attributes": len(graph.attributes()),
        "triples": len(graph.triples),
    }


def mean(values: list[float]) -> float:
    return float(statistics.fmean(values))


def condition_row(saved: dict) -> dict:
    details = saved["details"]
    counts = [graph_counts(item["amr"]) for item in details]
    scores = [float(item["score"]) for item in details]
    return {
        "n": saved["n"],
        "green": saved["green"],
        "green_rate": saved["green_rate"],
        "z": saved["z"],
        "mean_max_match": mean(scores),
        "median_max_match": float(statistics.median(scores)),
        "max_match": max(scores),
        "nodes": sum(x["nodes"] for x in counts),
        "edges": sum(x["edges"] for x in counts),
        "attributes": sum(x["attributes"] for x in counts),
        "triples": sum(x["triples"] for x in counts),
        "graphs_sha256": hashlib.sha256(
            json.dumps([x["amr"] for x in details], separators=(",", ":")).encode()
        ).hexdigest(),
    }


def main() -> None:
    penman_logger = logging.getLogger("penman")
    collector = PenmanWarningCollector()
    penman_logger.addHandler(collector)
    penman_logger.propagate = False
    summary = json.loads((SOURCE / "summary.json").read_text())
    saved_hashes = summary["input_sha256"]
    rows = []
    failures = []
    for index in range(250, 280):
        relative = f"detected/punctuation-c4-validation-{index}.json"
        path = SOURCE / relative
        if not path.is_file() or sha(path) != saved_hashes.get(relative):
            failures.append({"id": index, "reason": "missing_or_sha_changed"})
            continue
        record = json.loads(path.read_text())
        variants = record.get("variants", {})
        if any(name not in variants for name in CONDITIONS):
            failures.append({"id": index, "reason": "condition_missing"})
            continue
        if tuple(variants[name].get("n") for name in CONDITIONS) != (5, 1, 5):
            failures.append({"id": index, "reason": "unit_path_changed"})
            continue
        try:
            condition_rows = {name: condition_row(variants[name]) for name in CONDITIONS}
        except Exception as error:
            failures.append({"id": index, "reason": type(error).__name__})
            continue
        original = variants["original"]["details"]
        restored = variants["merged_exact_clause"]["details"]
        graph_equal = [a["amr"] == b["amr"] for a, b in zip(original, restored)]
        score_diffs = [abs(float(a["score"]) - float(b["score"]))
                       for a, b in zip(original, restored)]
        bank_diffs = [abs(float(x) - float(y)) for a, b in zip(original, restored)
                      for x, y in zip(a["bank_scores"], b["bank_scores"])]
        rows.append({
            "prompt_id": record["record"]["prompt_id"],
            "conditions": condition_rows,
            "restoration": {
                "graphs_equal": sum(graph_equal),
                "graphs_total": len(graph_equal),
                "max_abs_max_match_difference": max(score_diffs),
                "max_abs_bank_score_difference": max(bank_diffs),
                "green_difference": condition_rows["merged_exact_clause"]["green"]
                                    - condition_rows["original"]["green"],
                "z_difference": condition_rows["merged_exact_clause"]["z"]
                                - condition_rows["original"]["z"],
            },
        })

    if failures:
        status = "STOP"
    else:
        status = "PASS"
    aggregate = {}
    for name in CONDITIONS:
        values = [row["conditions"][name] for row in rows]
        aggregate[name] = {
            "documents": len(values),
            "units": sum(x["n"] for x in values),
            "green": sum(x["green"] for x in values),
            "mean_green_rate": mean([x["green_rate"] for x in values]),
            "mean_z": mean([x["z"] for x in values]),
            "mean_unit_max_match": mean([x["mean_max_match"] for x in values]),
            "mean_nodes_per_document": mean([x["nodes"] for x in values]),
            "mean_edges_per_document": mean([x["edges"] for x in values]),
            "mean_triples_per_document": mean([x["triples"] for x in values]),
        }
    restoration = {
        "documents": len(rows),
        "documents_with_all_five_graphs_equal": sum(
            x["restoration"]["graphs_equal"] == 5 for x in rows),
        "equal_graphs": sum(x["restoration"]["graphs_equal"] for x in rows),
        "graphs_total": sum(x["restoration"]["graphs_total"] for x in rows),
        "documents_with_equal_green": sum(x["restoration"]["green_difference"] == 0 for x in rows),
        "documents_with_equal_z": sum(x["restoration"]["z_difference"] == 0 for x in rows),
        "max_abs_max_match_difference": max(
            x["restoration"]["max_abs_max_match_difference"] for x in rows),
        "max_abs_bank_score_difference": max(
            x["restoration"]["max_abs_bank_score_difference"] for x in rows),
    }
    result = {
        "schema": "short-text-representation-audit-v1",
        "status": status,
        "scope": "saved A-B-A representations; descriptive association only",
        "source_summary_sha256": sha(SOURCE / "summary.json"),
        "documents_expected": 30,
        "documents_completed": len(rows),
        "failures": failures,
        "penman_decode_warnings": {
            "count": len(PENMAN_WARNINGS),
            "messages": sorted(set(PENMAN_WARNINGS)),
        },
        "aggregate": aggregate,
        "restoration": restoration,
        "new_parser_calls": 0,
        "new_detector_calls": 0,
        "new_scorer_calls": 0,
        "new_provider_calls": 0,
        "unsupported_claims": [
            "effect_beyond_unit_count",
            "parser_is_unique_cause",
            "whole_graph_normalization_is_primary_cause",
            "normal_length_generalization",
        ],
        "rows": rows,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
    a, b, restored = (aggregate[name] for name in CONDITIONS)
    report = f"""# 短文本表示变化审计报告

终态：{status}。30篇输入全部按既有 SHA256 复核，本次没有新增解析、检测、
S2Match 或 provider 调用。

| 条件 | 文档 | 单元 | 命中 | 平均命中率 | 平均z | 单元最大匹配均值 | 每篇平均节点 | 每篇平均边 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 原始 A | {a['documents']} | {a['units']} | {a['green']} | {a['mean_green_rate']:.4f} | {a['mean_z']:.4f} | {a['mean_unit_max_match']:.4f} | {a['mean_nodes_per_document']:.2f} | {a['mean_edges_per_document']:.2f} |
| 合并 B | {b['documents']} | {b['units']} | {b['green']} | {b['mean_green_rate']:.4f} | {b['mean_z']:.4f} | {b['mean_unit_max_match']:.4f} | {b['mean_nodes_per_document']:.2f} | {b['mean_edges_per_document']:.2f} |
| 精确恢复 A' | {restored['documents']} | {restored['units']} | {restored['green']} | {restored['mean_green_rate']:.4f} | {restored['mean_z']:.4f} | {restored['mean_unit_max_match']:.4f} | {restored['mean_nodes_per_document']:.2f} | {restored['mean_edges_per_document']:.2f} |

A' 与 A 的逐篇命中数相同 {restoration['documents_with_equal_green']}/30，z值相同
{restoration['documents_with_equal_z']}/30；五张归一化图全部逐字相同
{restoration['documents_with_all_five_graphs_equal']}/30，逐单元图相同
{restoration['equal_graphs']}/{restoration['graphs_total']}。最大模板分数绝对差上界为
{restoration['max_abs_max_match_difference']:.12g}，完整 Bank 分数绝对差上界为
{restoration['max_abs_bank_score_difference']:.12g}。

结果说明表示、模板匹配、命中和检测结果随保存的句界条件共同变化，并在精确恢复
后回到原值。A 与 B 的检测单元数同时从5变为1，因此本审计不能区分单元数路径和
解析器/匹配路径，也不支持唯一原因、主要原因或正常长度外推。

图计数解码记录到 {len(PENMAN_WARNINGS)} 条 Penman 警告；警告保留在结果文件中，
不影响原始保存图、分数、命中和 z 值。
"""
    (OUT / "REPORT.md").write_text(report)
    manifest = {
        "protocol_sha256": sha(PROTOCOL),
        "script_sha256": sha(Path(__file__)),
        "source_summary_sha256": sha(SOURCE / "summary.json"),
        "result_sha256": sha(OUT / "RESULT.json"),
        "report_sha256": sha(OUT / "REPORT.md"),
    }
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
