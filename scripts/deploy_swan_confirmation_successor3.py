"""Create and launch the W04 v3 continuation from the halted v2 evidence."""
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
import time

ROOT = Path("/workspace/swan-elastic-reconstruct")
PARENT_ROOT = ROOT / "v4_confirmation2_runtime"
PARENT = PARENT_ROOT / "experiments/swan_v4_independent_confirmation2"
RUNTIME = ROOT / "v4_confirmation3_runtime"
OUT = RUNTIME / "experiments/swan_v4_independent_confirmation3"
GROUP = ROOT / "v4_confirmation3_queue"
STAGE = Path("/tmp/swan_confirmation3_stage")
PYTHON = ROOT / ".venv/bin/python"
RUNNER_NAME = "swan_confirmation_successor3.py"
TEST_NAME = "test_swan_confirmation_successor3.py"
EXTRA_FILES = ()
VERSION = "v4-confirmation/v3-non-object-source-failure"
RESOURCE_LOCK = ROOT / "parser_repair_successors1_20261103/gpu.lock"


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024**2), b""):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def copy_checked(source, target):
    expected = sha(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    assert sha(target) == expected
    return expected


def environment():
    return dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                TOKENIZERS_PARALLELISM="false", PYTHONUNBUFFERED="1",
                PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(RUNTIME / "scripts"),
                NLTK_DATA=str(RUNTIME / ".nltk_data"))


def prepare():
    assert not RUNTIME.exists() and not GROUP.exists()
    previous = read(PARENT / "FREEZE.json")
    RUNTIME.mkdir(mode=0o700)
    GROUP.mkdir(mode=0o700)
    for name, expected in previous["dependencies"].items():
        source = PARENT_ROOT / name
        if source.is_relative_to(PARENT) and str(source.relative_to(PARENT)) in {
                "SOURCE_REFERENCE.json", "MISSING_RESPONSE_POLICY.json",
                "DEPLOYMENT_SOURCE.py", "FREEZE.json", "AMENDMENT.md"}:
            continue
        target = (OUT / source.relative_to(PARENT)
                  if source.is_relative_to(PARENT) else RUNTIME / name)
        assert sha(source) == expected
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_symlink():
            target.symlink_to(source.resolve())
        else:
            shutil.copyfile(source, target)
    for name in (RUNNER_NAME, TEST_NAME, *EXTRA_FILES):
        copy_checked(STAGE / name, RUNTIME / "scripts" / name)
    copy_checked(Path(__file__), OUT / "DEPLOYMENT_SOURCE.py")
    refs = {}
    patterns = ("FREEZE.json", "HALT.json", "GENERATION_READINESS.json",
                "GENERATION_ASSIGNMENT.json", "private/documents/*.json",
                "private/slots/*.json", "private/attempts/*.json",
                "private/pilot/journal.jsonl", "private/pilot/responses/*.json",
                "private/local_errors/*.json")
    for pattern in patterns:
        for source in PARENT.glob(pattern):
            refs[str(source.relative_to(PARENT))] = sha(source)
    inherited = {name: digest for name, digest in refs.items()
                 if name.startswith("private/documents/")}
    for name, expected in inherited.items():
        assert copy_checked(PARENT / name, OUT / name) == expected
    write(OUT / "SOURCE_REFERENCE.json", {
        "parent": str(PARENT), "files": refs, "inherited_documents": inherited,
        "parent_dependencies": previous["dependencies"], "old_halt_preserved": True,
        "inherited_validation": "read-only v2 contract and nested evidence"})
    write(OUT / "MISSING_RESPONSE_POLICY.json", {
        "parent_requests_nonreplayable": True, "unresolved_reserve_retained_once": True,
        "non_object_response": "source unavailable", "source_replacement": False,
        "max_cumulative_calls": 40550, "max_cumulative_nanodollars": 25000000000})
    frozen = copy.deepcopy(previous)
    frozen.update(version=VERSION,
                  experiment=OUT.name, parent_freeze_sha256=sha(PARENT / "FREEZE.json"))
    frozen["dependencies"] = {str(p.relative_to(RUNTIME)): sha(p)
        for p in RUNTIME.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    write(OUT / "FREEZE.json", frozen)
    sys.path[:0] = [str(RUNTIME), str(RUNTIME / "scripts")]
    module = __import__(Path(RUNNER_NAME).stem)
    engine = getattr(module, "implementation", module)
    engine.configure()
    engine.previous.verify()
    records = {row["allocation_id"]: row for row in engine.run.read_sources("positive_source")}
    for path in sorted((OUT / "private/documents").glob("*.json")):
        engine.validate_document(records[path.stem], path)
    engine.Journal(OUT, PARENT).totals()
    env = environment()
    checks = []
    for pattern in (TEST_NAME,
                    "test_swan_confirmation_successor2.py",
                    "test_swan_v4_confirmation1.py"):
        result = subprocess.run([str(PYTHON), "-m", "unittest", "discover", "-s", "scripts",
                                 "-p", pattern, "-v"], cwd=RUNTIME, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        checks.append({"pattern": pattern, "returncode": result.returncode})
        if result.returncode:
            print(result.stdout[-8000:])
            raise RuntimeError("confirmation v3 regression failed")
    write(GROUP / "PREPARATION.json", {"status": "PREPARED",
        "freeze_sha256": sha(OUT / "FREEZE.json"), "inherited_documents": len(inherited),
        "parent_evidence_files": len(refs), "tests": checks})
    print(json.dumps(read(GROUP / "PREPARATION.json"), indent=2))


def launch():
    assert read(GROUP / "PREPARATION.json")["status"] == "PREPARED"
    old = read(ROOT / "v4_confirmation2_queue/MANIFEST.json")
    keys = {j["argv"][j["argv"].index("--key-file") + 1]
            for j in old["jobs"] if "--key-file" in j["argv"]}
    assert len(keys) == 1 and Path(next(iter(keys))).is_file()
    runner = RUNTIME / "scripts" / RUNNER_NAME
    RESOURCE_LOCK.parent.mkdir(mode=0o700, exist_ok=True)
    RESOURCE_LOCK.touch(mode=0o600, exist_ok=True)
    jobs = []
    for action, folder, status in (("generate", OUT / "generation",
            "GENERATION_COMPLETE_MISSING_RETAINED"), ("score", OUT,
            "computational_complete_pending_human_quality")):
        argv = [str(PYTHON), str(runner), action]
        if action == "generate":
            argv += ["--key-file", next(iter(keys))]
        jobs.append({"id": action, "argv": argv, "cwd": str(RUNTIME),
            "requires": [] if action == "generate" else [{"job_id": "generate"}],
            "code_sha256": {str(runner): sha(runner), str(OUT / "FREEZE.json"): sha(OUT / "FREEZE.json")},
            "completion": {"terminal": {"path": str(folder / "TERMINAL.json"),
                "equals": {"status": status},
                "sha256_fields": {"result_sha256": "result", "audit_sha256": "seal"}},
                "result": {"path": str(folder / "RESULT.json"), "equals": {"status": status}},
                "seal": {"path": str(folder / "AUDIT.json")}}})
    manifest = GROUP / "MANIFEST.json"
    write(manifest, {"schema": "research-completion-queue/v2", "jobs": jobs,
        "resource_lock": str(RESOURCE_LOCK),
        "resource_retry": {"max_retries": 120, "delay_seconds": 30}})
    queue = RUNTIME / "scripts/run_research_completion_queue.py"
    spec = importlib.util.spec_from_file_location("queue3", queue)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.load_plan(manifest)
    with (GROUP / "scheduler.log").open("a") as stream:
        process = subprocess.Popen([str(PYTHON), str(queue), str(manifest)], cwd=RUNTIME,
            env=environment(), stdin=subprocess.DEVNULL, stdout=stream,
            stderr=subprocess.STDOUT, start_new_session=True)
    write(GROUP / "LAUNCH.json", {"status": "QUEUE_LAUNCHED", "pid": process.pid,
        "manifest_sha256": sha(manifest), "at_unix": time.time()})
    print(json.dumps(read(GROUP / "LAUNCH.json")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("prepare", "launch"))
    globals()[parser.parse_args().action]()
