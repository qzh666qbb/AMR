"""Sequential, persistent queue; resource pauses do not imply method failure."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time


def write(path, payload):
    payload = {**payload, "updated_at_unix": time.time()}
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(path)


def execute(manifest):
    plan = json.loads(manifest.read_text())
    out = manifest.parent
    identity = hashlib.sha256(manifest.read_bytes()).hexdigest()
    with (out / ".queue.lock").open("a") as owner:
        fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
        status = out / "QUEUE_STATUS.json"
        write(status, {"status": "waiting_for_predecessor", "manifest_sha256": identity})
        predecessor = Path(plan["predecessor_lock"])
        if not predecessor.is_file():
            raise RuntimeError("Predecessor lock missing")
        # Blocks only this detached scheduler, not an interactive tool call.
        with predecessor.open("r") as previous:
            fcntl.flock(previous, fcntl.LOCK_EX)
            for job in plan["jobs"]:
                terminal = out / f"{job['id']}_TERMINAL.json"
                if terminal.exists():
                    existing = json.loads(terminal.read_text())
                    if existing["manifest_sha256"] != identity:
                        raise RuntimeError("Queue identity changed")
                    continue
                for path, expected in job["code_sha256"].items():
                    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
                        raise RuntimeError("Queued code SHA changed")
                while True:
                    write(status, {"status": "running", "job": job["id"],
                                   "manifest_sha256": identity})
                    with (out / f"{job['id']}.log").open("a") as stream:
                        process = subprocess.run(
                            job["argv"], cwd=job["cwd"], stdout=stream,
                            stderr=subprocess.STDOUT,
                            env=dict(os.environ, PYTHONUNBUFFERED="1"))
                    if process.returncode == 75:
                        write(status, {"status": "resource_pause", "job": job["id"],
                                       "scientific_result": None, "manifest_sha256": identity})
                        time.sleep(30)
                        continue
                    write(terminal, {"job": job["id"], "returncode": process.returncode,
                                     "manifest_sha256": identity,
                                     "experiment_result": job["result_path"]})
                    # Later independent jobs remain authorized even after failure.
                    break
        write(status, {"status": "queue_finished", "manifest_sha256": identity,
                       "jobs": [j["id"] for j in plan["jobs"]]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        execute(args.manifest)
    except Exception as exc:
        write(args.manifest.parent / "QUEUE_ERROR.json",
              {"status": "queue_error", "error_type": type(exc).__name__})
        raise
