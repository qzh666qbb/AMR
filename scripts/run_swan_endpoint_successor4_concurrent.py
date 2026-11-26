"""Four-worker endpoint writer successor with globally bounded at-most-once calls.

Streams are partitioned by (source, arm).  Slots inside a stream retain their
frozen order and context.  Provider dispatch overlaps across workers; AMR parse
and S2Match evaluation remain serialized by a GPU/cache lock.
"""
from __future__ import annotations

import argparse
import fcntl
import gc
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time

ROOT = Path("/workspace/swan-elastic-reconstruct")
OUT = ROOT / "independent_endpoint2_runtime"
BANK = ROOT / "independent_banks2_runtime"
CAL = ROOT / "independent_calibration2_runtime"
CODE = OUT / "private/code"
WORKERS = 6
CALL_CAP = 1_000_000_000
MONEY_CAP = 10**18
GLOBAL_LOCK = OUT / "private/provider/writer/successor4_budget.lock"
PARSE_LOCK = OUT / "private/successor4_parse.lock"
BUDGET_STATE = OUT / "private/provider/writer/SUCCESSOR4_BUDGET_STATE.json"

sys.path[:0] = [str(CODE), str(CODE / "scripts")]
import run_swan_independent_endpoint1 as runner


def frozen_module(label):
    spec = importlib.util.spec_from_file_location(
        "endpoint4_budget_" + label, CODE / "scripts/symbol_prompt_completion1_budget.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parameters, _, _ = runner.budget.PROFILES["writer"]
    module.PARAMETERS, module.CALL_CAP, module.MONEY_CAP = parameters, CALL_CAP, MONEY_CAP
    original_parse = module.parse

    def reserve(body):
        if {k: v for k, v in body.items() if k != "messages"} != parameters:
            raise module.IntegrityError("profile_parameters_changed")
        size = len(json.dumps(body, ensure_ascii=True).encode())
        if size > 32768:
            raise module.BudgetPause("request_exceeds_frozen_byte_bound")
        return {"input_tokens": size + 1024, "output_tokens": parameters["max_tokens"],
                "nanodollars": (size + 1024) * 300 + parameters["max_tokens"] * 1200}

    module.reserve, module.parse = reserve, original_parse
    return module


def load_journal(module, folder, contract):
    journal = module.Journal.__new__(module.Journal)
    journal.out, journal.contract, journal.send = Path(folder), contract, None
    journal.path = journal.out / "private/calls/journal.jsonl"
    journal.events, journal.calls = [], {}
    if journal.path.exists():
        raw = journal.path.read_bytes()
        if raw and not raw.endswith(b"\n"):
            raise module.IntegrityError("truncated_journal")
        for line in raw.splitlines():
            journal.accept(json.loads(line))
    return journal


def journal_folders():
    base = OUT / "private/provider/writer"
    return [base, base / "successor3", *[base / f"successor4_worker{i}" for i in range(WORKERS)]]


def aggregate(module, contract):
    calls, exposure, uncertain = {}, 0, 0
    for folder in journal_folders():
        journal = load_journal(module, folder, contract)
        overlap = set(calls) & set(journal.calls)
        if overlap:
            raise module.IntegrityError("journal_call_overlap")
        for call_id, call in journal.calls.items():
            calls[call_id] = (journal, call)
        totals = journal.totals()
        exposure += totals["exposure_nanodollars"]
        uncertain += totals["uncertain_calls"]
    return calls, {"calls": len(calls), "exposure_nanodollars": exposure,
                   "uncertain_calls": uncertain}


class ConcurrentJournal:
    def __init__(self, worker, send=None):
        self.worker, self.module, self.send = worker, frozen_module(str(worker)), send
        self.contract = runner.rt.sha(OUT / "FREEZE.json")
        self.folder = OUT / "private/provider/writer" / f"successor4_worker{worker}"
        self.current = load_journal(self.module, self.folder, self.contract)
        self.inherited, _ = aggregate(self.module, self.contract)

    def totals(self):
        return json.loads(BUDGET_STATE.read_text())

    def request(self, call_id, messages):
        body = dict(self.module.PARAMETERS, messages=messages)
        allowance = self.module.reserve(body)
        if call_id in self.inherited:
            origin, call = self.inherited[call_id]
            if call["intent"]["body"] != body:
                raise self.module.IntegrityError("inherited_request_binding_changed")
            if call["complete"] is None:
                return {"text": "", "finish_reason": "length", "usage": {},
                        "nanodollars": call["intent"]["allowance"]["nanodollars"],
                        "model": self.module.PARAMETERS["model"], "fingerprint": None}
            payload = self.module.load(origin.out / "private/calls" / (call_id + ".json"))
            return self.module.parse(payload, allowance)
        GLOBAL_LOCK.parent.mkdir(parents=True, exist_ok=True)
        with GLOBAL_LOCK.open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            totals = json.loads(BUDGET_STATE.read_text())
            cap_calls = self.module.CALL_CAP
            if (totals["calls"] >= cap_calls or
                    totals["exposure_nanodollars"] + allowance["nanodollars"] > self.module.MONEY_CAP):
                raise self.module.BudgetPause("frozen_call_or_cost_cap")
            self.current.event("intent", call_id, body=body, allowance=allowance)
            totals["calls"] += 1
            totals["exposure_nanodollars"] += allowance["nanodollars"]
            totals["uncertain_calls"] += 1
            runner.rt.atomic(BUDGET_STATE, totals)
        try:
            payload = self.send(body)
        except Exception as exc:
            disposition = OUT / "private/provider/writer/successor4_uncertain" / (call_id + ".json")
            runner.rt.atomic(disposition, {"call_id": call_id, "error_type": type(exc).__name__,
                                           "reserve_retained": allowance["nanodollars"]})
            return {"text": "", "finish_reason": "length", "usage": {},
                    "nanodollars": allowance["nanodollars"],
                    "model": self.module.PARAMETERS["model"], "fingerprint": None}
        path = self.current.out / "private/calls" / (call_id + ".json")
        self.module.freeze(path, payload)
        result = self.module.parse(payload, allowance)
        with GLOBAL_LOCK.open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.current.event("complete", call_id, response_sha256=self.module.sha256(path),
                               nanodollars=result["nanodollars"])
            totals = json.loads(BUDGET_STATE.read_text())
            totals["exposure_nanodollars"] += result["nanodollars"] - allowance["nanodollars"]
            totals["uncertain_calls"] -= 1
            runner.rt.atomic(BUDGET_STATE, totals)
        return result


def configured_key():
    old = json.loads((ROOT / "independent_endpoint1_runtime/private/queue/MANIFEST.json").read_text())
    keys = {job["argv"][job["argv"].index("--key-file") + 1]
            for job in old["jobs"] if "--key-file" in job["argv"]}
    if len(keys) != 1:
        raise RuntimeError("Configured credential reference changed")
    path = Path(next(iter(keys)))
    if stat.S_IMODE(path.stat().st_mode) & 0o077:
        raise PermissionError("Credential file permissions")
    return path


def stream_owner(source_id, arm):
    return int(hashlib.sha256((source_id + "\0" + arm).encode()).hexdigest(), 16) % WORKERS


def worker(index):
    original_atomic = runner.rt.atomic

    def worker_atomic(path, value):
        path = Path(path)
        if path == OUT / "GPU_RESOURCE_STATE.json":
            path = OUT / f"GPU_RESOURCE_STATE_WORKER{index}.json"
        return original_atomic(path, value)

    runner.rt.atomic = worker_atomic
    f = runner.verify(OUT, BANK, CAL)
    banks = runner.bind(OUT, BANK, CAL)
    journal = ConcurrentJournal(index, runner.sender(configured_key()))
    normalizer, tok = runner.construction.Normalizer(BANK), runner.tokenizer(BANK)
    cache_root = OUT / "private" / f"successor4_matcher_worker{index}"
    (cache_root / "private").mkdir(parents=True, exist_ok=True)
    for name, target in (("FREEZE.json", OUT / "FREEZE.json"),
                         ("private/code", OUT / "private/code")):
        path = cache_root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.symlink_to(target)
    matcher = runner.calibration.Matcher(cache_root, ROOT)
    parser = runner.rt.Parser(ROOT, OUT, f)
    probe = "The researcher described the result."
    pair = [{**parser.fresh(probe), "case_id": runner.rt.digest(probe)} for _ in range(2)]
    if runner.replay_signature(pair[0]) != runner.replay_signature(pair[1]):
        raise RuntimeError("Writer parser replay differs")
    ns = {"json": json}
    runner.rt.isolate(OUT / "private/code" / runner.OFFICIAL,
                      ["build_system_prompt", "build_user_prompt", "load_amr_examples"], ns)
    examples = ns["load_amr_examples"](str(OUT / "private/code" / runner.EXAMPLES), 3)
    sources = {r["source_id"]: r for r in runner.rt.read(OUT / "private/SOURCES.json")}
    assignments = [a for a in runner.rt.read(OUT / "private/ORDER.json")
                   if stream_owner(a["source_id"], a["arm"]) == index]
    streams = {}
    for assignment in assignments:
        streams.setdefault((assignment["source_id"], assignment["arm"]), []).append(assignment)
    contract = runner.rt.sha(OUT / "FREEZE.json")
    for (key, arm), items in sorted(streams.items()):
        texts = []
        for assignment in sorted(items, key=lambda a: a["slot"]):
            slot = assignment["slot"]
            slot_id = runner.rt.digest(key + "/" + arm + "/" + str(slot))
            path = OUT / "private/slots" / (slot_id + ".json")
            context = sources[key]["prompt"] + " " + " ".join(texts)
            binding = {**assignment, "context_sha256": runner.rt.digest(context),
                       "freeze_sha256": contract}
            if path.exists():
                record = runner.read_row(path, binding)
                for call_id, expected in record["attempt_files"].items():
                    if runner.rt.sha(OUT / "private/attempts" / (call_id + ".json")) != expected:
                        raise RuntimeError("Writer attempt changed")
            else:
                hashes, event = {}, None
                for draw, (bank_key, target) in enumerate(
                        runner.template_schedule(banks, key, arm, slot)):
                    prompt = ns["build_user_prompt"](target, examples, context)
                    messages = [{"role": "system", "content": ns["build_system_prompt"]()},
                                {"role": "user", "content": prompt}]
                    for within in range(5):
                        runner.disk(OUT)
                        call_id = slot_id + "-" + str(draw * 5 + within)
                        response = journal.request(call_id, messages)
                        event_path = OUT / "private/attempts" / (call_id + ".json")
                        event_binding = {"call_id": call_id, "target": target, "bank": bank_key,
                            "text": response["text"], "finish_reason": response["finish_reason"],
                            "freeze_sha256": contract}
                        if event_path.exists():
                            event = runner.read_row(event_path, event_binding)
                        else:
                            with PARSE_LOCK.open("a") as parse_lock:
                                fcntl.flock(parse_lock, fcntl.LOCK_EX)
                                text = response["text"]
                                template = (runner.raw_template(
                                    OUT, text, parser, normalizer, "writer_graphs")
                                    if text.strip() else None)
                                score = matcher.pair(template, target) if template is not None else None
                            event = runner.save_row(event_path, {**event_binding, "score": score,
                                "template_comparisons": int(template is not None),
                                "accepted": runner.accepted(
                                    response["text"], response["finish_reason"], score, tok)})
                        hashes[call_id] = runner.rt.sha(event_path)
                        if event["accepted"]:
                            break
                    if event["accepted"]:
                        break
                record = runner.save_row(path, {**binding, "text": event["text"],
                    "accepted": event["accepted"], "fallback": not event["accepted"],
                    "attempt_files": hashes, "attempts": len(hashes)})
            texts.append(record["text"])
            runner.rt.atomic(OUT / f"HEARTBEAT_WORKER{index}.json", {
                "phase": "writing_concurrent", "worker": index,
                "slots": len(list((OUT / "private/slots").glob("*.json"))),
                "total_slots": 72 * 4 * runner.SLOTS, "budget": journal.totals(),
                "at": runner.rt.now()})
        runner.freeze(OUT / "private/documents" / (key + "-" + arm + ".json"), {
            "source_id": key, "role": sources[key]["role"], "arm": arm,
            "text": " ".join(texts), "slots": runner.SLOTS,
            "text_sha256": runner.rt.digest(" ".join(texts))})
    runner.rt.atomic(OUT / f"SUCCESSOR4_WORKER{index}_TERMINAL.json",
                     {"status": "SUCCESS", "worker": index, "budget": journal.totals()})


def combined_totals():
    module = frozen_module("summary")
    return aggregate(module, runner.rt.sha(OUT / "FREEZE.json"))[1]


def preflight():
    runner.verify(OUT, BANK, CAL)
    order = runner.rt.read(OUT / "private/ORDER.json")
    streams = {(row["source_id"], row["arm"]) for row in order}
    owners = {i: sum(stream_owner(*stream) == i for stream in streams) for i in range(WORKERS)}
    if len(order) != 4608 or len(streams) != 288 or not all(owners.values()):
        raise RuntimeError("Frozen stream partition invalid")
    slots = list((OUT / "private/slots").glob("*.json"))
    totals = combined_totals()
    if totals["calls"] > frozen_module("preflight").CALL_CAP:
        raise RuntimeError("Inherited call cap exceeded")
    print(json.dumps({"status": "PASS", "workers": WORKERS, "streams": owners,
                      "checkpoint_slots": len(slots), "budget": totals}, indent=2))


def finish_writing():
    if len(list((OUT / "private/slots").glob("*.json"))) != 72 * 4 * runner.SLOTS:
        raise RuntimeError("Concurrent slot denominator incomplete")
    if len(list((OUT / "private/documents").glob("*.json"))) != 72 * 4:
        raise RuntimeError("Concurrent document denominator incomplete")
    files = [p for folder in ("documents", "slots", "attempts", "writer_graphs", "provider/writer")
             for p in (OUT / "private" / folder).rglob("*") if p.is_file()]
    runner.seal(OUT, "WRITING_COMPLETE.json", files, documents=72 * 4,
                provider=combined_totals(), successor="endpoint/v5-six-worker-uncapped")


def orchestrate():
    amendment = OUT / "SUCCESSOR5_UNCAPPED_CONCURRENCY.json"
    if not amendment.exists():
        runner.rt.atomic(amendment, {"version": "endpoint/v5-six-worker-uncapped",
            "workers": WORKERS, "provider_concurrency_max": WORKERS,
            "stream_partition": "sha256(source_id,arm) modulo workers",
            "within_stream_order_unchanged": True, "request_bodies_unchanged": True,
            "call_cap": CALL_CAP, "money_cap_nanodollars": MONEY_CAP,
            "budget_stop_disabled_by_user": True,
            "parse_and_match_serialized": True, "old_halt_preserved": True})
    runner.rt.atomic(BUDGET_STATE, combined_totals())
    environment = dict(os.environ, PYTHONUNBUFFERED="1")
    processes = [subprocess.Popen([sys.executable, __file__, "worker", str(i)],
        cwd=CODE, env=environment, stdin=subprocess.DEVNULL,
        stdout=(OUT / f"successor4_worker{i}.log").open("a"),
        stderr=subprocess.STDOUT) for i in range(WORKERS)]
    codes = [process.wait() for process in processes]
    if any(codes):
        raise RuntimeError("Concurrent writer failed: " + repr(codes))
    finish_writing()
    # Restore the original journal function for the attack phase; writer totals
    # in the final audit are replaced with the combined successor totals.
    f = runner.verify(OUT, BANK, CAL)
    banks = runner.bind(OUT, BANK, CAL)
    key = configured_key()
    runner.generate_attacks(OUT, key)
    runner.score_documents(OUT, BANK, ROOT, banks, f)
    rows = runner.select_attacks(OUT)
    runner.review_packet(OUT)
    runner.freeze(OUT / "RESULT.json", runner.summarize(OUT, rows))
    provider = {"writer": combined_totals(),
                "attack": runner.budget.journal(
                    OUT, runner.rt.sha(OUT / "FREEZE.json"), "attack").totals()}
    runner.freeze(OUT / "AUDIT.json", {
        "freeze_sha256": runner.rt.sha(OUT / "FREEZE.json"),
        "seals": {name: runner.rt.sha(OUT / name) for name in (
            "WRITING_COMPLETE.json", "ATTACK_GENERATION_COMPLETE.json", "RAW_GRAPH_SEAL.json",
            "SCORING_COMPLETE.json", "SELECTIONS_COMPLETE.json")},
        "same_positive_negative_parser_normalizer_matcher_statistics": True,
        "provider": provider, "missing_human_quality": True,
        "scientific_closure": False, "successor": "endpoint/v5-six-worker-uncapped"})
    runner.freeze(OUT / "TERMINAL.json", {
        "status": "MACHINE_ENDPOINT_COMPLETE_HUMAN_QUALITY_PENDING",
        "result_sha256": runner.rt.sha(OUT / "RESULT.json"),
        "audit_sha256": runner.rt.sha(OUT / "AUDIT.json")})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("preflight", "orchestrate", "worker"))
    ap.add_argument("worker", type=int, nargs="?")
    args = ap.parse_args()
    if args.mode == "worker":
        worker(args.worker)
    elif args.mode == "preflight":
        preflight()
    else:
        orchestrate()
