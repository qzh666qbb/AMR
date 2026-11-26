"""Alignment-only successor for the completed formal5 generation."""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path("/workspace/swan-elastic-reconstruct")
PARENT = ROOT / "normal_formal5_runtime"
ALIGNMENT = ROOT / "atomic_alignment_completion2_runtime"
LOCK = ROOT / "parser_repair_successors1_20261103/gpu.lock"


def sha(path):
    result = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024**2), b""):
            result.update(block)
    return result.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def atomic(path, payload):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def run():
    sys.path[:0] = [str(PARENT / "private/code"), str(PARENT / "private/code/scripts")]
    import run_swan_normal_completion1 as normal
    import swan_normal_alignment1 as alignment
    from swan_final1_common import freeze
    terminal = read(PARENT / "TERMINAL.json")
    assert terminal["status"] == "NULL_GENERATION_COMPLETE_MISSING_RETAINED"
    assert terminal["result_sha256"] == sha(PARENT / "RESULT.json")
    assert terminal["audit_sha256"] == sha(PARENT / "AUDIT.json")
    formal2 = Path(read(PARENT / "SOURCE_REFERENCE.json")["root"])
    original = Path(read(formal2 / "SOURCE_REFERENCE.json")["root"])
    source_seal = read(original / "MAIN_GENERATION_SEAL.json")
    for name, expected in source_seal["files"].items():
        assert sha(PARENT / name) == expected
    if not (PARENT / "MAIN_GENERATION_SEAL.json").exists():
        normal.file_seal(PARENT, PARENT / "MAIN_GENERATION_SEAL.json",
                         [PARENT / name for name in source_seal["files"]])
    normal.verify(PARENT)
    normal.verify_seal(PARENT, PARENT / "MAIN_GENERATION_SEAL.json")
    normal.verify_seal(PARENT, PARENT / "LLM_NULL_GENERATION_SEAL.json")
    atomic(PARENT / "alignment/SUCCESSOR6.json", {
        "version": "formal-alignment/successor6-parent-path-repair",
        "formal5_terminal_sha256": sha(PARENT / "TERMINAL.json"),
        "main_generation_parent": str(original),
        "main_generation_seal_sha256": sha(PARENT / "MAIN_GENERATION_SEAL.json"),
        "old_halt_preserved": True,
    })
    alignment.run(PARENT, ROOT, ALIGNMENT)
    meta = read(PARENT / "alignment/private/METADATA.json")
    pred = read(PARENT / "alignment/private/PREDICTIONS.json")
    fitted = read(PARENT / "alignment/MACHINE_CALIBRATION.json")
    choice = read(PARENT / "alignment/BASELINE_SELECTION.json")["selected_family"]
    rows = alignment.endpoint_rows(pred, meta, choice)
    from swan_atomic_calibration1 import reject, binomial
    coverage = {}
    for kind in ("human", "llm"):
        coverage[kind] = {}
        for condition in normal.CONDITIONS:
            selected = [r for r in rows if r["kind"] == kind and r["role"] == "null_test"
                        and r["condition"] == condition]
            coverage[kind][condition] = {}
            for arm in fitted["arms"]:
                available = [r for r in selected if r["scores"][arm] is not None]
                hits = sum(reject(r["scores"][arm], fitted["thresholds"][arm]) for r in available)
                coverage[kind][condition][arm] = {
                    "full_n": len(selected), "available_n": len(available),
                    "unavailable_n": len(selected) - len(available),
                    "conditional_available_FPR": binomial(hits, len(available), .05 / 24)
                    if available else None,
                }
    result = read(PARENT / "alignment/RESULT.json")
    assert result["FPR_simultaneous_test_count"] == 24
    freeze(PARENT / "alignment/COVERAGE_AND_INFERENCE.json", {
        "coverage": coverage, "machine_result_sha256": sha(PARENT / "alignment/RESULT.json"),
        "generation_result_sha256": sha(PARENT / "RESULT.json"),
        "independent_human_A2": False, "independent_quality": False,
    })
    atomic(PARENT / "alignment/SUCCESSOR6_TERMINAL.json", {
        "status": "SUCCESS",
        "result_sha256": sha(PARENT / "alignment/RESULT.json"),
        "audit_sha256": sha(PARENT / "alignment/AUDIT.json"),
        "coverage_sha256": sha(PARENT / "alignment/COVERAGE_AND_INFERENCE.json"),
    })


if __name__ == "__main__":
    with LOCK.open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        try:
            run()
        except Exception as exc:
            target = PARENT / "alignment/SUCCESSOR6_HALT.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            atomic(target, {"reason_type": type(exc).__name__})
            raise
