#!/usr/bin/env python3
"""Read-only common-gate audit for the causal-chain execution set."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments/causal_chain_common_gate_audit1"
M1 = ROOT / "experiments/short_text_mechanism_scope1"
M2 = ROOT / "experiments/short_text_representation_audit1"
M3 = ROOT / "experiments/short_text_multiparser_replication1"
EXPECTED_ENDPOINT_FREEZE = "3b988b4ca0c9504207f6b6fb0d8b72ef6edf0637a4eb42f631edb2151e48cc74"
EXPECTED_MULTIPARSER_FREEZE = "88e0e197d23d51737b14a12df4bd6df8e22ab7e5c8c3027256c39eaea7a107b3"


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024**2), b""):
            digest.update(block)
    return digest.hexdigest()


def read(path: Path):
    return json.loads(path.read_text())


def write(path: Path, value) -> None:
    text = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text)
    os.replace(temporary, path)


def local_snapshot() -> dict:
    m1 = read(M1 / "RESULT.json")
    m2 = read(M2 / "RESULT.json")
    m3_manifest = read(M3 / "INPUT_MANIFEST.json")
    m3_status = read(M3 / "STATUS.json")
    m3_protocol_sha = sha(M3 / "PROTOCOL.md")
    return {
        "M1": {
            "status": m1.get("status"), "protocol_sha256": sha(M1 / "PROTOCOL.md"),
            "result_sha256": sha(M1 / "RESULT.json"), "denominator": m1.get("n"),
            "input_sha_check": m1.get("checks", {}).get("all_saved_inputs_sha256_match"),
            "full_denominator_check": m1.get("checks", {}).get("punctuation_rows_30"),
            "failure_policy_frozen": "30篇分母" in (M1 / "PROTOCOL.md").read_text(),
            "new_calls_zero": all(m1.get(k) == 0 for k in (
                "new_parser_calls", "new_detector_calls", "new_provider_calls")),
        },
        "M2": {
            "status": m2.get("status"), "protocol_sha256": sha(M2 / "PROTOCOL.md"),
            "result_sha256": sha(M2 / "RESULT.json"),
            "expected": m2.get("documents_expected"),
            "completed": m2.get("documents_completed"),
            "failures_retained": isinstance(m2.get("failures"), list),
            "new_calls_zero": all(m2.get(k) == 0 for k in (
                "new_parser_calls", "new_detector_calls", "new_scorer_calls",
                "new_provider_calls")),
        },
        "M3": {
            "status": m3_status.get("status"),
            "protocol_sha256": m3_protocol_sha,
            "manifest_protocol_sha256": m3_manifest.get("protocol_sha256"),
            "protocol_binding_matches": m3_protocol_sha == m3_manifest.get("protocol_sha256"),
            "inputs_sha256": m3_manifest.get("inputs_sha256"),
            "denominator": m3_manifest.get("record_count"),
            "unit_counts": m3_manifest.get("condition_unit_counts"),
            "threshold_mapping_frozen": all(token in (M3 / "PROTOCOL.md").read_text()
                for token in ("original", "clean", "merged_sentence", "semicolon_all")),
            "failures_retained": all(token in (M3 / "PROTOCOL.md").read_text()
                for token in ("空图", "超时", "显存不足", "30篇分母")),
            "parent_freeze_sha256": EXPECTED_MULTIPARSER_FREEZE,
        },
    }


REMOTE_WORKER = r'''from pathlib import Path
import hashlib,json,os,shutil,subprocess,time
R=Path("/workspace/swan-elastic-reconstruct")
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(4*1024**2),b""): h.update(b)
 return h.hexdigest()
def rd(p): return json.loads(p.read_text())
def alive(pid,needle):
 p=Path("/proc")/str(pid)/"cmdline"
 return p.exists() and needle in p.read_bytes().replace(b"\0",b" ").decode(errors="replace")
def queue_state(name,needle):
 q=R/name; launch=rd(q/"LAUNCH.json"); hb=rd(q/"HEARTBEAT.json")
 return {"launch":launch,"heartbeat":hb,"heartbeat_age_seconds":time.time()-hb["at_unix"],
  "process_alive_and_identified":alive(launch["pid"],needle)}
ep=R/"independent_endpoint2_runtime"; multi=R/"multiparser2_runtime"
order=rd(ep/"private/ORDER.json")
freeze=rd(ep/"FREEZE.json"); mfreeze=rd(multi/"FREEZE.json")
ps=subprocess.check_output(["ps","-eo","pid,args"],text=True)
workers=[x for x in ps.splitlines() if "independent_endpoint5_queue/EXECUTION_SOURCE.py worker" in x]
budget=rd(ep/"private/provider/writer/SUCCESSOR4_BUDGET_STATE.json")
oldq=rd(R/"independent_endpoint_successors2_queue/QUEUE_STATUS.json")
disk=shutil.disk_usage(R)
print(json.dumps({
 "endpoint5":{"status":"RUNNING" if len(workers)==6 and not (ep/"TERMINAL.json").exists() else ("COMPLETE" if (ep/"TERMINAL.json").exists() else "INTERRUPTED"),
  "freeze_sha256":sha(ep/"FREEZE.json"),"protocol_sha256":sha(ep/"PROTOCOL.md"),
  "order_rows":len(order),"slots":len(list((ep/"private/slots").glob("*.json"))),
  "workers":len(workers),"halt_preserved":(ep/"HALT.json").is_file(),
  "terminal_present":(ep/"TERMINAL.json").is_file(),"budget":budget,
  "calibration_freeze_sha256":freeze.get("calibration_freeze_sha256"),
  "full_denominator_frozen":len(order)==4608},
 "multiparser_parent":{"status":"COMPLETE" if (multi/"TERMINAL.json").exists() else "WAITING",
  "freeze_sha256":sha(multi/"FREEZE.json"),"terminal_present":(multi/"TERMINAL.json").exists(),
  "old_queue_status":oldq,"frozen_file_count":len(mfreeze.get("files",{})),
  "parent_bindings":mfreeze.get("parents",{}),
  "old_failure_preserved":(R/"multiparser1_runtime/HALT.json").is_file()},
 "multiparser_watcher":queue_state("multiparser3_after_endpoint5_queue","multiparser3_after_endpoint5_queue/EXECUTION_SOURCE.py watch"),
 "M3_watcher":queue_state("short_text_multiparser_replication1_queue","short_text_multiparser_replication1_queue/EXECUTION_SOURCE.py watch"),
 "disk":{"free_bytes":disk.free,"minimum_free_bytes":2*1024**3,"gate_pass":disk.free>=2*1024**3},
 "snapshot_unix":time.time()}))'''


def remote_snapshot(connection_file: Path) -> dict:
    lines = [line.strip() for line in connection_file.read_text().splitlines() if line.strip()]
    command = next(shlex.split(line) for line in lines if line.startswith("ssh "))
    secrets = [line for line in lines if not line.startswith("ssh ")]
    env = os.environ.copy()
    prefix = []
    auth = ["-o", "BatchMode=yes"]
    if secrets:
        secret = re.sub(r"^(?:密码|password|pass|pwd)\s*[:：=]\s*", "", secrets[0], flags=re.I)
        env["SSHPASS"] = secret
        prefix = ["sshpass", "-e"]
        auth = ["-o", "NumberOfPasswordPrompts=1"]
    args = prefix + ["ssh", "-o", "ConnectTimeout=10"] + auth + command[1:] + ["python3 -"]
    result = subprocess.run(args, input=REMOTE_WORKER, capture_output=True, text=True,
                            timeout=60, env=env)
    if result.returncode:
        raise RuntimeError("Read-only remote audit failed with exit " + str(result.returncode))
    return json.loads(result.stdout)


def evaluate(local: dict, remote: dict) -> dict:
    checks = {
        "M1_terminal_and_sha_gate": local["M1"]["status"] == "PASS"
            and local["M1"]["input_sha_check"] and local["M1"]["full_denominator_check"]
            and local["M1"]["denominator"] == 30,
        "M2_terminal_and_full_denominator_gate": local["M2"]["status"] == "PASS"
            and local["M2"]["expected"] == local["M2"]["completed"] == 30
            and local["M2"]["failures_retained"],
        "M3_input_protocol_thresholds_frozen": local["M3"]["protocol_binding_matches"]
            and local["M3"]["denominator"] == 30 and local["M3"]["threshold_mapping_frozen"]
            and local["M3"]["failures_retained"],
        "endpoint5_freeze_and_denominator_gate": remote["endpoint5"]["freeze_sha256"]
            == EXPECTED_ENDPOINT_FREEZE and remote["endpoint5"]["full_denominator_frozen"]
            and remote["endpoint5"]["halt_preserved"],
        "multiparser_parent_freeze_and_failure_preservation_gate":
            remote["multiparser_parent"]["freeze_sha256"] == EXPECTED_MULTIPARSER_FREEZE
            and remote["multiparser_parent"]["old_failure_preserved"],
        "multiparser_watcher_alive": remote["multiparser_watcher"]["process_alive_and_identified"]
            and remote["multiparser_watcher"]["heartbeat_age_seconds"] < 180,
        "M3_watcher_alive": remote["M3_watcher"]["process_alive_and_identified"]
            and remote["M3_watcher"]["heartbeat_age_seconds"] < 180,
        "disk_gate": remote["disk"]["gate_pass"],
    }
    stages = {
        "M1": "PASS", "M2": "PASS",
        "M3": "WAITING" if not remote["multiparser_parent"]["terminal_present"] else "READY",
        "endpoint5": remote["endpoint5"]["status"],
        "multiparser_parent": remote["multiparser_parent"]["status"],
    }
    return {"schema": "causal-chain-common-gate-audit-v1",
            "status": "READY_WITH_WAITING_DEPENDENCIES" if all(checks.values())
                and stages["M3"] == "WAITING" else ("PASS" if all(checks.values()) else "AUDIT_FAILED"),
            "audited_at_utc": datetime.now(timezone.utc).isoformat(),
            "scope": "read-only evidence and readiness checks; no GPU, parser, detector or provider calls",
            "checks": checks, "stages": stages, "local": local, "remote": remote,
            "new_parser_calls": 0, "new_detector_calls": 0,
            "new_provider_calls": 0, "gpu_lock_acquired": False}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--connection-file", required=True)
    parser.add_argument("--output", default=str(OUT / "RESULT.json"))
    args = parser.parse_args()
    result = evaluate(local_snapshot(), remote_snapshot(Path(args.connection_file)))
    result["audit_script_sha256"] = sha(Path(__file__))
    write(Path(args.output), result)
    print(json.dumps({"status": result["status"], "checks": result["checks"]}, indent=2))


if __name__ == "__main__":
    main()
