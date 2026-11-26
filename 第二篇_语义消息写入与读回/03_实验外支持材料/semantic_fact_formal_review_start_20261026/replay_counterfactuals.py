"""Recheck saved assistant focal patches; never writes independent human answers."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path):
    return json.loads(Path(path).read_text())


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dependency-path")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT))
    if args.dependency_path:
        sys.path.insert(0, args.dependency_path)
    import penman
    from penman.models.amr import model
    from scripts.collect_semantic_graph_fact_reviews import graph_triples
    from src.core.semantic_fact_carrier import validate_evidence
    from src.core.semantic_graph_fact_reader import read_graph_facts
    if penman.__version__ != "1.3.1":
        raise RuntimeError("Use penman==1.3.1.")
    experiment = ROOT / "experiments/semantic_fact_layers_v4_readout1"
    for relative, expected in load(experiment / "FREEZE.json")["code_sha256"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise RuntimeError("Frozen code changed: " + relative)
    sources = {s["case_id"]: s for s in load(experiment / "private_review/FORMAL_CANONICAL_INPUTS.json")}
    cases = load(HERE / "private_assistant_attribution/CASES.json")
    assert len(cases) == 21 and len({c["case_id"] for c in cases}) == 21
    for row in cases:
        source = sources[row["case_id"]]
        assert row["human_confirmed"] is False and row["formal_attribution_confirmed"] is False
        assert row["independent_review"] is False
        assert digest(source["original_penman"]) == row["original_penman_sha256"]
        assert digest(source["text"]) == row["input_text_sha256"]
        assert source["graph_only"] == row["original_graph_only"]
        for spans in row["literal_text_evidence"].values():
            assert validate_evidence(source["text"], spans)
        original = penman.decode(source["graph_only"], model=model)
        revised = penman.decode(row["revised_penman"], model=model)
        original_counts, revised_counts = Counter(original.triples), Counter(revised.triples)
        assert original_counts - revised_counts == Counter(
            tuple(t) for t in row["focal_patch"]["removed"]
        )
        assert revised_counts - original_counts == Counter(tuple(t) for t in row["focal_patch"]["added"])
        assert digest(row["revised_penman"]) == row["revised_penman_sha256"]
        checked = graph_triples(row["revised_penman"])
        assert checked == set(revised.triples)
        result = read_graph_facts(row["revised_penman"], source["contract"])
        assert result["facts"] == row["text_fact_candidates"]
        assert result["prediction"] == row["candidate_symbol"]
        assert result["decode_diagnostics"] == []
    print(json.dumps({
        "status": "PASS", "assistant_cases_replayed": len(cases),
        "formal_human_confirmed": 0, "no_model_calls": True,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
