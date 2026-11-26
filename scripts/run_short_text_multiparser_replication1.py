#!/usr/bin/env python3
"""Run the frozen 30-document A-B-A replication after multiparser2 completes."""

from __future__ import annotations

import argparse
from collections import Counter
import fcntl
import gc
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


ROOT = Path("/workspace/swan-elastic-reconstruct")
QUEUE = ROOT / "short_text_multiparser_replication1_queue"
OUT = ROOT / "short_text_multiparser_replication1_runtime"
PARENT = ROOT / "multiparser2_runtime"
BANK = ROOT / "independent_banks2_runtime"
LOCK = ROOT / "parser_repair_successors1_20261103/gpu.lock"
PYTHON = ROOT / ".venv/bin/python"
PARENT_FREEZE_SHA256 = "88e0e197d23d51737b14a12df4bd6df8e22ab7e5c8c3027256c39eaea7a107b3"
INPUTS_SHA256 = "508b5570e21bdcc965581a2ad8e39bbb39447af7487fa014ceadeb98ae2cd0f2"
PROTOCOL_SHA256 = "412156129e34508b9ec64fe59de203578b60b88d15949803cd5b2e329ce24f31"
PARENT_STATUS = "MULTIPARSER_MACHINE_COMPARISON_COMPLETE_HUMAN_QUALITY_PENDING"
POLL_SECONDS = 60
MIN_FREE_BYTES = 2 * 1024**3
CONDITIONS = ("original", "merged_sentence", "merged_exact_clause")
FLOWS = ("amrlib", "amrbart", "ensemble")
THRESHOLD_MAP = {
    "original": "clean",
    "merged_sentence": "semicolon_all",
    "merged_exact_clause": "semicolon_all",
}


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024**2), b""):
            digest.update(block)
    return digest.hexdigest()


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def read(path: Path):
    return json.loads(path.read_text())


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def verify_parent() -> dict:
    if sha(PARENT / "FREEZE.json") != PARENT_FREEZE_SHA256:
        raise RuntimeError("Parent multiparser freeze changed")
    terminal = read(PARENT / "TERMINAL.json")
    if terminal.get("status") != PARENT_STATUS:
        raise RuntimeError("Parent multiparser status is not successful")
    for key, name in (("result_sha256", "RESULT.json"), ("audit_sha256", "AUDIT.json")):
        if terminal.get(key) != sha(PARENT / name):
            raise RuntimeError("Parent multiparser terminal binding changed: " + name)
    audit = read(PARENT / "AUDIT.json")
    for name in ("RAW_AMRLIB_SEAL.json", "RAW_AMRBART_SEAL.json",
                 "SCORING_COMPLETE.json", "THRESHOLDS.json"):
        if not (PARENT / name).is_file():
            raise RuntimeError("Parent multiparser artifact missing: " + name)
    return {
        "terminal_sha256": sha(PARENT / "TERMINAL.json"),
        "result_sha256": sha(PARENT / "RESULT.json"),
        "audit_sha256": sha(PARENT / "AUDIT.json"),
        "thresholds_sha256": sha(PARENT / "THRESHOLDS.json"),
    }


def prepare() -> None:
    parent_evidence = verify_parent()
    if sha(QUEUE / "INPUTS.json") != INPUTS_SHA256:
        raise RuntimeError("Frozen M3 inputs changed")
    if sha(QUEUE / "PROTOCOL.md") != PROTOCOL_SHA256:
        raise RuntimeError("Frozen M3 protocol changed")
    if OUT.exists():
        raise RuntimeError("M3 runtime already exists")
    OUT.mkdir(mode=0o700)
    (OUT / "private").mkdir(mode=0o700)
    shutil.copytree(PARENT / "private/code", OUT / "private/code")
    shutil.copyfile(Path(__file__), OUT / "private/code/run_short_text_multiparser_replication1.py")
    for name in ("INPUTS.json", "INPUT_MANIFEST.json", "PROTOCOL.md", "STATUS.json"):
        shutil.copyfile(QUEUE / name, OUT / "private" / name)
    parent_freeze = read(PARENT / "FREEZE.json")
    contract = {
        "version": "short-text-multiparser-aba/v1",
        "prepared_before_m3_parsing": True,
        "inputs_sha256": INPUTS_SHA256,
        "protocol_sha256": PROTOCOL_SHA256,
        "parent_freeze_sha256": PARENT_FREEZE_SHA256,
        "parent_evidence": parent_evidence,
        "threshold_mapping": THRESHOLD_MAP,
        "fixed_threshold_sensitivity": 2.33,
        "source_documents": 30,
        "conditions": list(CONDITIONS),
        "flows": list(FLOWS),
        "parser": parent_freeze["parser"],
        "amrbart_assets": parent_freeze["amrbart_assets"],
        "amrbart_generation": parent_freeze["amrbart_generation"],
        "glove_sha256": parent_freeze["glove_sha256"],
        "resource_gate": parent_freeze["resource_gate"],
        "code_files": {
            str(path.relative_to(OUT)): sha(path)
            for path in sorted((OUT / "private/code").rglob("*")) if path.is_file()
        },
        "new_provider_calls": 0,
    }
    write(OUT / "FREEZE.json", contract)
    write(OUT / "PREPARATION.json", {
        "status": "PREPARED_BEFORE_M3_PARSING",
        "freeze_sha256": sha(OUT / "FREEZE.json"),
        "code_files": len(contract["code_files"]),
        "parent": parent_evidence,
    })


def load_modules():
    sys.path[:0] = [str(OUT / "private/code"), str(ROOT)]
    import run_multiscale_transfer as rt
    import run_swan_independent_banks1 as construction
    import run_swan_independent_calibration1 as calibration
    import run_swan_independent_endpoint1 as endpoint
    import swan_amrbart_audited1 as native
    from semantic_fact_raw_amr import audit_raw, replay_signature as amrlib_signature
    from swan_multiparser1_core import statistics
    from swan_independent_calibration1_core import detected
    return rt, construction, calibration, endpoint, native, audit_raw, amrlib_signature, statistics, detected


def verify_freeze() -> dict:
    contract = read(OUT / "FREEZE.json")
    if contract["inputs_sha256"] != sha(OUT / "private/INPUTS.json"):
        raise RuntimeError("Runtime M3 inputs changed")
    if contract["protocol_sha256"] != sha(OUT / "private/PROTOCOL.md"):
        raise RuntimeError("Runtime M3 protocol changed")
    for name, expected in contract["code_files"].items():
        if sha(OUT / name) != expected:
            raise RuntimeError("Runtime M3 code changed: " + name)
    verify_parent()
    return contract


def read_raw(endpoint, audit_raw, parser_name: str, text: str):
    path = OUT / "private/raw" / parser_name / (digest(text) + ".json")
    row = endpoint.read_row(path, {
        "text_sha256": digest(text), "freeze_sha256": sha(OUT / "FREEZE.json")})
    audit_raw(row, {"case_id": digest(text), "input_text_sha256": digest(text)},
              sha(OUT / "FREEZE.json"))
    return row


def parse_all(parser_name: str, texts: list[str], modules, contract: dict) -> None:
    rt, construction, _, endpoint, native, audit_raw, amrlib_signature, _, _ = modules
    seal_name = "RAW_" + parser_name.upper() + "_SEAL.json"
    if (OUT / seal_name).exists():
        endpoint.check_seal(OUT, seal_name)
        return
    parser = native.Parser(ROOT, OUT, contract) if parser_name == "amrbart" else rt.Parser(ROOT, OUT, contract)
    signature = native.replay_signature if parser_name == "amrbart" else amrlib_signature
    probes = []
    for text in ("The researcher described the result.", "The dog barks."):
        pair = [{**parser.fresh(text), "case_id": digest(text)} for _ in range(2)]
        if signature(pair[0]) != signature(pair[1]):
            raise RuntimeError(parser_name + " replay probe differs")
        probes.append({"text_sha256": digest(text), "signature": signature(pair[0])})
    write(OUT / (parser_name.upper() + "_GPU_PRECHECK.json"), {
        "dtype": "float32", "replays": probes, "tf32": False, "probes": 2})
    raw_dir = OUT / "private/raw" / parser_name
    raw_dir.mkdir(parents=True, exist_ok=True)
    for index, text in enumerate(texts):
        endpoint.disk(OUT)
        path = raw_dir / (digest(text) + ".json")
        if path.exists():
            read_raw(endpoint, audit_raw, parser_name, text)
        else:
            if parser_name == "amrlib":
                n_tokens = len(parser.model.tokenizer(text, truncation=False)["input_ids"])
                row = (construction.excluded(text, parser.freeze_sha, n_tokens)
                       if n_tokens >= 1024 else {**parser.fresh(text), "case_id": digest(text)})
            else:
                row = parser.fresh(text)
            endpoint.save_row(path, row)
            read_raw(endpoint, audit_raw, parser_name, text)
        write(OUT / "HEARTBEAT.json", {
            "phase": "raw_" + parser_name, "completed": index + 1,
            "total": len(texts), "at_unix": time.time()})
    files = sorted(raw_dir.glob("*.json"))
    if {path.stem for path in files} != {digest(text) for text in texts}:
        raise RuntimeError(parser_name + " raw denominator differs")
    endpoint.seal(OUT, seal_name, files, unique_texts=len(texts))
    del parser
    gc.collect()
    import torch
    torch.cuda.empty_cache()


def binomial_two_sided(a: int, b: int) -> float:
    n = a + b
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(0, min(a, b) + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def parent_clean_fpr(parent_result: dict, flow: str) -> float:
    rows = [row for row in parent_result["condition_FPR"]
            if row["flow"] == flow and row["condition"] == "clean"
            and row["threshold_condition"] == "clean"]
    if len(rows) != 1:
        raise RuntimeError("Parent clean FPR row missing: " + flow)
    return rows[0]["FPR"]


def score_and_summarize(modules, inputs: dict) -> tuple[dict, dict]:
    rt, construction, calibration, endpoint, _, audit_raw, _, statistics, detected = modules
    for name in ("AMRLIB", "AMRBART"):
        endpoint.check_seal(OUT, "RAW_" + name + "_SEAL.json")
    parent_thresholds = read(PARENT / "THRESHOLDS.json")
    parent_result = read(PARENT / "RESULT.json")
    targets = read(PARENT / "private/BANK_BINDING.json")["banks"]["a"]
    matcher = calibration.Matcher(OUT, ROOT)
    normalizer = construction.Normalizer(BANK)
    cache = {}
    rows = []
    row_dir = OUT / "private/rows"
    row_dir.mkdir(parents=True, exist_ok=True)
    for record in inputs["records"]:
        for condition in CONDITIONS:
            sentences = record["conditions"][condition]["sentences"]
            sentence_scores = {}
            for parser_name in ("amrlib", "amrbart"):
                values = []
                for text in sentences:
                    key = (parser_name, digest(text))
                    if key not in cache:
                        raw = read_raw(endpoint, audit_raw, parser_name, text)
                        valid = audit_raw(raw, {"case_id": digest(text),
                            "input_text_sha256": digest(text)}, sha(OUT / "FREEZE.json"))
                        value = normalizer(raw["amr"]) if valid["structurally_eligible"] else None
                        cache[key] = (max(matcher.pair(value["template"], target) for target in targets)
                                      if value and value["eligible"] else None)
                    values.append(cache[key])
                sentence_scores[parser_name] = values
            stats = statistics(sentence_scores["amrlib"], sentence_scores["amrbart"])
            threshold_condition = THRESHOLD_MAP[condition]
            decisions = {flow: detected(stats["scores"][flow],
                                         parent_thresholds[threshold_condition][flow])
                         for flow in FLOWS}
            fixed = {flow: bool(stats["scores"][flow] is not None
                                and stats["scores"][flow] >= 2.33) for flow in FLOWS}
            row = {
                "prompt_id": record["prompt_id"], "condition": condition,
                "lexical_sha256": record["lexical_sha256"],
                "threshold_condition": threshold_condition,
                "decisions": decisions, "fixed_threshold_decisions": fixed,
                "sentence_scores": sentence_scores, **stats,
            }
            endpoint.save_row(row_dir / (digest(record["prompt_id"] + "/" + condition) + ".json"), row)
            rows.append(row)
            write(OUT / "HEARTBEAT.json", {"phase": "scoring", "completed": len(rows),
                  "total": 90, "at_unix": time.time()})
            endpoint.disk(OUT)
    matcher.db.close()
    endpoint.seal(OUT, "SCORING_COMPLETE.json", sorted(row_dir.glob("*.json")), rows=len(rows))

    by_key = {(row["prompt_id"], row["condition"]): row for row in rows}
    flow_results = {}
    for flow in FLOWS:
        detections = {condition: [by_key[(record["prompt_id"], condition)]["decisions"][flow]
                                  for record in inputs["records"]] for condition in CONDITIONS}
        original, merged, restored = (detections[name] for name in CONDITIONS)
        a_to_b = {"a_only": sum(a and not b for a, b in zip(original, merged)),
                  "b_only": sum(b and not a for a, b in zip(original, merged))}
        b_to_r = {"b_only": sum(b and not r for b, r in zip(merged, restored)),
                  "r_only": sum(r and not b for b, r in zip(merged, restored))}
        clean_fpr = parent_clean_fpr(parent_result, flow)
        original_detected = sum(original)
        compatibility = clean_fpr <= 0.01 and original_detected >= 24
        agreement = sum(a == r for a, r in zip(original, restored))
        direction = sum(merged) < original_detected and sum(restored) > sum(merged)
        flow_results[flow] = {
            "parent_clean_FPR": clean_fpr,
            "original_detected": original_detected,
            "merged_detected": sum(merged),
            "restored_detected": sum(restored),
            "original_merged_mcnemar": {**a_to_b,
                "p_exact": binomial_two_sided(a_to_b["a_only"], a_to_b["b_only"])},
            "merged_restored_mcnemar": {**b_to_r,
                "p_exact": binomial_two_sided(b_to_r["b_only"], b_to_r["r_only"])},
            "original_restored_agreement": agreement,
            "parse_erasures": {condition: sum(by_key[(record["prompt_id"], condition)]
                ["erasures"][flow] if flow != "ensemble" else
                sum(by_key[(record["prompt_id"], condition)]["erasures"].values())
                for record in inputs["records"]) for condition in CONDITIONS},
            "compatible": compatibility,
            "direction_pass": direction,
            "replication_pass": compatibility and direction and agreement >= 27,
        }
    passed = [flow for flow, value in flow_results.items() if value["replication_pass"]]
    result = {
        "status": "PASS" if len(passed) >= 2 else "STOP",
        "experiment": "short_text_multiparser_replication1",
        "documents": 30, "conditions": list(CONDITIONS),
        "threshold_mapping": THRESHOLD_MAP,
        "compatibility_gate": {"parent_clean_empirical_FPR_max": 0.01,
                               "original_detected_min": 24},
        "flow_results": flow_results,
        "passing_flows": passed,
        "cross_flow_success": len(passed) >= 2,
        "new_parser_calls": 2 * len({text for record in inputs["records"]
            for condition in CONDITIONS for text in record["conditions"][condition]["sentences"]}) + 8,
        "new_detector_calls": 90,
        "new_provider_calls": 0,
        "scope": "17-46 word texts; same Bank A; ensemble is dependent on both parser flows",
    }
    audit = {
        "freeze_sha256": sha(OUT / "FREEZE.json"),
        "input_sha256": sha(OUT / "private/INPUTS.json"),
        "parent": verify_parent(),
        "seals": {name: sha(OUT / name) for name in
                  ("RAW_AMRLIB_SEAL.json", "RAW_AMRBART_SEAL.json", "SCORING_COMPLETE.json")},
        "all_30_retained": len({row["prompt_id"] for row in rows}) == 30,
        "all_90_rows_retained": len(rows) == 90,
        "thresholds_inherited_before_m3_scoring": True,
        "failures_retained": True,
        "new_provider_calls": 0,
    }
    return result, audit


def report(result: dict) -> str:
    lines = ["# 短文本 A-B-A 跨解析器复现", "", f"终态：`{result['status']}`。", "",
             "| 流程 | A检出 | B检出 | A'检出 | A/A'一致 | 父实验clean FPR | 通过 |",
             "|---|---:|---:|---:|---:|---:|---|"]
    for flow, value in result["flow_results"].items():
        lines.append(f"| {flow} | {value['original_detected']}/30 | {value['merged_detected']}/30 | "
                     f"{value['restored_detected']}/30 | {value['original_restored_agreement']}/30 | "
                     f"{value['parent_clean_FPR']:.4f} | {'是' if value['replication_pass'] else '否'} |")
    lines += ["", "解析失败保留在30篇分母中。联合流程由两个解析流程的 z 值构成，不视为独立架构。",
              "结论仅覆盖17–46词短文本、同一 Bank A 和实际通过门的解析流程。", ""]
    return "\n".join(lines)


def run() -> None:
    contract = verify_freeze()
    if (OUT / "TERMINAL.json").exists():
        return
    inputs = read(OUT / "private/INPUTS.json")
    texts = sorted({text for record in inputs["records"] for condition in CONDITIONS
                    for text in record["conditions"][condition]["sentences"]}, key=digest)
    modules = load_modules()
    for parser_name in ("amrbart", "amrlib"):
        parse_all(parser_name, texts, modules, contract)
    result, audit = score_and_summarize(modules, inputs)
    write(OUT / "RESULT.json", result)
    write(OUT / "AUDIT.json", audit)
    (OUT / "REPORT.md").write_text(report(result))
    write(OUT / "TERMINAL.json", {
        "status": result["status"], "result_sha256": sha(OUT / "RESULT.json"),
        "audit_sha256": sha(OUT / "AUDIT.json"), "report_sha256": sha(OUT / "REPORT.md")})


def watch() -> None:
    while not (PARENT / "TERMINAL.json").is_file():
        write(QUEUE / "HEARTBEAT.json", {"status": "WAITING_FOR_MULTIPARSER2",
              "at_unix": time.time(), "gpu_used": False})
        time.sleep(POLL_SECONDS)
    verify_parent()
    while shutil.disk_usage(ROOT).free < MIN_FREE_BYTES:
        write(QUEUE / "HEARTBEAT.json", {"status": "WAITING_FOR_DISK",
              "at_unix": time.time(), "free_bytes": shutil.disk_usage(ROOT).free})
        time.sleep(POLL_SECONDS)
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    with LOCK.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        verify_parent()
        write(QUEUE / "STARTED.json", {"status": "STARTED", "at_unix": time.time(),
              "pid": os.getpid()})
        if not OUT.exists():
            prepare()
        run()
    terminal = read(OUT / "TERMINAL.json")
    write(QUEUE / "TERMINAL.json", {"status": terminal["status"], "at_unix": time.time(),
          "runtime_terminal_sha256": sha(OUT / "TERMINAL.json")})


def launch() -> None:
    if (QUEUE / "LAUNCH.json").exists():
        raise RuntimeError("M3 watcher already launched")
    with (QUEUE / "watcher.log").open("a") as log:
        process = subprocess.Popen([str(PYTHON), str(Path(__file__)), "watch"], cwd=QUEUE,
            stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    write(QUEUE / "LAUNCH.json", {"status": "WATCHER_LAUNCHED", "pid": process.pid,
          "at_unix": time.time(), "execution_source_sha256": sha(Path(__file__))})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("prepare", "run", "watch", "launch"))
    globals()[parser.parse_args().action]()
