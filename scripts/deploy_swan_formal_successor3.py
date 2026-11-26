"""Deploy the W05 continuation after the v2 non-object response halt."""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path("/workspace/swan-elastic-reconstruct")
PARENT = ROOT / "normal_formal2_runtime"
SUCCESSOR = os.environ.get("SWAN_FORMAL_VERSION", "3")
assert SUCCESSOR.isdigit() and int(SUCCESSOR) >= 3
OUT = ROOT / ("normal_formal" + SUCCESSOR + "_runtime")
GROUP = ROOT / ("normal_formal" + SUCCESSOR + "_queue")
GPU_GROUP = ROOT / ("normal_formal" + SUCCESSOR + "_scoring_queue")
CODE = OUT / "private/code"
STAGE = Path("/tmp/swan_formal" + SUCCESSOR + "_stage")
PYTHON = ROOT / ".venv/bin/python"
PARENT_SHA = "34287d482e843382ee51d73a61fdb4b602bc405f3f67cc7c8fd5a5b6829314dc"


def sha(path):
    result = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024**2), b""):
            result.update(block)
    return result.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def checked_copy(source, target, expected):
    source, target = Path(source), Path(target)
    assert sha(source) == expected, "Source SHA differs: " + str(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    assert sha(target) == expected


def load_v2():
    path = PARENT / "DEPLOYMENT_SOURCE.py"
    spec = importlib.util.spec_from_file_location("formal2_deployment_frozen", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.PARENT = PARENT
    module.OUT = OUT
    module.GROUP = GROUP
    module.GPU_GROUP = GPU_GROUP
    module.CODE = CODE
    module.STAGE = STAGE
    module.PARENT_SHA = PARENT_SHA
    return module


def environment(v2):
    return v2.environment()


def check_source():
    ref = read(OUT / "SOURCE_REFERENCE.json")
    assert ref["root"] == str(PARENT)
    assert sha(PARENT / "FREEZE.json") == PARENT_SHA
    for name, expected in ref["files"].items():
        assert sha(PARENT / name) == expected, "Parent drift: " + name
    for name, expected in read(OUT / "ASSET_REFERENCE.json")["files"].items():
        assert sha(name) == expected, "Asset drift: " + name
    return ref


def prepare():
    assert not OUT.exists() and not GROUP.exists() and not GPU_GROUP.exists()
    assert sha(PARENT / "FREEZE.json") == PARENT_SHA
    assert shutil.disk_usage(ROOT).free > 3 * 1024**3
    v2 = load_v2()
    frozen_parent = read(PARENT / "FREEZE.json")
    for folder in (OUT, GROUP, GPU_GROUP):
        folder.mkdir(mode=0o700)

    # Reconstruct the immutable pre-run runtime from the parent's freeze.
    replaced = {
        "DEPLOYMENT_SOURCE.py", "SOURCE_REFERENCE.json", "MISSING_RESPONSE_POLICY.json",
        "AMENDMENT.md", "private/code/scripts/swan_null_successor2.py",
        "private/code/scripts/test_swan_null_successor2.py",
    }
    copied = 0
    for name, expected in frozen_parent["files"].items():
        if name in replaced:
            continue
        checked_copy(PARENT / name, OUT / name, expected)
        copied += 1
    for name in ("models", "vectors"):
        path = CODE / name
        if not path.exists():
            path.symlink_to(ROOT / name, target_is_directory=True)

    for name in ("swan_null_successor2.py", "swan_null_successor3.py",
                 "test_swan_null_successor2.py", "test_swan_null_successor3.py"):
        checked_copy(STAGE / name, CODE / "scripts" / name, sha(STAGE / name))
    checked_copy(Path(__file__), OUT / "DEPLOYMENT_SOURCE.py", sha(Path(__file__)))

    inherited = {}
    for path in sorted((PARENT / "private/null_documents").glob("*.json")):
        name = str(path.relative_to(PARENT))
        inherited[name] = sha(path)
        checked_copy(path, OUT / name, inherited[name])
    assert len(inherited) == 141

    evidence = {"FREEZE.json": PARENT_SHA}
    for name in ("SOURCE_REFERENCE.json", "MISSING_RESPONSE_POLICY.json", "HALT.json"):
        evidence[name] = sha(PARENT / name)
    for pattern in ("private/llm_null/journal.jsonl", "private/llm_null/responses/*.json",
                    "private/null_documents/*.json"):
        for path in sorted(PARENT.glob(pattern)):
            evidence[str(path.relative_to(PARENT))] = sha(path)
    write(OUT / "SOURCE_REFERENCE.json", {
        "root": str(PARENT), "files": evidence,
        "inherited_null_documents": inherited,
        "old_halt_preserved": True, "old_requests_nonreplayable": True,
        "inherited_non_object_response_source": "supplement1-calibration-0541",
    })
    write(OUT / "MISSING_RESPONSE_POLICY.json", {
        "version": "source-failure-nonobject-json/v2",
        "all_parent_request_ids_nonreplayable": True,
        "non_object_json": "retain full reserve, fail source, continue without replacement",
        "transport_uncertainty": "retain full reserve, fail source, continue without replacement",
        "invalid_model_usage_or_dict_schema": "permanent_halt",
        "budgets": {"calls": 640000, "nanodollars": 15_000_000_000},
        "unchanged": ["sources", "model", "prompts", "temperature", "length_gate",
                      "attempt_cap", "scoring", "threshold_rule", "24 comparisons"],
        "human_A2_required": True,
    })
    (OUT / "AMENDMENT.md").write_text(
        "# W05 formal continuation v3\n\n"
        "The v2 JSON null response and its full reservation remain sealed and are never replayed.\n"
        "A provider response whose decoded JSON is not an object makes that source unavailable,\n"
        "retains its denominator and full reserve, and permits later sources to continue.\n"
        "Invalid model identity, token usage, object schema, journal, or input integrity remains a\n"
        "permanent halt. Sources, prompts, sampling, gates, scoring, thresholds, multiplicity,\n"
        "and the cumulative 640000-call/$15 cap remain unchanged.\n")

    frozen = copy.deepcopy(frozen_parent)
    frozen.update(version="normal-length-formal/v" + SUCCESSOR + "-nonobject-source-failure",
                  parent_freeze_sha256=PARENT_SHA,
                  missing_response_policy_sha256=sha(OUT / "MISSING_RESPONSE_POLICY.json"))
    frozen["files"] = {
        str(path.relative_to(OUT)): sha(path)
        for path in sorted(OUT.rglob("*"))
        if path.is_file() and not any(part in ("models", "vectors", "__pycache__")
                                      for part in path.parts)
    }
    write(OUT / "FREEZE.json", frozen)
    check_source()

    sys.path[:0] = [str(v2.OVERLAY), str(v2.BANK / "private/python_env"),
                    str(CODE), str(CODE / "scripts")]
    import swan_null_successor3 as runner
    journal = runner.Journal(OUT, PARENT, None)
    blocked = runner.unavailable_sources(journal.previous)
    assert "supplement1-calibration-0541" in blocked
    inherited_sources = {Path(name).stem for name in inherited}
    assert {runner.source_of(call_id) for call_id in journal.previous.calls} == (
        inherited_sources | blocked)
    # The last heartbeat preceded one completed call and the final reserved call;
    # the durable journal is authoritative for admission.
    assert journal.totals()["calls"] == 4957
    assert journal.totals()["uncertain_or_invalid_calls"] == 89

    tests = []
    for index, pattern in enumerate(("test_swan_null_successor3.py",
                                     "test_swan_null_successor2.py",
                                     "test_swan_normal_completion1.py")):
        log = OUT / "private" / ("regression_v3_%d.log" % index)
        with log.open("w") as stream:
            result = subprocess.run([str(PYTHON), "-m", "unittest", "discover", "-s",
                str(CODE / "scripts"), "-p", pattern, "-v"], cwd=CODE,
                env=environment(v2), stdout=stream, stderr=subprocess.STDOUT)
        tests.append({"pattern": pattern, "returncode": result.returncode, "sha256": sha(log)})
        if result.returncode:
            print(log.read_text()[-8000:])
            raise RuntimeError("Formal v3 regression failed")
    write(GROUP / "PREPARATION.json", {
        "status": "PREPARED", "freeze_sha256": sha(OUT / "FREEZE.json"),
        "parent_static_files_verified": copied, "parent_evidence_files_verified": len(evidence),
        "inherited_documents": len(inherited), "blocked_sources": len(blocked),
        "budget": journal.totals(), "tests": tests, "new_calls": 0,
        "free_bytes": shutil.disk_usage(ROOT).free,
    })
    print(json.dumps(read(GROUP / "PREPARATION.json"), indent=2))


def generate():
    v2 = load_v2()
    check_source()
    sys.path[:0] = [str(v2.OVERLAY), str(v2.BANK / "private/python_env"),
                    str(CODE), str(CODE / "scripts")]
    import swan_null_successor3 as runner
    original_parent = Path(read(PARENT / "SOURCE_REFERENCE.json")["root"])
    original = read(original_parent / "private/queue/MANIFEST.json")
    keys = {job["argv"][job["argv"].index("--key-file") + 1]
            for job in original["jobs"] if "--key-file" in job["argv"]}
    assert len(keys) == 1
    key = runner.normal.pilot.credential.read_credential(Path(next(iter(keys))))
    runner.execute(OUT, PARENT, lambda body: runner.budget.transport(body, key), check_source)


def delegate(action):
    v2 = load_v2()
    v2.check_source = check_source
    return getattr(v2, action)()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("prepare", "launch", "generate", "coordinate", "score"))
    action = parser.parse_args().action
    if action == "prepare":
        prepare()
    elif action == "generate":
        generate()
    else:
        delegate(action)
