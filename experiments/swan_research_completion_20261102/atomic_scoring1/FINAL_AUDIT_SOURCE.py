"""Verify terminal evidence and export aggregate/hash artifacts only."""
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import time

ROOT = Path("/workspace/swan-elastic-reconstruct")
OUT = ROOT / "atomic_alignment_scoring1_runtime"
GROUP = ROOT / "atomic_alignment_scoring1_queue"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def snapshot():
    result = {"phase": "NOT_STARTED"}
    for name, path in (("queue", GROUP / "QUEUE_STATUS.json"), ("heartbeat", OUT / "HEARTBEAT.json"),
                       ("readiness", OUT / "readiness/TERMINAL.json"), ("halt", OUT / "HALT.json"),
                       ("terminal", OUT / "TERMINAL.json")):
        if path.exists():
            result[name] = read(path)
    result["completed_rows"] = len(list((OUT / "private/rows").glob("*.sha.json")))
    result["readiness_result"] = read(OUT / "readiness/RESULT.json") if (
        OUT / "readiness/RESULT.json").exists() else None
    result["phase"] = result.get("queue", {}).get("status", "NOT_STARTED")
    return result


def finish():
    modspec = importlib.util.spec_from_file_location(
        "queue", OUT / "private/code/scripts/run_research_completion_queue.py")
    queue = importlib.util.module_from_spec(modspec)
    modspec.loader.exec_module(queue)
    manifest = GROUP / "MANIFEST.json"
    plan = queue.load_plan(manifest)
    for job in plan["jobs"]:
        queue.verify_success(manifest, plan, job, set())
    before, after = [read(OUT / name) for name in ("SOURCE_AUDIT_BEFORE.json", "SOURCE_AUDIT_AFTER.json")]
    assert before == after
    for name, expected in read(OUT / "SOURCE_REFERENCE.json")["files"].items():
        assert sha(Path(read(OUT / "SOURCE_REFERENCE.json")["root"]) / name) == expected
    result = read(OUT / "RESULT.json")
    rows = read(OUT / "private/INPUTS.json")
    checked_rows, usable, excluded = 0, 0, 0
    single_views = {}
    for row in rows:
        path = OUT / "private/rows" / (hashlib.sha256(row["row_id"].encode()).hexdigest() + ".json")
        assert sha(path) == read(path.with_suffix(".sha.json"))["sha256"]
        value = read(path)
        assert value["freeze_sha256"] == sha(OUT / "FREEZE.json")
        assert value["row_id"] == row["row_id"] and value["text_sha256"] == row["text_sha256"]
        assert len(value["observations"]) == len(row["candidates"])
        usable += sum(o["usable"] for o in value["observations"])
        excluded += sum(not o["usable"] for o in value["observations"])
        checked_rows += 1
        for key, score in value["single_view_families"].items():
            single_views.setdefault(key, []).append(score["statistic"])
    assert checked_rows == result["completed_rows"] == 84
    assert usable + excluded == 979
    conditions = {}
    for row in result["rows"]:
        conditions.setdefault(row["condition"], []).append(row)
    means = {}
    for cond, group in conditions.items():
        differences = [r["A1"] - r["A0"] for r in group]
        means[cond] = {
            "sources": len(group), "A0_mean": sum(r["A0"] for r in group) / len(group),
            "A1_mean": sum(r["A1"] for r in group) / len(group),
            "A1_minus_A0_mean": sum(differences) / len(group),
            "higher": sum(v > 1e-12 for v in differences),
            "lower": sum(v < -1e-12 for v in differences),
            "equal": sum(abs(v) <= 1e-12 for v in differences)}
    bank = ROOT / "independent_banks2_runtime"
    terminal = read(bank / "TERMINAL.json")
    assert terminal["status"] == "INDEPENDENT_BANKS_CONSTRUCTED"
    assert terminal["result_sha256"] == sha(bank / "RESULT.json")
    assert terminal["audit_sha256"] == sha(bank / "AUDIT.json")
    bank_result = read(bank / "RESULT.json")
    for name, info in bank_result["banks"].items():
        assert sha(bank / "private/banks" / (name + ".json")) == info["bank_sha256"]
    export = {}
    originals = {}
    for name in ("FREEZE.json", "SOURCE_REFERENCE.json", "RUNTIME_ENVIRONMENT.json",
                 "CARRY_FORWARD_COST.json", "REGRESSION.json", "SOURCE_AUDIT_BEFORE.json",
                 "SOURCE_AUDIT_AFTER.json", "AUDIT.json", "TERMINAL.json",
                 "OBSERVATION_SEAL.json", "PREDICTION_SEAL.json",
                 "readiness/RESULT.json", "readiness/AUDIT.json", "readiness/TERMINAL.json"):
        export[name] = read(OUT / name)
        originals[name] = OUT / name
    for name in ("PREPARATION.json", "LAUNCH.json", "QUEUE_STATUS.json",
                 "readiness_TERMINAL.json", "run_TERMINAL.json", "MANIFEST.json"):
        export["queue/" + name] = read(GROUP / name)
        originals["queue/" + name] = GROUP / name
    export["bank/RESULT.json"] = bank_result
    export["bank/TERMINAL.json"] = terminal
    export["bank/AUDIT.json"] = read(bank / "AUDIT.json")
    for name in ("RESULT", "TERMINAL", "AUDIT"):
        originals["bank/" + name + ".json"] = bank / (name + ".json")
    export["RESULT_AGGREGATE.json"] = {
        **{k: v for k, v in result.items() if k != "rows"},
        "source_result_sha256": sha(OUT / "RESULT.json"), "by_condition": means,
        "single_view_family_means": {k: sum(v) / len(v) for k, v in single_views.items()}}
    export["FINAL_AUDIT.json"] = {
        "status": "PASS", "closure": True, "queue_jobs": {"readiness": "success", "run": "success"},
        "verified_rows": checked_rows, "eligible_candidate_occurrences": usable,
        "excluded_candidate_occurrences": excluded, "source_unchanged": True,
        "source_graphs": 822, "source_eligible_graphs": 703, "source_excluded_graphs": 119,
        "new_parser_calls": 0, "new_provider_calls": 0, "device": "cpu",
        "runtime_environment_files_verified": len(read(OUT / "RUNTIME_ENVIRONMENT.json")["files"]),
        "old_halt_sha256": before["source_halt_sha256"],
        "raw_graphs_copied": 0, "private_text_exported": False,
        "runtime_session_costs": [read(p) for p in sorted((OUT / "private/sessions").glob("*.json"))],
        "free_bytes": shutil.disk_usage(ROOT).free}
    payloads = {}
    for name, value in export.items():
        payload = (originals[name].read_bytes() if name in originals else
                   (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode())
        payloads[name] = {"base64": base64.b64encode(payload).decode(),
                          "sha256": hashlib.sha256(payload).hexdigest(),
                          "source_bytes_preserved": name in originals}
    print(json.dumps({"files": payloads}, ensure_ascii=False))


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "snapshot":
        print(json.dumps(snapshot(), indent=2))
    elif action == "finish":
        finish()
    elif action == "wait":
        for _ in range(180):
            value = snapshot()
            if value["phase"] in ("success", "failed", "blocked", "complete", "completed", "paused"):
                print(json.dumps(value))
                break
            time.sleep(10)
        else:
            print(json.dumps({"status": "MONITOR_DEADLINE", **snapshot()}))
