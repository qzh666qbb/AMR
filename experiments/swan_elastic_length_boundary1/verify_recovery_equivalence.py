"""Compare original and instrumented parser on a fixed original request batch."""
import argparse
import json
from pathlib import Path

from src.core.bank_detector import add_runtime_arguments, build_detector
from src.core.formal_null_evaluation import _atomic_write, _json_bytes, sha256_file
from src.core.length_boundary_validation import FORMAL, ROOT, read_rows
from src.core.parser_recovery_audit import attach_recovery_audit, bytes_sha, parse_with_recovery_audit
from src.core.sqlite_cache import normalize_text


parser = argparse.ArgumentParser()
add_runtime_arguments(parser)
parser.add_argument("--evidence-output", type=Path, required=True)
args = parser.parse_args()
detector = build_detector(args)
source = ROOT / "experiments/swan_elastic_length_boundary1"
inputs = read_rows(source / "inputs/calibration_windows.jsonl")[:16]
spans = list(dict.fromkeys(
    normalize_text(edge.span_text) for row in inputs
    for edge in detector.builder.build_lattice(row["window"]).edges
))[:args.request_batch_size]
base = detector.scorer.extractor.backend
import amrlib.models.parse_xfm.inference as inference_module

original = base.parse_batch(spans)
audited, audit = parse_with_recovery_audit(base._load(), spans, inference_module)
if original != audited:
    raise RuntimeError("Instrumentation changed real model/parser output")
recovery = attach_recovery_audit(detector, args.evidence_output.parent / "smoke_recovery_rows.jsonl")
detector.scorer.prepare(spans)
old_rows = read_rows(source / "results/calibration_rows.jsonl")[:16]
comparisons = []
for source_row, old in zip(inputs, old_rows):
    result = detector.detect(source_row["window"])
    saved = old["detection"]
    delta = abs(result.statistic - saved["statistic"])
    if delta > 1e-12 or result.unit_count != saved["unit_count"]:
        raise RuntimeError("Fixed old-prefix detector replay differs")
    comparisons.append({
        "window_sha256": source_row["window_sha256"], "statistic_delta": delta,
        "unit_count_equal": result.unit_count == saved["unit_count"],
    })
payload = {
    "status": "pass", "span_count": len(spans),
    "original_vs_instrumented_amr_byte_equal": True,
    "output_sha256": [bytes_sha(g) for g in original],
    "fixed_document_replays": comparisons,
    "recovery_summary": recovery.summary(),
    "original_calibration_sha256": sha256_file(FORMAL / "results/CALIBRATION.json"),
}
_atomic_write(args.evidence_output, _json_bytes(payload))
print(json.dumps(payload))
