"""Move the prepared confirmation3 queue onto its own GPU admission lock."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

ROOT = Path("/workspace/swan-elastic-reconstruct")
OLD = ROOT / "v4_confirmation3_queue"
NEW = ROOT / "v4_confirmation3_parallel_queue"
RUNTIME = ROOT / "v4_confirmation3_runtime"
PYTHON = ROOT / ".venv/bin/python"


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024**2), b""):
            h.update(block)
    return h.hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def environment():
    return dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                TOKENIZERS_PARALLELISM="false", PYTHONUNBUFFERED="1",
                PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(RUNTIME / "scripts"),
                NLTK_DATA=str(RUNTIME / ".nltk_data"))


def main():
    assert not NEW.exists()
    launch = json.loads((OLD / "LAUNCH.json").read_text())
    old_pid = launch["pid"]
    cmdline = Path("/proc") / str(old_pid) / "cmdline"
    if cmdline.exists():
        command = cmdline.read_bytes().replace(b"\0", b" ").decode()
        if "run_research_completion_queue.py" not in command or str(OLD) not in command:
            raise RuntimeError("Old scheduler identity changed")
        os.kill(old_pid, signal.SIGTERM)
        for _ in range(50):
            if not cmdline.exists():
                break
            time.sleep(.1)
        if cmdline.exists():
            raise RuntimeError("Old scheduler did not stop")
    NEW.mkdir(mode=0o700)
    manifest = json.loads((OLD / "MANIFEST.json").read_text())
    lock = ROOT / "confirmation3_parallel1/gpu.lock"
    lock.parent.mkdir(mode=0o700)
    lock.touch(mode=0o600)
    manifest["resource_lock"] = str(lock)
    manifest["parallel_amendment"] = {
        "reason": "deadline_2026-11-13",
        "alignment_concurrent": True,
        "endpoint_remains_on_original_lock": True,
        "scientific_contract_changed": False,
    }
    write(NEW / "MANIFEST.json", manifest)
    queue = RUNTIME / "scripts/run_research_completion_queue.py"
    spec = importlib.util.spec_from_file_location("parallel_queue", queue)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.load_plan(NEW / "MANIFEST.json")
    with (NEW / "scheduler.log").open("a") as stream:
        process = subprocess.Popen(
            [str(PYTHON), str(queue), str(NEW / "MANIFEST.json")],
            cwd=RUNTIME, env=environment(), stdin=subprocess.DEVNULL,
            stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
    write(NEW / "LAUNCH.json", {
        "status": "PARALLEL_QUEUE_LAUNCHED", "pid": process.pid,
        "manifest_sha256": sha(NEW / "MANIFEST.json"),
        "old_scheduler_pid": old_pid, "at_unix": time.time()})
    print(json.dumps(json.loads((NEW / "LAUNCH.json").read_text()), indent=2))


if __name__ == "__main__":
    main()
