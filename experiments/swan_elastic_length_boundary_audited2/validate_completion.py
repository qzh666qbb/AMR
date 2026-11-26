"""Read-only completion checks separate from the frozen scoring implementation."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.core.formal_null_evaluation import _audit_summary, sha256_file
from src.core.lattice_builder import LatticeBuilder
from src.core.length_boundary_validation import FORMAL, audit, read_json, read_rows
from src.core.null_calibration import EmpiricalNullCalibrator
from src.core.parser_recovery_audit import AUDIT_VERSION
from src.core.sqlite_cache import normalize_text, text_sha256


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_calibration(artifact, legacy, short_rows, old_rows):
    short = sorted(row["detection"]["statistic"] for row in short_rows)
    require(artifact["bucket_statistics"]["words-000-080"] == short,
            "Short calibration bucket differs from saved calibration rows")
    for label, _, _ in EmpiricalNullCalibrator(legacy).bins:
        if label != "words-000-080":
            require(artifact["bucket_statistics"][label]
                    == legacy["bucket_statistics"][label],
                    f"Original length bucket changed: {label}")
    combined = sorted(short + [row["detection"]["statistic"] for row in old_rows])
    require(artifact["global_statistics"] == combined,
            "Global Null is not exactly old plus short calibration")
    require(artifact["sample_count"] == len(combined),
            "Extended calibration sample count differs")
    require(artifact["extension_provenance"]["test_used_for_fitting"] is False,
            "Calibration provenance permits test fitting")


def recovery_summary(rows, parser_fingerprint):
    records = {}
    for row in rows:
        require(row["version"] == AUDIT_VERSION
                and row["parser_fingerprint"] == parser_fingerprint,
                "Recovery journal version or parser differs")
        old = records.get(row["text_sha256"])
        if old is not None:
            strip_time = lambda item: {k: v for k, v in item.items() if k != "recorded_at"}
            require(strip_time(old) == strip_time(row), "Conflicting duplicate recovery record")
        attempts = row["attempts"]
        selected = row["selected_beam"]
        require([attempt["beam_index"] for attempt in attempts] == list(range(selected + 1)),
                "Recovery attempt order differs from original beam selection")
        accepted = [attempt for attempt in attempts if attempt["accepted"]]
        require(len(accepted) == 1 and accepted[0]["beam_index"] == selected,
                "Recovery journal lacks a unique selected beam")
        span_index = accepted[0]["span_index"]
        require(all(attempt["span_index"] == span_index for attempt in attempts),
                "Recovery attempts belong to different input Spans")
        require(all(event["span_index"] == span_index
                    and (event["beam_index"] is None or 0 <= event["beam_index"] <= selected)
                    for event in row["events"]), "Unbound or invalid recovery event")
        records[row["text_sha256"]] = row
    events = [event for row in records.values() for event in row["events"]]
    summary = {
        "version": AUDIT_VERSION,
        "unique_spans": len(records),
        "spans_with_events": sum(bool(row["events"]) for row in records.values()),
        "warning_events": sum(event["level"] == "WARNING" for event in events),
        "error_events": sum(event["level"] in ("ERROR", "CRITICAL") for event in events),
        "spans_with_error_events": sum(
            any(event["level"] in ("ERROR", "CRITICAL") for event in row["events"])
            for row in records.values()),
        "spans_with_selected_beam_errors": sum(
            any(event["level"] in ("ERROR", "CRITICAL")
                and event["beam_index"] == row["selected_beam"] for event in row["events"])
            for row in records.values()),
        "fallback_beam_spans": sum(row["selected_beam"] > 0 for row in records.values()),
    }
    return records, summary


def verify_cache(cache_path, parser_fingerprint, records, expected_spans):
    require(cache_path.is_file(), "AMR cache is missing")
    uri = cache_path.resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(uri, uri=True) as connection:
        rows = connection.execute(
            "SELECT text_sha256, normalized_text, amr, graph_valid, roundtrip_valid "
            "FROM amr_records WHERE parser_fingerprint=?", (parser_fingerprint,),
        )
        cache = {row[0]: row[1:] for row in rows}
    for digest, text in expected_spans.items():
        require(digest in records and digest in cache, "Candidate Span lacks journal or cache")
        cached_text, amr, graph_valid, roundtrip_valid = cache[digest]
        require(cached_text == text and graph_valid == roundtrip_valid == 1,
                "Cache text or PENMAN validity differs")
        require(hashlib.sha256(amr.encode()).hexdigest() == records[digest]["amr_output_sha256"],
                "Recovery journal output hash differs from cached AMR")
        graph = "\n".join(amr.splitlines()[1:]) if amr.startswith("# ::snt ") else amr
        selected = next(attempt for attempt in records[digest]["attempts"] if attempt["accepted"])
        require(hashlib.sha256(graph.encode()).hexdigest() == selected["graph_sha256"],
                "Selected beam graph differs from cached AMR")
    return len(expected_spans)


def validate(output, cache_path):
    core_audit = audit(output)
    result = read_json(output / "results/RESULT.json")
    runtime = read_json(output / "RUNTIME_MANIFEST.json")
    manifest = read_json(output / "INPUT_MANIFEST.json")
    require(result["status"] == "complete", "Result is incomplete")
    for name, digest in runtime["code_sha256"].items():
        require(sha256_file(ROOT / "src/core" / name) == digest, f"Frozen code changed: {name}")
    require(result["fingerprints"] == runtime["fingerprints"], "Runtime/result fingerprints differ")
    cohorts = {
        key: read_rows(output / "results" / filename)
        for key, filename in (
            ("calibration", "calibration_rows.jsonl"),
            ("independent_test", "independent_test_rows.jsonl"),
            ("stress", "stress_rows.jsonl"),
        )
    }
    original = read_json(FORMAL / "results/CALIBRATION.json")
    extended = read_json(output / "results/CALIBRATION.json")
    verify_calibration(extended, original, cohorts["calibration"],
                       read_rows(FORMAL / "results/calibration_rows.jsonl"))
    provenance = extended["extension_provenance"]
    for field, path in (
        ("original_calibration_sha256", FORMAL / "results/CALIBRATION.json"),
        ("input_manifest_sha256", output / "INPUT_MANIFEST.json"),
        ("runtime_manifest_sha256", output / "RUNTIME_MANIFEST.json"),
        ("short_calibration_rows_sha256", output / "results/calibration_rows.jsonl"),
    ):
        require(provenance[field] == sha256_file(path), f"Calibration provenance differs: {field}")
    require(result["original_calibration_sha256"] == sha256_file(FORMAL / "results/CALIBRATION.json"),
            "Original calibration hash differs")
    expected_spans = {}
    config = runtime["configuration"]
    builder = LatticeBuilder(max_boundary_hops=config["max_boundary_hops"],
                             max_span_words=config["max_span_words"])
    for key, rows in cohorts.items():
        inputs = read_rows(ROOT / manifest["outputs"][key]["path"])
        for source, row in zip(inputs, rows):
            text = source["text"] if key == "stress" else source["window"]
            require(row["word_count"] == source["word_count"] == len(text.split()),
                    "Input/output word counts differ")
            lattice = builder.build_lattice(text)
            normalized = {normalize_text(edge.span_text) for edge in lattice.edges}
            require(row["candidate_edges"] == len(lattice.edges)
                    and row["unique_candidate_spans"] == len(normalized)
                    and row["penman_audit"]["span_records"] == len(normalized),
                    "Lattice and saved Span denominators differ")
            expected_spans.update({text_sha256(span): span for span in normalized})
            detection = row["detection"]
            require(detection["unit_count"] == len(detection["units"]), "Detection unit count differs")
            count = detection["unit_count"]
            require(math.isclose(detection["statistic"],
                                 detection["raw_utility"] / math.sqrt(count),
                                 rel_tol=0, abs_tol=1e-12), "Saved normalized statistic differs")
    recomputed_penman = {key: _audit_summary(rows) for key, rows in cohorts.items()}
    require(recomputed_penman == result["penman_audit"], "Saved PENMAN aggregate differs")
    records, summary = recovery_summary(
        read_rows(output / "results/parser_recovery_rows.jsonl"), runtime["fingerprints"]["parser"])
    require(set(records) == set(expected_spans), "Recovery journal candidate coverage differs")
    require(summary == result["parser_recovery_audit"], "Saved recovery aggregate differs")
    cache_spans = verify_cache(cache_path, runtime["fingerprints"]["parser"], records, expected_spans)
    engineering = (result["summary"]["calibration"]["engineering_go"]
                   and summary["spans_with_selected_beam_errors"] == 0)
    require(engineering == result["overall_engineering_go"], "Joint Go/No-Go differs")
    return {
        "status": "pass", "new_model_calls": 0, "core_audit": core_audit,
        "validated_cache_spans": cache_spans, "calibration_buckets_preserved": True,
        "parser_recovery_audit": summary, "overall_engineering_go": engineering,
        "stress_cohort_counts": dict(Counter(row["cohort"] for row in cohorts["stress"])),
        "validator_sha256": sha256_file(Path(__file__)),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--cache-db", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(validate(args.output_root.resolve(), args.cache_db.resolve()), indent=2))
