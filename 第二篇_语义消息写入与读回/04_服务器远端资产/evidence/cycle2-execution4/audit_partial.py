"""Audit sealed cycle2 evidence without selecting parameters or joining labels."""
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys

out = Path(sys.argv[1])


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


seal = read(out / "PREDICTION_SEAL.json")
freeze_sha = sha(out / "FREEZE.json")
assert not seal["reference_labels_loaded"]
counts = defaultdict(lambda: {"versions": 0, "observations": 0, "observed_anchor_count": 0,
                              "budget_abstain": 0, "no_anchor": 0,
                              "usable": {"W": 0, "E1": 0, "C": 0}})
digests = {}
for key, expected in sorted(seal["sha256"].items()):
    path = out / "private/predictions" / (key + ".json")
    assert sha(path) == expected
    digests[key] = expected
    row = read(path)
    assert row["freeze_sha256"] == freeze_sha
    assert hashlib.sha256(row["text"].encode()).hexdigest() == row["candidates"]["input_sha256"]
    assert "refs" not in row and "symbol" not in row
    assert row["candidates"]["observations"] == [
        {k: v for k, v in o.items() if k != "raw_scores"} for o in row["observations"]]
    identities = [tuple(o["anchor_span"]) for o in row["observations"]]
    assert len(set(identities)) == len(identities)
    c = counts[(row["arm"], row["condition"])]
    c["versions"] += 1
    c["observed_anchor_count"] += row["candidates"]["observed_anchor_count"]
    c["budget_abstain"] += row["candidates"]["status"] == "budget_abstain"
    c["no_anchor"] += row["candidates"]["status"] == "no_observable_anchor"
    for o in row["observations"]:
        c["observations"] += 1
        assert len(o["windows"]) == 2
        for window in o["windows"]:
            a, b = window["span"]
            assert row["text"][a:b] == window["text"]
            assert hashlib.sha256(window["text"].encode()).hexdigest() == window["text_sha256"]
        for rep, expected_length in [("W", 24), ("E1", 24), ("C", 4)]:
            scores = o["raw_scores"][rep]
            assert len(scores) == 2
            usable = True
            for values in scores:
                if values is None:
                    usable = False
                    continue
                assert len(values) == expected_length
                if any(v is None or not math.isfinite(v) for v in values):
                    usable = False
            c["usable"][rep] += usable
assert len(seal["sha256"]) == 18
assert len(counts) == 6 and all(c["versions"] == 3 for c in counts.values())
print(json.dumps({
    "verified_at": datetime.now(timezone.utc).isoformat(),
    "audit_type": "read-only saved blind outputs; no generation, labels, model inference or tuning",
    "pass": True, "sealed_versions": 18, "freeze_sha_verified": True,
    "prediction_sha_verified": True, "input_and_window_sha_verified": True,
    "unique_occurrence_ids_verified": True, "reference_labels_loaded_before_seal": False,
    "blind_elapsed_seconds": seal["elapsed_seconds"],
    "result_available": (out / "RESULT.json").exists(),
    "selection_available": (out / "SELECTION.json").exists(),
    "reference_files": len(list((out / "private/references").glob("d*.json"))),
    "formal_G1_G2_G3": "NOT_EVALUATED", "G4": "NOT_RUN",
    "seal_sha256": sha(out / "PREDICTION_SEAL.json"),
    "raw_evidence_coverage": [{"arm": arm, "condition": condition, **v}
                              for (arm, condition), v in sorted(counts.items())]
}, sort_keys=True, indent=2))
