"""Read-only replay of frozen CPU oracle with sealed assistant labels."""
import base64
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

started = time.monotonic()
experiment = Path("/workspace/swan-elastic-reconstruct/atomic_alignment_scoring1_runtime")
code = experiment / "private/code"
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
packet = json.load(sys.stdin)
labels = packet["labels"]
seal = packet["label_seal"]
assert hashlib.sha256(base64.b64decode(packet["labels_raw_base64"])).hexdigest() == seal["labels_sha256"]
assert json.loads(base64.b64decode(packet["labels_raw_base64"])) == labels
assert sha(experiment / "FREEZE.json") == packet["policy"]["freeze_sha256"]
assert sha(experiment / "PREDICTION_SEAL.json") == packet["policy"]["prediction_seal_sha256"]
freeze = read(experiment / "FREEZE.json")
obs_seal = read(experiment / "OBSERVATION_SEAL.json")
prediction_seal = read(experiment / "PREDICTION_SEAL.json")
assert prediction_seal["observation_seal_sha256"] == sha(experiment / "OBSERVATION_SEAL.json")
assert obs_seal["freeze_sha256"] == sha(experiment / "FREEZE.json")
before = {}
for name, expected in freeze["code_sha256"].items():
    assert sha(code / name) == expected, name
    before[str(code / name)] = expected
for name, expected in {
    "FREEZE.json": packet["policy"]["freeze_sha256"],
    "PREDICTION_SEAL.json": packet["policy"]["prediction_seal_sha256"],
    "private/BLIND_INPUTS.json": obs_seal["blind_inputs_sha256"],
    "private/POST_SELECTION_SCORES.json": obs_seal["post_selection_scores_sha256"],
    "private/PREDICTIONS.json": prediction_seal["predictions_sha256"],
}.items():
    assert sha(experiment / name) == expected, name
    before[str(experiment / name)] = expected
assert obs_seal["blind_inputs_sha256"] == packet["policy"]["blind_inputs_sha256"]
sys.path.insert(0, str(code))
from src.core import atomic_alignment_arms as arms
from src.core.multiview_views import Event

inputs = read(experiment / "private/BLIND_INPUTS.json")
scores = {r["row_id"]: r for r in read(experiment / "private/POST_SELECTION_SCORES.json")}
predictions = {r["row_id"]: r for r in read(experiment / "private/PREDICTIONS.json")}
review = {r["row_id"]: r for r in labels["rows"]}
assert len(inputs) == len(scores) == len(predictions) == len(review) == 84
assert set(scores) == set(predictions) == set(review) == {r["row_id"] for r in inputs}
rows, arm_labels, comparisons = [], {"A0": Counter(), "A1": Counter()}, Counter()
for row in inputs:
    rid = row["row_id"]
    events = [Event(**e) for e in row["events"]]
    common = arms.universe(row["candidates"], events)
    pairs = review[rid]["pairs"]
    key = lambda p: (p["candidate_index"], p["event_id"])
    support = {key(p): p["support"] for p in pairs}
    assert len(support) == len(pairs) == len(common)
    assert set(support) == {key(p) for p in common} == {key(p) for p in scores[rid]["universe"]}
    origins = {key(p): p["event_candidate_index"] for p in common}
    assert all(origins[key(p)] == p["event_candidate_index"] for p in pairs)
    assert all(v is None or type(v) is bool for v in support.values())
    known = {k: v is True for k, v in support.items()}
    low = arms.oracle(row["candidates"], events, known)
    # Deterministic replay of the exact original selector, no score input.
    replay = arms.oracle(row["candidates"], events, known)
    assert replay == low, rid
    possible = [p for p in common if support[key(p)] is not False]
    cap = [low["config"]["max_events_per_candidate"]] * len(row["candidates"])
    upper = arms.maximum_count(possible, cap, deadline=time.monotonic() + low["config"]["solver_time_limit"])
    complete = all(v is not None for v in support.values())
    assert low["maximum_correct_pairs"] <= upper
    if complete:
        assert low["maximum_correct_pairs"] == upper
    statistic = arms.fixed_statistic(low["selected"], scores[rid]["observations"])
    diagnostic = {**low, **statistic, "arm": "A2_model_v3_explicit_only",
                  "null_policy": "exclude unknown edges; this is NOT a score lower bound"}
    if complete:
        a2 = {**diagnostic, "arm": "A2_model_v3",
              "null_policy": "no null labels in this row"}
    else:
        a2 = None
    arm_stats, arm_counts = {}, {}
    for arm in ("A0", "A1"):
        frozen = predictions[rid][arm]
        recomputed = arms.fixed_statistic(frozen["selected"], scores[rid]["observations"])
        assert abs(recomputed["statistic"] - frozen["statistic"]) <= 1e-12
        c = Counter("supported" if support[key(p)] is True else
                    "unresolved" if support[key(p)] is None else "unsupported"
                    for p in frozen["selected"])
        arm_labels[arm].update(c)
        arm_counts[arm] = dict(c)
        arm_stats[arm] = recomputed["statistic"]
    delta = statistic["statistic"] - arm_stats["A1"]
    comparisons["equal" if abs(delta) <= 1e-12 else "higher" if delta > 0 else "lower"] += 1
    rows.append({
        "row_id": rid, "source": review[rid]["source"],
        "labels": dict(Counter("supported" if v is True else "unresolved" if v is None
                               else "unsupported" for v in support.values())),
        "A2_model_v3": a2,
        "A2_model_v3_explicit_only": diagnostic,
        "matching_cardinality_interval": [low["maximum_correct_pairs"], upper],
        "cardinality_is_conditional_on_assistant_labels": True,
        "A0_A1_selected_label_counts": arm_counts, "A0_A1_statistics": arm_stats,
        "status": "COMPLETE_ASSISTED_LABELS" if complete else "PARTIAL_ASSISTED_LABELS",
    })
assert all(sha(Path(p)) == value for p, value in before.items())
summary = {
    "schema": "atomic-model-adjudication/v3",
    "status": "MODEL_ADJUDICATION_REPLAY_COMPLETE",
    "rows": 84, "source_documents": 12, "conditions_per_source": 7,
    "complete_model_rows": sum(r["A2_model_v3"] is not None for r in rows),
    "human_A2_completed_rows": 0, "human_reviewers": 0,
    "formal_FPR": None, "formal_TPR": None,
    "model_labels": dict(Counter("supported" if p["support"] is True else "unresolved"
                                 if p["support"] is None else "unsupported"
                                 for r in labels["rows"] for p in r["pairs"])),
    "A0_A1_selected_label_counts": {k: dict(v) for k, v in arm_labels.items()},
    "explicit_only_vs_A1_statistic_rows": dict(comparisons),
    "matching_cardinality_lower_sum": sum(r["matching_cardinality_interval"][0] for r in rows),
    "matching_cardinality_upper_sum": sum(r["matching_cardinality_interval"][1] for r in rows),
    "caveats": [
        "One assistant, 145 unresolved descriptor rules reassessed plus inherited model labels; rule-expanded, post hoc, not independent human evidence",
        "12 source documents repeated under 7 conditions, not 84 independent samples",
        "Bounds apply only to matching cardinality conditional on labels, never to detector score",
        "False includes not-explicitly-supported; not necessarily a factual contradiction",
        "No new calibration, formal FPR/TPR, quality rating or watermark decision",
        "A2 counts event observations, not deduplicated semantic facts",
    ],
}
audit = {
    "status": "PASS",
    "at_utc": datetime.now(timezone.utc).isoformat(),
    "labels_sha256": seal["labels_sha256"],
    "label_seal_created_at_utc": seal["created_at_utc"],
    "frozen_code_files_verified": len(freeze["code_sha256"]),
    "frozen_observation_files_verified": 5,
    "exact_universe_pairs_verified": sum(len(r["pairs"]) for r in labels["rows"]),
    "frozen_checksums": {str(Path(p).relative_to(experiment)): v for p, v in before.items()},
    "all_checksums_unchanged_after_analysis": True,
    "all_oracle_selections_replayed_exactly": True,
    "A0_A1_statistic_replay_tolerance": 1e-12,
    "no_new_detector_parser_or_provider_calls": True,
    "cpu_elapsed_seconds": time.monotonic() - started,
    "python_version": sys.version,
    "source_text_exported": False,
}
result = {"summary": summary, "audit": audit, "rows": rows}
raw = json.dumps(result, ensure_ascii=False, sort_keys=True).encode()
print(json.dumps({"sha256": hashlib.sha256(raw).hexdigest(),
                  "gzip_base64": base64.b64encode(gzip.compress(raw)).decode()}))
