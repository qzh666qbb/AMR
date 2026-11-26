from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Dict, Iterable, Sequence


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.core.elastic_v2 import ElasticBoundaryProposerV2
from src.core.lattice_builder import LatticeBuilder


VERSION = "swan-elastic-v2-preflight:v1"
OUTPUT_ROOT = ROOT / "experiments/swan_elastic_v2_preflight1"
STRESS_INPUT = (
    ROOT
    / "experiments/swan_elastic_length_boundary_audited2"
    / "inputs/stress_rows.jsonl"
)
NULL_INPUT = (
    ROOT
    / "experiments/swan_elastic_length_boundary_audited2"
    / "inputs/independent_test_windows.jsonl"
)
EXPECTED_SHA256 = {
    str(STRESS_INPUT.relative_to(ROOT)): (
        "6570ae7b5c91542eead1b4873143ddc1ebf2ac5bae5711416bc351e61fda1d77"
    ),
    str(NULL_INPUT.relative_to(ROOT)): (
        "978028bba9a9b31806556156e2d4c3ce706c9fa30102cd96f30ec41199006e2d"
    ),
}
VARIANTS = (
    "semicolon_all",
    "semicolon_pairs",
    "comma_all",
    "newline_all",
    "space_all",
)
LEXICAL_RE = re.compile(r"\w+(?:['’-]\w+)*", re.UNICODE)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_rows(path: Path) -> list:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def lexical_tokens(text: str) -> tuple:
    return tuple(LEXICAL_RE.findall(text))


def hard_boundary_token_indices(text: str) -> set:
    boundaries = LatticeBuilder(
        include_soft_boundaries=False
    ).candidate_boundaries(text)
    indices = set()
    count = 0
    pairs = tuple(zip(boundaries, boundaries[1:]))
    for left, right in pairs[:-1]:
        unit = text[left.char_offset:right.char_offset]
        count += len(lexical_tokens(unit))
        indices.add(count)
    return indices


def proposed_boundary_token_indices(text: str, offsets: Iterable[int]) -> set:
    tokens = tuple(LEXICAL_RE.finditer(text))
    return {
        sum(token.end() <= offset for token in tokens)
        for offset in offsets
    }


def has_complete_path(node_count: int, edges: Sequence) -> bool:
    reachable = {0}
    for node in range(node_count):
        if node not in reachable:
            continue
        reachable.update(edge.end for edge in edges if edge.start == node)
    return node_count - 1 in reachable


def rate(successes: int, trials: int) -> dict:
    return {
        "successes": successes,
        "trials": trials,
        "rate": successes / trials if trials else None,
    }


def ratio(numerator: int, denominator: int) -> dict:
    return {
        "v2_candidate_edges": numerator,
        "repeated_v1_source_edges": denominator,
        "ratio": numerator / denominator,
    }


def verify_inputs() -> dict:
    actual = {}
    for relative, expected in EXPECTED_SHA256.items():
        path = ROOT / relative
        digest = sha256_file(path)
        if digest != expected:
            raise ValueError(f"Input SHA256 mismatch: {relative}")
        actual[relative] = digest
    return actual


def evaluate() -> dict:
    inputs = verify_inputs()
    rows = read_rows(STRESS_INPUT)
    null_rows = read_rows(NULL_INPUT)
    proposer = ElasticBoundaryProposerV2(
        max_boundary_hops=3,
        max_span_words=80,
        capitalization_gap_words=12,
        long_gap_stride_words=40,
    )
    legacy = LatticeBuilder(max_boundary_hops=3, max_span_words=80)

    positives = {
        row["group_id"]: row
        for row in rows
        if row["cohort"] == "confirmation_baseline_positive"
    }
    positive_variants = [
        row
        for row in rows
        if row["cohort"] == "confirmation_punctuation_stress"
    ]
    null_sources = {row["allocation_id"]: row for row in null_rows}
    null_variants = [
        row
        for row in rows
        if row["cohort"] == "independent_null_punctuation_stress"
    ]

    if len(positives) != 30 or len(positive_variants) != 150:
        raise ValueError("Unexpected positive development input cardinality")
    if len(null_sources) != 1000 or len(null_variants) != 5000:
        raise ValueError("Unexpected Null diagnostic input cardinality")
    if Counter(row["variant_id"] for row in positive_variants) != Counter(
        {variant: 30 for variant in VARIANTS}
    ):
        raise ValueError("Positive variant cardinality mismatch")
    if Counter(row["variant_id"] for row in null_variants) != Counter(
        {variant: 1000 for variant in VARIANTS}
    ):
        raise ValueError("Null variant cardinality mismatch")

    truth = {
        group_id: hard_boundary_token_indices(row["text"])
        for group_id, row in positives.items()
    }
    recovery = defaultdict(lambda: [0, 0])
    lexical_checks = 0
    complete_paths = 0
    positive_v2_edges = 0
    misses: Dict[str, list] = defaultdict(list)

    for row in positive_variants:
        group_id = row["group_id"]
        source = positives.get(group_id)
        if source is None:
            raise ValueError(f"Positive variant lacks source: {group_id}")
        if lexical_tokens(row["text"]) != lexical_tokens(source["text"]):
            raise ValueError(f"Positive lexical sequence mismatch: {row['row_id']}")
        lexical_checks += 1
        lattice = proposer.build_lattice(row["text"])
        complete = has_complete_path(lattice.node_count, lattice.edges)
        complete_paths += int(complete)
        positive_v2_edges += len(lattice.edges)
        proposed = proposed_boundary_token_indices(
            row["text"],
            (boundary.char_offset for boundary in lattice.boundaries),
        )
        expected = truth[group_id]
        recovered = len(expected & proposed)
        variant = row["variant_id"]
        recovery[variant][0] += recovered
        recovery[variant][1] += len(expected)
        if recovered != len(expected):
            misses[variant].append(
                {
                    "row_id": row["row_id"],
                    "missing_token_indices": sorted(expected - proposed),
                }
            )

    positive_reference_edges = len(VARIANTS) * sum(
        len(legacy.build_lattice(row["text"]).edges)
        for row in positives.values()
    )

    null_v2_edges = 0
    for row in null_variants:
        source = null_sources.get(row["group_id"])
        if source is None:
            raise ValueError(f"Null variant lacks source: {row['group_id']}")
        if lexical_tokens(row["text"]) != lexical_tokens(source["window"]):
            raise ValueError(f"Null lexical sequence mismatch: {row['row_id']}")
        lexical_checks += 1
        lattice = proposer.build_lattice(row["text"])
        complete_paths += int(
            has_complete_path(lattice.node_count, lattice.edges)
        )
        null_v2_edges += len(lattice.edges)

    null_reference_edges = len(VARIANTS) * sum(
        len(legacy.build_lattice(row["window"]).edges)
        for row in null_sources.values()
    )
    recovery_summary = {
        variant: rate(*recovery[variant])
        for variant in VARIANTS
    }
    total_pressure_rows = len(positive_variants) + len(null_variants)
    gates = {
        "input_sha256": True,
        "identity_and_lexical_sequence": (
            lexical_checks == total_pressure_rows
        ),
        "positive_recovery_each_variant_at_least_0_95": all(
            item["rate"] >= 0.95
            for item in recovery_summary.values()
        ),
        "positive_span_budget_at_most_4x": (
            positive_v2_edges / positive_reference_edges <= 4.0
        ),
        "null_span_budget_at_most_4x": (
            null_v2_edges / null_reference_edges <= 4.0
        ),
        "all_pressure_rows_have_complete_path": (
            complete_paths == total_pressure_rows
        ),
    }
    decision = "Go" if all(gates.values()) else "No-Go"

    code_paths = (
        ROOT / "src/core/elastic_v2.py",
        Path(__file__).resolve(),
    )
    return {
        "version": VERSION,
        "status": "complete",
        "decision": decision,
        "decision_scope": (
            "P0 CPU boundary/complexity readiness only; no FPR or TPR claim"
        ),
        "inputs": inputs,
        "code_sha256": {
            str(path.relative_to(ROOT)): sha256_file(path)
            for path in code_paths
        },
        "configuration": {
            "max_boundary_hops": proposer.max_boundary_hops,
            "max_span_words": proposer.max_span_words,
            "capitalization_gap_words": proposer.capitalization_gap_words,
            "long_gap_stride_words": proposer.long_gap_stride_words,
            "minimum_recovery_each_variant": 0.95,
            "maximum_span_budget_ratio": 4.0,
        },
        "cardinality": {
            "positive_sources": len(positives),
            "positive_pressure_rows": len(positive_variants),
            "null_sources": len(null_sources),
            "null_pressure_rows": len(null_variants),
            "total_pressure_rows": total_pressure_rows,
        },
        "positive_boundary_recovery": recovery_summary,
        "positive_recovery_misses": dict(misses),
        "positive_span_budget": ratio(
            positive_v2_edges,
            positive_reference_edges,
        ),
        "null_span_budget": ratio(
            null_v2_edges,
            null_reference_edges,
        ),
        "lexical_sequence_checks": rate(
            lexical_checks,
            total_pressure_rows,
        ),
        "complete_path_checks": rate(
            complete_paths,
            total_pressure_rows,
        ),
        "gates": gates,
        "prohibited_calls": {
            "amr_parser": 0,
            "bank_scorer": 0,
            "calibrator": 0,
            "result_files_read": 0,
        },
        "claim_limits": [
            "All P0 inputs are observed development or diagnostic assets.",
            "P0 does not estimate FPR, TPR, attack survival, or semantic quality.",
            "Any v2 detection-flow use requires complete recalibration.",
        ],
    }


def freeze(path: Path, payload: dict) -> None:
    data = (
        json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True)
        + "\n"
    ).encode("utf-8")
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Frozen output differs: {path}")
        return
    path.write_bytes(data)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT_ROOT / "PRECHECK.json",
    )
    args = parser.parse_args()
    result = evaluate()
    freeze(args.output.resolve(), result)
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))


if __name__ == "__main__":
    main()

