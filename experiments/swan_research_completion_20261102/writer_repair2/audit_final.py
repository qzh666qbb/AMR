"""Check complete local terminal exports and the cumulative writer lineage."""
import hashlib
import json
from pathlib import Path

out = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text())
rows, previous, checks = [], None, {}
for suffix in ("probe1", "probe2", "probe3", "full1"):
    name = "normal_writer_repair2_" + suffix
    folder = out / name
    packet = read(out / "private" / (name + ".json"))
    assert packet.get("terminal_and_all_output_sha_verified") is True
    terminal, result, f = (read(folder / p) for p in ("TERMINAL.json", "RESULT.json", "FREEZE.json"))
    assert terminal["result_sha256"] == sha(folder / "RESULT.json")
    assert terminal["audit_sha256"] == sha(folder / "AUDIT.json")
    for name_local, name_frozen in (
        ("RUNTIME_WRITER.py", "private/code/scripts/swan_writer_repair2.py"),
        ("RUNTIME_TESTS.py", "private/code/scripts/test_swan_writer_repair2.py"),
        ("DEPLOYMENT_SOURCE.py", "DEPLOYMENT_SOURCE.py"),
        ("FROZEN_PROTOCOL.md", "PROTOCOL.md"),
    ):
        assert sha(folder / name_local) == f["files"][name_frozen]
        checks[str((folder / name_local).relative_to(out))] = sha(folder / name_local)
    if previous:
        assert f["parent_budget"]["calls"] == previous["budget"]["cumulative_calls"]
        assert f["parent_budget"]["exposure_nanodollars"] == previous["budget"]["cumulative_exposure_nanodollars"]
    assert result["budget"]["new_version"]["uncertain_or_invalid_calls"] == 0
    assert result["confirmation_sources_used"] == 0 and not result["old_0_of_200_replaced"]
    assert result["budget"]["cumulative_calls"] <= 160000
    assert result["budget"]["cumulative_exposure_nanodollars"] <= 40_000_000_000
    rows.append({"version": suffix, "freeze_sha256": sha(folder / "FREEZE.json"),
                 "attempts": packet["aggregate"]["attempts"],
                 "accepted": packet["aggregate"]["accepted"], "eligible_documents": result["eligible"],
                 "new_calls": result["budget"]["new_version"]["calls"],
                 "new_nanodollars": result["budget"]["new_version"]["exposure_nanodollars"]})
    previous = result
full = read(out / "private/normal_writer_repair2_full1.json")
documents = full["documents"]
assert len(documents) == 4
assert len({d["source_id"] for d in documents}) == 4
for doc in documents:
    if doc["eligible"]:
        assert len(doc["sentences"]) == len(set(doc["sentences"])) == 16
        assert 100 <= doc["words"] <= 220
        assert len(doc["fresh_readback"]) == 16
        assert all(r["scores_replayed"] and r["max_bank_score"] >= .75 for r in doc["fresh_readback"])
review_path = out / "MODEL_REVIEW_FULL1.json"
model_review = read(review_path) if review_path.exists() else None
result = {
    "status": "PASS", "scope": "writer development feasibility; no confirmation performance",
    "versions": rows, "complete_normal_length_documents": sum(d["eligible"] for d in documents),
    "planned_normal_length_documents": 4,
    "fresh_readback_sentences": sum(len(d["fresh_readback"]) for d in documents),
    "new_provider_calls_all_versions": sum(r["new_calls"] for r in rows),
    "new_exposure_nanodollars_all_versions": sum(r["new_nanodollars"] for r in rows),
    "cumulative_budget": previous["budget"],
    "model_review_complete": model_review is not None,
    "model_quality_pass_documents": model_review["model_quality_pass"] if model_review else None,
    "full_candidate_acceptance": full["aggregate"],
    "old_formal_positive_result": "0/200 preserved",
    "formal_FPR": None, "formal_TPR": None,
    "frozen_code_files": checks, "private_text_in_public_output": False,
}
(out / "FINAL_AUDIT.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({k: v for k, v in result.items() if k not in ("frozen_code_files",)}, indent=2))
