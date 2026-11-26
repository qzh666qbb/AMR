from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.swan_elastic_v2_preflight1.run_preflight import (
    evaluate as evaluate_boundary_readiness,
)
from src.core.elastic_v2 import (
    CountStatePathOptimizer,
    ElasticBoundaryProposerV2,
)
from src.core.elastic_v3 import (
    ElasticBoundaryProposerV3,
    classify_edge_evidence,
)
from src.core.models import (
    AMR_AUDIT_VERSION,
    AMRRecord,
    BankMatch,
    Boundary,
    Lattice,
    LatticeEdge,
)
from src.core.sqlite_cache import normalize_text, text_sha256


VERSION = "swan-elastic-v3-preflight:v1"
OUTPUT_ROOT = ROOT / "experiments/swan_elastic_v3_preflight1"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def match(score: float) -> BankMatch:
    return BankMatch(
        template_index=0,
        score=score,
        concept_score=score,
        relation_score=score,
        path_score=score,
    )


def small_lattice() -> Lattice:
    return Lattice(
        text="alpha beta",
        boundaries=(
            Boundary(0, 0, "terminal"),
            Boundary(1, 5, "synthetic"),
            Boundary(2, 10, "terminal"),
        ),
        edges=(
            LatticeEdge(0, 1, "alpha", 1),
            LatticeEdge(1, 2, "beta", 1),
            LatticeEdge(0, 2, "alpha beta", 2),
        ),
    )


def amr_record(text: str, valid: bool) -> AMRRecord:
    normalized = normalize_text(text)
    return AMRRecord(
        text=normalized,
        text_sha256=text_sha256(normalized),
        parser_fingerprint="synthetic-parser:v1",
        amr="(x / synthetic)",
        concepts=("synthetic",) if valid else (),
        triples=(),
        audit_version=AMR_AUDIT_VERSION,
        penman_warnings=(),
        graph_valid=valid,
        roundtrip_valid=valid,
    )


def recovery_records(lattice: Lattice) -> dict:
    return {
        text_sha256(edge.span_text): {
            "selected_beam": 0,
            "events": [],
        }
        for edge in lattice.edges
    }


def evaluate_invalid_edge_policy() -> dict:
    lattice = small_lattice()
    records = {
        "alpha": amr_record("alpha", True),
        "beta": amr_record("beta", True),
        "alpha beta": amr_record("alpha beta", False),
    }
    evidence = classify_edge_evidence(
        lattice,
        recovery_records(lattice),
        records,
    )
    result = CountStatePathOptimizer(score_center=0.65).optimize(
        lattice,
        (match(0.85), match(0.85), match(1.0)),
        tuple(item.valid for item in evidence),
    )
    invalid_high_score_excluded = (
        result.status == "ok"
        and tuple(unit.edge.span_text for unit in result.units)
        == ("alpha", "beta")
        and result.invalid_edge_count == 1
    )

    invalid_records = {
        edge.span_text: amr_record(edge.span_text, False)
        for edge in lattice.edges
    }
    invalid_evidence = classify_edge_evidence(
        lattice,
        recovery_records(lattice),
        invalid_records,
    )
    abstain = CountStatePathOptimizer().optimize(
        lattice,
        (match(1.0), match(1.0), match(1.0)),
        tuple(item.valid for item in invalid_evidence),
    )
    all_invalid_abstains = (
        abstain.abstained
        and abstain.abstain_reason == "no_complete_valid_path"
        and abstain.invalid_edge_count == len(lattice.edges)
    )

    missing_recovery_stops = False
    try:
        classify_edge_evidence(lattice, {}, records)
    except RuntimeError as exc:
        missing_recovery_stops = "recovery evidence" in str(exc)

    topology_alias_has_no_overrides = (
        ElasticBoundaryProposerV3.__mro__[1] is ElasticBoundaryProposerV2
        and set(ElasticBoundaryProposerV3.__dict__) <= {
            "__module__",
            "__doc__",
        }
    )
    checks = {
        "invalid_high_score_edge_excluded": invalid_high_score_excluded,
        "all_invalid_edges_abstain": all_invalid_abstains,
        "missing_recovery_evidence_stops": missing_recovery_stops,
        "v3_topology_alias_has_no_overrides": topology_alias_has_no_overrides,
    }
    return {
        "checks": checks,
        "invalid_edge_reasons": [
            list(item.reasons) for item in evidence
        ],
        "selected_path": [
            unit.edge.span_text for unit in result.units
        ],
        "all_invalid_status": abstain.status,
        "all_invalid_reason": abstain.abstain_reason,
    }


def evaluate() -> dict:
    result = evaluate_boundary_readiness()
    policy = evaluate_invalid_edge_policy()
    result["version"] = VERSION
    result["decision_scope"] = (
        "P0 CPU boundary/complexity and invalid-edge policy readiness only; "
        "no FPR or TPR claim"
    )
    result["invalid_edge_policy"] = policy
    result["gates"].update(policy["checks"])
    result["decision"] = (
        "Go" if all(result["gates"].values()) else "No-Go"
    )
    code_paths = (
        ROOT / "src/core/elastic_v2.py",
        ROOT / "src/core/elastic_v3.py",
        Path(__file__).resolve(),
    )
    result["code_sha256"] = {
        str(path.relative_to(ROOT)): sha256_file(path)
        for path in code_paths
    }
    result["prohibited_calls"] = {
        "amr_parser": 0,
        "bank_scorer": 0,
        "calibrator": 0,
        "gpu": 0,
        "network": 0,
        "result_files_read": 0,
        "v2_precheck_read": 0,
    }
    result["claim_limits"] = [
        "All P0 inputs are observed development or diagnostic assets.",
        "P0 does not estimate FPR, TPR, attack survival, or semantic quality.",
        "P1b requires a new cache and complete calibration from row zero.",
        "The stopped v2 partial is not reusable under v3 code.",
    ]
    return result


def freeze(path: Path, payload: dict) -> None:
    data = (
        json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True)
        + "\n"
    ).encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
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
