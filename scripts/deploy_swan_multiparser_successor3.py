"""Prepare a persistent multiparser continuation behind endpoint v5.

The watcher does no model work while the endpoint is incomplete.  It validates
the endpoint's frozen terminal evidence, then acquires the existing shared GPU
lock and executes the already-frozen multiparser2 job unchanged.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


ROOT = Path("/workspace/swan-elastic-reconstruct")
ENDPOINT = ROOT / "independent_endpoint2_runtime"
MULTIPARSER = ROOT / "multiparser2_runtime"
OLD_GROUP = ROOT / "independent_endpoint_successors2_queue"
GROUP = ROOT / "multiparser3_after_endpoint5_queue"
LOCK = ROOT / "parser_repair_successors1_20261103/gpu.lock"
PYTHON = ROOT / ".venv/bin/python"
ENDPOINT_FREEZE = "3b988b4ca0c9504207f6b6fb0d8b72ef6edf0637a4eb42f631edb2151e48cc74"
MULTIPARSER_FREEZE = "88e0e197d23d51737b14a12df4bd6df8e22ab7e5c8c3027256c39eaea7a107b3"
ENDPOINT_STATUS = "MACHINE_ENDPOINT_COMPLETE_HUMAN_QUALITY_PENDING"
MULTIPARSER_STATUS = "MULTIPARSER_MACHINE_COMPARISON_COMPLETE_HUMAN_QUALITY_PENDING"
POLL_SECONDS = 60
MIN_FREE_BYTES = 2 * 1024**3


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024**2), b""):
            digest.update(block)
    return digest.hexdigest()


def read(path: Path):
    return json.loads(path.read_text())


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def frozen_job():
    manifest = read(OLD_GROUP / "MANIFEST.json")
    jobs = [job for job in manifest["jobs"] if job["id"] == "multiparser"]
    if len(jobs) != 1:
        raise RuntimeError("Frozen multiparser job missing or duplicated")
    return jobs[0]


def verify_frozen_job(job) -> int:
    if sha(ENDPOINT / "FREEZE.json") != ENDPOINT_FREEZE:
        raise RuntimeError("Endpoint freeze changed")
    if sha(MULTIPARSER / "FREEZE.json") != MULTIPARSER_FREEZE:
        raise RuntimeError("Multiparser freeze changed")
    checked = 0
    for name, expected in job["code_sha256"].items():
        path = Path(name)
        if not path.is_file() or sha(path) != expected:
            raise RuntimeError("Frozen multiparser dependency changed: " + name)
        checked += 1
    return checked


def endpoint_ready() -> bool:
    return (ENDPOINT / "TERMINAL.json").is_file()


def verify_endpoint() -> dict:
    terminal = read(ENDPOINT / "TERMINAL.json")
    if terminal.get("status") != ENDPOINT_STATUS:
        raise RuntimeError("Endpoint terminal status is not successful")
    if terminal.get("result_sha256") != sha(ENDPOINT / "RESULT.json"):
        raise RuntimeError("Endpoint result binding changed")
    if terminal.get("audit_sha256") != sha(ENDPOINT / "AUDIT.json"):
        raise RuntimeError("Endpoint audit binding changed")
    audit = read(ENDPOINT / "AUDIT.json")
    if audit.get("freeze_sha256") != ENDPOINT_FREEZE:
        raise RuntimeError("Endpoint audit freeze changed")
    required = ("WRITING_COMPLETE.json", "ATTACK_GENERATION_COMPLETE.json",
                "RAW_GRAPH_SEAL.json", "SCORING_COMPLETE.json",
                "SELECTIONS_COMPLETE.json")
    for name in required:
        path = ENDPOINT / name
        if not path.is_file() or audit.get("seals", {}).get(name) != sha(path):
            raise RuntimeError("Endpoint seal missing or changed: " + name)
    return {"terminal_sha256": sha(ENDPOINT / "TERMINAL.json"),
            "audit_sha256": sha(ENDPOINT / "AUDIT.json"),
            "result_sha256": sha(ENDPOINT / "RESULT.json")}


def verify_completion(job) -> dict:
    terminal = read(MULTIPARSER / "TERMINAL.json")
    if terminal.get("status") != MULTIPARSER_STATUS:
        raise RuntimeError("Multiparser terminal status is not successful")
    if terminal.get("result_sha256") != sha(MULTIPARSER / "RESULT.json"):
        raise RuntimeError("Multiparser result binding changed")
    if terminal.get("audit_sha256") != sha(MULTIPARSER / "AUDIT.json"):
        raise RuntimeError("Multiparser audit binding changed")
    validation = read(MULTIPARSER / "QUEUE_VALIDATION.json")
    if validation.get("status") != "PASS":
        raise RuntimeError("Multiparser queue validation failed")
    for key, spec in job["completion"].items():
        path = Path(spec["path"])
        if not path.is_file():
            raise RuntimeError("Multiparser completion file missing: " + key)
    return {"terminal_sha256": sha(MULTIPARSER / "TERMINAL.json"),
            "audit_sha256": sha(MULTIPARSER / "AUDIT.json"),
            "result_sha256": sha(MULTIPARSER / "RESULT.json")}


def prepare() -> None:
    if GROUP.exists():
        raise RuntimeError("Continuation queue already exists")
    if (MULTIPARSER / "TERMINAL.json").exists():
        raise RuntimeError("Multiparser already has a terminal")
    job = frozen_job()
    checked = verify_frozen_job(job)
    GROUP.mkdir(mode=0o700)
    target = GROUP / "EXECUTION_SOURCE.py"
    shutil.copyfile(Path(__file__), target)
    target.chmod(0o700)
    write(GROUP / "MANIFEST.json", {
        "schema": "multiparser-after-endpoint5/v1",
        "endpoint": {"path": str(ENDPOINT), "freeze_sha256": ENDPOINT_FREEZE,
                     "required_status": ENDPOINT_STATUS},
        "multiparser": {"path": str(MULTIPARSER), "freeze_sha256": MULTIPARSER_FREEZE,
                        "required_status": MULTIPARSER_STATUS,
                        "frozen_job_sha256": hashlib.sha256(
                            json.dumps(job, sort_keys=True).encode()).hexdigest()},
        "resource_lock": str(LOCK), "poll_seconds": POLL_SECONDS,
        "minimum_free_bytes": MIN_FREE_BYTES,
    })
    write(GROUP / "PREPARATION.json", {
        "status": "PREPARED", "frozen_files_verified": checked,
        "execution_source_sha256": sha(target),
        "manifest_sha256": sha(GROUP / "MANIFEST.json"),
        "endpoint_ready_at_prepare": endpoint_ready(),
        "no_scientific_contract_change": True,
    })


def watch() -> None:
    job = frozen_job()
    verify_frozen_job(job)
    while not endpoint_ready():
        write(GROUP / "HEARTBEAT.json", {
            "status": "WAITING_FOR_ENDPOINT5", "at_unix": time.time(),
            "endpoint_slots": len(list((ENDPOINT / "private/slots").glob("*.json"))),
        })
        time.sleep(POLL_SECONDS)
    endpoint_evidence = verify_endpoint()
    while shutil.disk_usage(ROOT).free < MIN_FREE_BYTES:
        write(GROUP / "HEARTBEAT.json", {
            "status": "WAITING_FOR_DISK", "at_unix": time.time(),
            "free_bytes": shutil.disk_usage(ROOT).free,
            "endpoint": endpoint_evidence,
        })
        time.sleep(POLL_SECONDS)
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    with LOCK.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        verify_frozen_job(job)
        endpoint_evidence = verify_endpoint()
        write(GROUP / "STARTED.json", {
            "status": "STARTED", "at_unix": time.time(),
            "endpoint": endpoint_evidence, "pid": os.getpid(),
        })
        with (GROUP / "run.log").open("a") as log:
            result = subprocess.run(job["argv"], cwd=job["cwd"],
                                    stdin=subprocess.DEVNULL,
                                    stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        write(GROUP / "TERMINAL.json", {"status": "failed",
              "returncode": result.returncode, "at_unix": time.time()})
        raise SystemExit(result.returncode)
    completion = verify_completion(job)
    write(GROUP / "TERMINAL.json", {"status": "success", "returncode": 0,
          "at_unix": time.time(), "completion": completion})


def launch() -> None:
    preparation = read(GROUP / "PREPARATION.json")
    if preparation.get("status") != "PREPARED":
        raise RuntimeError("Continuation is not prepared")
    if sha(GROUP / "EXECUTION_SOURCE.py") != preparation["execution_source_sha256"]:
        raise RuntimeError("Continuation source changed")
    if (GROUP / "LAUNCH.json").exists():
        raise RuntimeError("Continuation already launched")
    with (GROUP / "watcher.log").open("a") as log:
        process = subprocess.Popen([str(PYTHON), str(GROUP / "EXECUTION_SOURCE.py"), "watch"],
            cwd=GROUP, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
            start_new_session=True)
    write(GROUP / "LAUNCH.json", {"status": "WATCHER_LAUNCHED", "pid": process.pid,
          "at_unix": time.time(), "manifest_sha256": sha(GROUP / "MANIFEST.json")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("prepare", "launch", "watch"))
    globals()[parser.parse_args().action]()
