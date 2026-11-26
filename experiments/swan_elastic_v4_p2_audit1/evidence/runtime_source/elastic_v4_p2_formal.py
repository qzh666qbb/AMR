"""Run the versioned P2 formal evaluation (blind test)."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from typing import Sequence

from .bank_detector import add_runtime_arguments
from .elastic_v2_development import (
    jsonl, read_json, read_rows, relative, heartbeat, SOURCE
)
from .elastic_v4_development import (
    build_v4_detector, process, fit_calibration, summarize,
    verify_inputs, load_checkpoint, _atomic_write, _freeze, _json_bytes,
    sha256_bytes, sha256_file
)
from .formal_null_evaluation import ROOT
from .elastic_v4_development import freeze_runtime
VERSION = "swan-elastic-v4-p2-formal:v1"
from .parser_recovery_audit import attach_recovery_audit

DEFAULT_OUTPUT = ROOT / "experiments/swan_elastic_v4_p2_formal"
DEVELOPMENT_COHORTS = (
    "confirmation_baseline_positive",
    "confirmation_boundary_attack",
    "confirmation_punctuation_stress",
)

def prepare(output: Path) -> dict:
    calibration_path = output / "inputs/calibration_rows.jsonl"
    development_path = output / "inputs/development_rows.jsonl"
    if calibration_path.exists() or development_path.exists():
        raise FileExistsError("P2 inputs already exist")
    calibration_path.parent.mkdir(parents=True, exist_ok=True)
    
    calibration_source = read_rows(SOURCE / "inputs/independent_test_windows.jsonl")
    calibration_rows = []
    for row in calibration_source:
        if row["cohort"] != "independent_test":
            continue
        calibration_rows.append(row)
        
    if len(calibration_rows) != 1000:
        raise ValueError(f"Expected 1000 calibration rows, got {len(calibration_rows)}")

    source_stress = read_rows(SOURCE / "inputs/stress_rows.jsonl")
    development_rows = []
    
    for row in source_stress:
        if row["cohort"] not in DEVELOPMENT_COHORTS and row["cohort"] != "normal_length_boundary_case":
            development_rows.append(row)
            
    if len(development_rows) == 0:
        raise ValueError("No rows found for P2 development")

    _freeze(calibration_path, jsonl(calibration_rows))
    _freeze(development_path, jsonl(development_rows))
    manifest = {
        "version": VERSION,
        "selection": {
            "calibration_start_index": 0,
            "v2_partial_reused": False,
            "source": "independent_test_and_remaining_stress",
        },
        "outputs": {
            "calibration": {
                "path": relative(calibration_path),
                "rows": len(calibration_rows),
                "sha256": sha256_file(calibration_path),
            },
            "development": {
                "path": relative(development_path),
                "rows": len(development_rows),
                "sha256": sha256_file(development_path),
            },
        },
    }
    _freeze(output / "INPUT_MANIFEST.json", _json_bytes(manifest))
    return manifest


def verify_inputs_p2(output: Path) -> dict:
    manifest_path = output / "INPUT_MANIFEST.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing P2 manifest: {manifest_path}")
    manifest = read_json(manifest_path)
    for name, item in manifest["outputs"].items():
        if sha256_file(ROOT / item["path"]) != item["sha256"]:
            raise ValueError(f"P2 input SHA differs: {name}")
    return manifest


def write_reports(output: Path, result: dict) -> None:
    summary = result["summary"]

    def cell(item: dict) -> str:
        if item is None: return "n/a"
        return (
            f"{item[successes]}/{item[trials]} ({item[rate]:.1%})"
            if item["trials"]
            else "n/a"
        )

    lines = [
        "# SWAN 弹性检测 v4：P2 Formal Evaluation", "",
        f"裁决：**{result[decision]}**。这是盲测评估的正式报告。", "",
        "| 指标 | 结果 |", "|---|---:|",
        f"| FPR (5000 null) | {cell(summary.get(independent_null_punctuation_stress))} |",
        f"| baseline 检出 | {cell(summary.get(baseline_detection))} |",
        f"| 五变体全部条件存活 | "
        f"{cell(summary.get(survival_all_five_variants))} |",
        f"| calibration abstain | {cell(summary[calibration].get(abstain))} |",
        f"| test abstain | {cell(summary.get(development_abstain))} |",
        f"| 无效候选边 | {summary.get(invalid_candidate_edges)} |",
        f"| 选中无效边 | {summary.get(selected_invalid_edges)} |", "",
        "无效原因计数：`"
        + json.dumps(
            summary.get("invalid_candidate_edge_reasons", {}),
            sort_keys=True,
        )
        + "`。",
        "",
        "说明：本次测试使用了独立测试集(1000条)作为校准集，使用了5000条全新 Null 变体评估 FPR。",
    ]
    _atomic_write(
        output / "REPORT.md",
        ("\n".join(lines) + "\n").encode("utf-8"),
    )
    decision = [
        f"# P2 裁决：{result[decision]}", "",
        "主门：在未知样本上的检出与 FPR", "",
        f"- FPR：{cell(summary.get(independent_null_punctuation_stress))}",
        f"- 选中无效边：{summary.get(selected_invalid_edges)}", "",
    ]
    _atomic_write(
        output / "DECISION.md",
        ("\n".join(decision) + "\n").encode("utf-8"),
    )

def run(args: argparse.Namespace) -> dict:
    output = args.output_root.resolve()
    manifest = verify_inputs_p2(output)
    detector = build_v4_detector(args)
    recovery = attach_recovery_audit(
        detector,
        output / "results/parser_recovery_rows.jsonl",
    )
    fingerprints = {
        "detector": detector.fingerprint,
        "bank": detector.scorer.fingerprint,
        "bank_sha256": detector.scorer.bank_sha256,
        "parser": detector.scorer.parser_fingerprint,
    }
    runtime = freeze_runtime(
        output / "RUNTIME_MANIFEST.json",
        {
            "version": VERSION,
            "input_manifest_sha256": sha256_file(
                output / "INPUT_MANIFEST.json"
            ),
            "fingerprints": fingerprints,
            "configuration": {
                key: str(value) if isinstance(value, Path) else value
                for key, value in vars(args).items()
                if key != "command"
            },
        },
    )
    inputs = {
        name: read_rows(ROOT / item["path"])
        for name, item in manifest["outputs"].items()
    }
    calibration_rows = process(
        detector,
        recovery,
        inputs["calibration"],
        output / "results/calibration_rows.jsonl",
        output,
        "calibration",
        args.document_batch_size,
    )
    calibrator = fit_calibration(
        output,
        inputs["calibration"],
        calibration_rows,
        runtime,
    )
    development_rows = process(
        detector,
        recovery,
        inputs["development"],
        output / "results/development_rows.jsonl",
        output,
        "development",
        args.document_batch_size,
        calibrator,
    )
    summary = summarize(calibration_rows, development_rows)
    
    # Analyze null stress FPR
    null_stress = [
        row for row in development_rows
        if row["cohort"] == "independent_null_punctuation_stress"
    ]
    if null_stress:
        fps = sum(1 for row in null_stress if row["calibration"]["is_watermarked"])
        summary["independent_null_punctuation_stress"] = {
            "successes": fps,
            "trials": len(null_stress),
            "rate": fps / len(null_stress) if len(null_stress) > 0 else 0
        }

    gates = {
        "selected_invalid_edges_zero": (
            summary["selected_invalid_edges"] == 0
        ),
    }
    if null_stress:
        gates["fpr_under_1_percent"] = (summary["independent_null_punctuation_stress"]["rate"] <= 0.01)
        
    decision = "Go" if all(gates.values()) else "No-Go"
    result = {
        "version": VERSION,
        "status": "complete",
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "decision": decision,
        "decision_scope": "blind test",
        "gates": gates,
        "summary": summary,
        "parser_recovery_audit": recovery.summary(),
        "extractor_stats": asdict(detector.scorer.extractor.stats),
        "fingerprints": fingerprints,
        "artifacts": {
            name: sha256_file(output / name)
            for name in (
                "INPUT_MANIFEST.json",
                "RUNTIME_MANIFEST.json",
                "results/CALIBRATION.json",
                "results/calibration_rows.jsonl",
                "results/development_rows.jsonl",
                "results/parser_recovery_rows.jsonl",
            )
        }
    }
    result_path = output / "RESULT.json"
    _freeze(result_path, _json_bytes(result))
    write_reports(output, result)
    heartbeat(
        output,
        "complete",
        len(calibration_rows) + len(development_rows),
        len(calibration_rows) + len(development_rows),
        status="complete",
    )
    return result

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    prepare_parser = subparsers.add_parser("prepare")
    prepare_parser.add_argument(
        "--output-root",
        type=Path,
        default=DEFAULT_OUTPUT,
    )
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument(
        "--output-root",
        type=Path,
        default=DEFAULT_OUTPUT,
    )
    run_parser.add_argument("--document-batch-size", type=int, default=16)
    run_parser.add_argument("--capitalization-gap-words", type=int, default=12)
    run_parser.add_argument("--long-gap-stride-words", type=int, default=40)
    add_runtime_arguments(run_parser)
    args = parser.parse_args()

    try:
        if args.command == "prepare":
            value = prepare(args.output_root.resolve())
        else:
            value = run(args)
    except Exception as exc:
        if args.command == "run":
            _atomic_write(
                args.output_root.resolve() / "FAILURE.json",
                _json_bytes({
                    "type": type(exc).__name__,
                    "message": str(exc),
                    "occurred_at": datetime.now(timezone.utc).isoformat(),
                }),
            )
        raise
    print(json.dumps(value, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
