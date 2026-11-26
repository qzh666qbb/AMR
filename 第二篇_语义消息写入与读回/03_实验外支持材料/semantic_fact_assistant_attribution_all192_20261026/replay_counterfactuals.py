"""Replay assistant evidence without opening model text facts or admin targets."""
from collections import Counter
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys


def load(path):
    return json.loads(path.read_text())


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--dependency-path", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    folder = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    if args.dependency_path:
        sys.path.insert(0, str(args.dependency_path))
    import penman
    from penman.models.amr import model
    from scripts.collect_semantic_graph_fact_reviews import graph_triples
    from src.core.semantic_graph_fact_reader import read_graph_facts
    from src.core.semantic_fact_carrier import classify_facts, validate_evidence

    source_manifest = load(folder / "SOURCE_SHA256.json")
    package_manifest_path = folder / "SHA256.json"
    if package_manifest_path.exists():
        package_manifest = load(package_manifest_path)
        assert all(file_sha(folder / name) == expected
                   for name, expected in package_manifest["files"].items())
        assert all(file_sha(root / name) == expected
                   for name, expected in package_manifest["additional_sources"].items())
    experiment = root / source_manifest["source_experiment"]
    assert all(file_sha(experiment / name) == expected
               for name, expected in source_manifest["expected"].items())
    freeze = load(experiment / "FREEZE.json")
    assert all(file_sha(root / name) == expected for name, expected in freeze["code_sha256"].items())
    sources = load(experiment / "private_review/FORMAL_CANONICAL_INPUTS.json")
    cases = load(folder / "private_assistant_attribution/CASES.json")
    new_cases = load(folder / "private_assistant_attribution/NEW_171_CASES.json")
    imported = load(folder / "private_assistant_attribution/IMPORTED_PREVIOUS_21.json")
    prior_file = root / (
        "report_assets/semantic_fact_formal_review_start_20261026/"
        "private_assistant_attribution/CASES.json"
    )
    assert imported == load(prior_file)
    prior_map = {row["case_id"]: row for row in imported}
    assert len(sources) == len(cases) == len({r["case_id"] for r in cases}) == 192
    assert len(new_cases) == 171 and len(imported) == 21
    assert {r["case_id"] for r in new_cases} == (
        {r["case_id"] for r in sources} - set(prior_map)
    )
    assert new_cases == [r for r in cases if r["review_batch"] == "new_remaining_171"]
    source_map = {row["case_id"]: row for row in sources}
    counts = Counter()
    fields = ("sender", "recipient", "object", "transfer_status")
    for case in cases:
        source = source_map[case["case_id"]]
        assert source == sources[case["canonical_index"]]
        for field in ("input_text_sha256", "original_penman_sha256", "contract_sha256",
                      "structurally_eligible"):
            assert case[field] == source[field]
        assert case["text"] == source["text"]
        assert case["public_contract"] == source["contract"]
        assert case["original_graph_only"] == source["graph_only"]
        assert digest(source["text"]) == source["input_text_sha256"]
        assert digest(source["original_penman"]) == source["original_penman_sha256"]
        assert digest(source["graph_only"]) == source["graph_only_sha256"]
        assert digest(json.dumps(source["contract"], sort_keys=True)) == source["contract_sha256"]
        assert all(validate_evidence(source["text"], case["literal_text_evidence"][f]) for f in fields)
        assert all(case[f] is False for f in (
            "human_confirmed", "independent_review", "formal_attribution_confirmed"
        ))
        assert case["assistant_review_completed"] is True
        if case["case_id"] in prior_map:
            assert case["imported_case_record_sha256"] == digest(
                json.dumps(prior_map[case["case_id"]], sort_keys=True)
            )
            for key in ("text_fact_candidates", "literal_text_evidence", "focal_patch",
                        "revised_penman", "category", "qualification", "rationale"):
                assert case[key] == prior_map[case["case_id"]][key]

        original = read_graph_facts(source["graph_only"], source["contract"])
        assert original["facts"] == case["original_readback"]["facts"]
        assert original["prediction"] == case["original_symbol"]
        assert original["normalized_triples"] == case["original_normalized_triples"]
        assert all(tuple(t) in set(map(tuple, original["normalized_triples"]))
                   for t in case["original_critical_triples"])
        before = Counter(tuple(t) for t in source["normalized_triples"])
        for triple in case["focal_patch"]["removed"]:
            triple = tuple(triple)
            assert before[triple] > 0
            before[triple] -= 1
        for triple in case["focal_patch"]["added"]:
            before[tuple(triple)] += 1
        before = +before
        assert digest(case["revised_penman"]) == case["revised_penman_sha256"]
        candidate_graph = penman.decode(case["revised_penman"], model=model)
        assert Counter(candidate_graph.triples) == before
        valid_triples = graph_triples(case["revised_penman"])
        candidate = read_graph_facts(case["revised_penman"], source["contract"])
        assert candidate["facts"] == case["revised_readback"]["facts"]
        assert candidate["prediction"] == case["candidate_symbol"]
        assert candidate["normalized_triples"] == case["revised_readback"]["normalized_triples"]
        assert not candidate["decode_diagnostics"]
        expected = classify_facts(case["text_fact_candidates"], source["contract"]).symbol
        assert expected == case["assistant_text_symbol"]
        original_match = all(original["facts"][f] == case["text_fact_candidates"][f] for f in fields)
        candidate_match = all(candidate["facts"][f] == case["text_fact_candidates"][f] for f in fields)
        assert original_match == case["original_four_fact_match"]
        assert candidate_match == case["candidate_four_fact_match"]
        assert case["original_primary_symbol"] == (
            original["prediction"] if source["structurally_eligible"] else None
        )
        assert case["primary_exclusion_preserved"] == (not source["structurally_eligible"])
        for proof in candidate["evidence_triples"].values():
            assert all(tuple(t) in valid_triples for t in proof)
            if candidate_match:
                assert proof
        counts["original_replays"] += 1
        counts["candidate_replays"] += 1
        counts["candidate_four_fact_matches"] += candidate_match
        counts["original_four_fact_matches"] += original_match
        counts["focal_patches"] += case["patch_applied"]
        counts["semantic_focal_patches"] += case["patch_applied"] and not original_match
        counts["layer_unresolved"] += case["attribution_layer_unresolved"]
        counts["frozen_structure_exclusions"] += not source["structurally_eligible"]

    with (folder / "private_assistant_attribution/CASES.csv").open(newline="") as handle:
        csv_rows = list(csv.DictReader(handle))
    assert len(csv_rows) == 192
    assert [r["case_id"] for r in csv_rows] == [r["case_id"] for r in cases]
    assert all(r["human_confirmed"] == r["formal_attribution_confirmed"] == "False" for r in csv_rows)
    result = load(folder / "RESULT.json")
    assert result["candidate_four_fact_matches"] == counts["candidate_four_fact_matches"]
    assert result["original_four_fact_match_to_assistant"] == counts["original_four_fact_matches"]
    assert result["focal_patched_graphs"] == counts["focal_patches"]
    assert result["semantic_focal_patches"] == counts["semantic_focal_patches"]
    assert result["attribution_layer_unresolved_cases"] == counts["layer_unresolved"]
    assert sum(result["category_counts_exclusive"].values()) == 192
    for name in ("reviewer1", "reviewer2"):
        meta = load(experiment / "private_review" / name / "reviewer.json")
        assert meta["human_attestation"] is False
        assert meta["independent_attestation"] is False
        for phase in ("raw_graph", "text", "revision"):
            answers = load(experiment / "private_review" / name / (phase + "_answers.json"))
            assert len(answers) == 192
            assert all(r["reviewed"] is False for r in answers)
    report = {
        "status": "PASS",
        "penman_version": penman.__version__,
        "checks": dict(counts),
        "new171_set_difference_verified": True,
        "imported21_original_records_verified": True,
        "literal_text_field_spans_verified": 768,
        "candidate_graph_roundtrips_warning_free": 192,
        "csv_json_case_identity_and_status_consistent": True,
        "source59sha256_unchanged": True,
        "frozen_reader_classifier_code_unchanged": True,
        "human_review_packets_still_blank": True,
        "formal_confirmed": 0,
        "model_text_gold_or_admin_targets_opened": False,
    }
    if args.out:
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
