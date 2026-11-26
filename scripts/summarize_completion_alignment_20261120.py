"""Complete frozen-row MODEL A2 diagnostics; never synthesize human support."""
from __future__ import annotations

from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024**2), b""):
            h.update(chunk)
    return h.hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(path)


def run(root, additional_reviews=(), destination="alignment_summary", reuse=None):
    run_dir = root / "completion_20261120"
    al = root / "normal_formal5_runtime/alignment"
    out = run_dir / destination
    out.mkdir(exist_ok=True)
    sys.path[:0] = [str(al / "private/code"), str(al / "private/code/scripts")]
    import ijson
    from src.core.atomic_alignment_arms import oracle, universe, fixed_statistic
    from src.core.multiview_views import Event
    from swan_atomic_calibration1 import calibrate, evaluate

    source_audit = json.loads((run_dir / "MODEL_PACKET_AUDIT.json").read_text())
    assert sha(run_dir / "model_tasks.jsonl") == source_audit["model_tasks_sha256"]
    assert sha(run_dir / "alignment_mapping.json") == source_audit["alignment_mapping_sha256"]
    obs = json.loads((al / "OBSERVATION_SEAL.json").read_text())
    pred_seal = json.loads((al / "PREDICTION_SEAL.json").read_text())
    frozen = json.loads((al / "FREEZE.json").read_text())
    for name, digest in frozen["files"].items():
        assert sha(al / name) == digest, "Frozen input changed: " + name
    for name, digest in frozen["code_sha256"].items():
        assert sha(al / "private/code" / name) == digest, "Frozen code changed: " + name
    for path, sealed in [
        (al / "private/BLIND_INPUTS.json", obs["blind_inputs_sha256"]),
        (al / "private/POST_SELECTION_SCORES.json", obs["post_selection_scores_sha256"]),
        (al / "private/PREDICTIONS.json", pred_seal["predictions_sha256"]),
        (al / "BASELINE_SELECTION.json", pred_seal["single_view_selection_sha256"]),
        (al / "FREEZE.json", obs["freeze_sha256"]),
    ]:
        assert sha(path) == sealed, str(path)

    directories = ["alignment_model_review", "alignment_accelerated_v2",
                   "rate_limit_recovery", "alignment_adjudication", *additional_reviews]
    valid, statuses, use, response_hashes = {}, Counter(), Counter(), {}
    terminal_hashes = {}
    for name in directories:
        directory = run_dir / name
        if not (directory / "TERMINAL.json").exists():
            raise RuntimeError("Review not terminal: " + name)
        terminal_hashes[name] = sha(directory / "TERMINAL.json")
        for path in directory.joinpath("responses").glob("*.json"):
            record = json.loads(path.read_text())
            statuses[record["status"]] += 1
            for key in ("total_tokens", "prompt_tokens", "completion_tokens"):
                use[key] += record.get("usage", {}).get(key, 0)
            if record["status"] == "MODEL_REVIEW_VALID":
                # Separate corrective review supersedes only a known completed answer.
                valid[record["task_id"]] = record
                response_hashes[record["task_id"]] = {
                    "path": str(path.relative_to(run_dir)), "sha256": sha(path)}
    mapping = {x["row_id"]: x for x in json.loads((run_dir / "alignment_mapping.json").read_text())}
    metadata = json.loads((al / "private/METADATA.json").read_text())
    expected = json.loads((al / "private/EXPECTED.json").read_text())
    meta = {x["row_id"]: x for x in metadata}
    assert len(mapping) == len(meta) == 5400
    cached = {}
    if reuse:
        prior = run_dir / reuse
        prior_audit = json.loads((prior / "AUDIT.json").read_text())
        assert prior_audit["row_results_sha256"] == sha(prior / "MODEL_A2_ROWS.json")
        assert prior_audit["model_packet_audit_sha256"] == sha(run_dir / "MODEL_PACKET_AUDIT.json")
        assert prior_audit["prediction_seal_sha256"] == sha(al / "PREDICTION_SEAL.json")
        assert prior_audit["observation_seal_sha256"] == sha(al / "OBSERVATION_SEAL.json")
        assert prior_audit["frozen_oracle_sha256"] == sha(al / "private/code/src/core/atomic_alignment_arms.py")
        cached = {row["row_id"]: row for row in
                  json.loads((prior / "MODEL_A2_ROWS.json").read_text())
                  if row["status"] == "MODEL_A2_COMPLETE"}
    results, counts, roles = [], Counter(), {}
    started = time.time()
    with (al / "private/BLIND_INPUTS.json").open("rb") as bf, (
            al / "private/POST_SELECTION_SCORES.json").open("rb") as sf:
        blind = ijson.items(bf, "item", use_float=True)
        scores = ijson.items(sf, "item", use_float=True)
        for index, row in enumerate(blind):
            scoring = next(scores)
            rid = row["row_id"]
            assert scoring["row_id"] == rid
            m = mapping[rid]
            events = [Event(**e) for e in row["events"]]
            common = universe(row["candidates"], events)
            assert common == scoring["universe"]
            review = valid.get(m["task_id"])
            labels = {e["event_index"]: e for e in review["labels"]["events"]} if review else {}
            support, unknown = {}, []
            for pair in common:
                eid, ci = pair["event_id"], pair["candidate_index"]
                label = labels.get(m["event_map"][eid])
                if label is None or ci in label["unsure_by"]:
                    unknown.append((ci, eid))
                else:
                    support[ci, eid] = ci in label["supported_by"]
            counts["eligible_pairs"] += len(common)
            counts["supported_pairs"] += sum(support.values())
            counts["unknown_pairs"] += len(unknown)
            result = {"row_id": rid, "human_review": False,
                      "eligible_pairs": len(common), "unknown_pairs": len(unknown),
                      "task_id": m["task_id"], "response": response_hashes.get(m["task_id"])}
            if unknown:
                result.update(status="MODEL_SUPPORT_PENDING", A2=None)
            else:
                try:
                    old = cached.get(rid)
                    if old and old["response"] == result["response"]:
                        assert old["eligible_pairs"] == result["eligible_pairs"]
                        a2 = old["A2"]
                        counts["sealed_complete_rows_reused"] += 1
                    else:
                        a2 = oracle(row["candidates"], events, support)
                        a2.update(fixed_statistic(a2["selected"], scoring["observations"]))
                    result.update(status="MODEL_A2_COMPLETE", A2=a2)
                except (TimeoutError, RuntimeError) as exc:
                    result.update(status="EXACT_SOLVER_FAILED_NO_PARTIAL_RELEASE",
                                  error=str(exc), A2=None)
            counts[result["status"]] += 1
            role = meta[rid]["role"]
            roles.setdefault(role, Counter())[result["status"]] += 1
            results.append(result)
            save(out / "HEARTBEAT.json", {"completed": index + 1, "total": 5400,
                 "counts": dict(counts), "elapsed_seconds": time.time() - started})
        assert next(scores, None) is None
    assert {r["row_id"] for r in results} == set(meta)
    save(out / "MODEL_A2_ROWS.json", results)
    complete = counts["MODEL_A2_COMPLETE"] == 5400
    evaluation = None
    if complete:
        predictions = {p["row_id"]: p for p in
            json.loads((al / "private/PREDICTIONS.json").read_text())}
        family = json.loads((al / "BASELINE_SELECTION.json").read_text())["selected_family"]
        by_id = {r["row_id"]: r["A2"] for r in results}
        endpoint_rows = []
        for m in metadata:
            p = predictions[m["row_id"]]
            a = {"A0": p["A0"], "A1": p["A1"], "A2": by_id[m["row_id"]],
                 "single_view": p["single_view_families"][family]}
            values = {k: v["statistic"] if v["unique_graphs"] else None for k, v in a.items()}
            endpoint_rows.append({**{k: m[k] for k in ("source_id","condition","role","kind")},
                                  "scores": values, "abstentions": {
                                      k: "no_usable_observation" for k,v in values.items() if v is None}})
        fitted = calibrate(endpoint_rows, expected, ["clean", "A", "B"])
        machine = json.loads((al / "MACHINE_CALIBRATION.json").read_text())
        assert all(fitted["thresholds"][k] == machine["thresholds"][k] for k in machine["arms"])
        evaluation = {"calibration": fitted, **evaluate(endpoint_rows, expected, fitted, "B")}
        save(out / "MODEL_ENDPOINT_ROWS.json", endpoint_rows)
    result = {
        "status": "MODEL_A2_DIAGNOSTICS_COMPLETE" if complete else "MODEL_A2_PARTIAL_NO_FULL_CALIBRATION",
        "human_review": False, "original_human_reviews": 0,
        "source_rows": 5400, "counts": dict(counts),
        "counts_by_role": {k: dict(v) for k, v in roles.items()},
        "input_availability_by_role": {
            role: {"rows": sum(m["role"] == role for m in metadata),
                   "unavailable_rows": sum(m["role"] == role and m["unavailable"] for m in metadata)}
            for role in sorted({m["role"] for m in metadata})},
        "clean_source_availability": {
            role + "/" + kind: {
                "sources": sum(m["role"] == role and m["kind"] == kind and
                               m["condition"] == "clean" for m in metadata),
                "available": sum(m["role"] == role and m["kind"] == kind and
                                 m["condition"] == "clean" and not m["unavailable"] for m in metadata)}
            for role, kind in sorted({(m["role"], m["kind"]) for m in metadata})},
        "unique_valid_review_tasks": len(valid), "provider_response_counts": dict(statuses),
        "provider_usage": dict(use), "evaluation": evaluation,
        "formal_three_arm_confirmed": False,
        "limitations": [
            "Model substitution, not independent human truth or human inventory",
            "Deduplicated exact payloads expanded to all original event observation IDs",
            "No new event identity grouping; extracted observations are not complete fact inventory",
            "Unavailable positive texts retained; zero detection does not measure valid watermark sensitivity",
            "Unknown support forbids full-row Oracle; never silently maps unknown to false",
            "A2 uses newly calibrated frozen Null sources; not a deployable detector",
        ]}
    save(out / "RESULT.json", result)
    audit = {"human_review": False, "reviews_terminal_sha256": terminal_hashes,
             "model_packet_audit_sha256": sha(run_dir / "MODEL_PACKET_AUDIT.json"),
             "prediction_seal_sha256": sha(al / "PREDICTION_SEAL.json"),
             "observation_seal_sha256": sha(al / "OBSERVATION_SEAL.json"),
             "row_results_sha256": sha(out / "MODEL_A2_ROWS.json"),
             "frozen_oracle_sha256": sha(al / "private/code/src/core/atomic_alignment_arms.py"),
             "frozen_input_and_code_files_verified": True,
             "metadata_sha256": sha(al / "private/METADATA.json"),
             "expected_cohort_sha256": sha(al / "private/EXPECTED.json"),
             "full_denominator_retained": True, "original_terminals_modified": False,
             "reused_completed_rows_from": reuse,
             "reuse_requires_identical_response_and_frozen_observation_seals": True}
    save(out / "AUDIT.json", audit)
    save(out / "TERMINAL.json", {"status": result["status"],
         "result_sha256": sha(out / "RESULT.json"), "audit_sha256": sha(out / "AUDIT.json"),
         "human_review": False})
    print(json.dumps({k: v for k,v in result.items() if k != "evaluation"}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--additional-review", action="append", default=[])
    parser.add_argument("--destination", default="alignment_summary")
    parser.add_argument("--reuse")
    args = parser.parse_args()
    run(args.root, args.additional_review, args.destination, args.reuse)
