"""Resume endpoint v2 with an immutable unresolved transport intent."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

ROOT = Path("/workspace/swan-elastic-reconstruct")
OUT = ROOT / "independent_endpoint2_runtime"
BANK = ROOT / "independent_banks2_runtime"
CAL = ROOT / "independent_calibration2_runtime"
ASSETS = ROOT


def load_symbol(code, profile):
    spec = importlib.util.spec_from_file_location("endpoint3_" + profile,
        code / "scripts/symbol_prompt_completion1_budget.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Composite:
    def __init__(self, code, endpoint_budget, out, contract, phase, send=None):
        parameters, calls, money = endpoint_budget.PROFILES[phase]
        self.module = load_symbol(code, phase)
        self.module.PARAMETERS = parameters
        self.module.CALL_CAP, self.module.MONEY_CAP = calls, money
        original_parse = self.module.parse

        def reserve(body):
            if {k: v for k, v in body.items() if k != "messages"} != parameters:
                raise self.module.IntegrityError("profile_parameters_changed")
            size = len(json.dumps(body, ensure_ascii=True).encode())
            if size > 32768:
                raise self.module.BudgetPause("request_exceeds_frozen_byte_bound")
            return {"input_tokens": size + 1024, "output_tokens": parameters["max_tokens"],
                    "nanodollars": (size + 1024) * 300 + parameters["max_tokens"] * 1200}

        self.module.reserve, self.module.parse = reserve, original_parse
        self.parent = self.module.Journal.__new__(self.module.Journal)
        self.parent.out = out / "private/provider" / phase
        self.parent.contract, self.parent.send = contract, None
        self.parent.path = self.parent.out / "private/calls/journal.jsonl"
        self.parent.events, self.parent.calls = [], {}
        for line in self.parent.path.read_bytes().splitlines():
            self.parent.accept(json.loads(line))
        self.current = self.module.Journal(
            out / "private/provider" / phase / "successor3", contract, send)
        if set(self.parent.calls) & set(self.current.calls):
            raise self.module.IntegrityError("successor_call_overlap")
        self.send = send

    def totals(self):
        old, new = self.parent.totals(), self.current.totals()
        return {"calls": old["calls"] + new["calls"],
                "exposure_nanodollars": old["exposure_nanodollars"] + new["exposure_nanodollars"],
                "uncertain_calls": old["uncertain_calls"] + new["uncertain_calls"],
                "inherited_calls": old["calls"]}

    def request(self, call_id, messages):
        if call_id in self.parent.calls:
            call = self.parent.calls[call_id]
            if call["intent"]["body"] != dict(self.module.PARAMETERS, messages=messages):
                raise self.module.IntegrityError("inherited_request_binding_changed")
            if call["complete"] is None:
                return {"text": "", "finish_reason": "length", "usage": {},
                        "nanodollars": call["intent"]["allowance"]["nanodollars"],
                        "model": self.module.PARAMETERS["model"], "fingerprint": None}
            allowance = call["intent"]["allowance"]
            return self.module.parse(self.module.load(
                self.parent.out / "private/calls" / (call_id + ".json")), allowance)
        self.current.send = self.send
        return self.current.request(call_id, messages)


def main():
    code = OUT / "private/code"
    import sys
    sys.path[:0] = [str(code), str(code / "scripts")]
    import run_swan_independent_endpoint1 as runner
    original = runner.budget.journal

    def journal(out, contract, phase, send=None):
        if phase == "writer":
            return Composite(code, runner.budget, Path(out), contract, phase, send)
        return original(out, contract, phase, send)

    runner.budget.journal = journal
    f = runner.verify(OUT, BANK, CAL)
    banks = runner.bind(OUT, BANK, CAL)
    old = json.loads((ROOT / "independent_endpoint1_runtime/private/queue/MANIFEST.json").read_text())
    keys = {job["argv"][job["argv"].index("--key-file") + 1]
            for job in old["jobs"] if "--key-file" in job["argv"]}
    if len(keys) != 1:
        raise RuntimeError("Configured credential reference changed")
    key = runner.Path(next(iter(keys)))
    runner.write_documents(OUT, BANK, ASSETS, banks, key, f)
    runner.generate_attacks(OUT, key)
    runner.score_documents(OUT, BANK, ASSETS, banks, f)
    rows = runner.select_attacks(OUT)
    runner.review_packet(OUT)
    runner.freeze(OUT / "RESULT.json", runner.summarize(OUT, rows))
    runner.freeze(OUT / "AUDIT.json", {
        "freeze_sha256": runner.rt.sha(OUT / "FREEZE.json"),
        "seals": {name: runner.rt.sha(OUT / name) for name in (
            "WRITING_COMPLETE.json", "ATTACK_GENERATION_COMPLETE.json", "RAW_GRAPH_SEAL.json",
            "SCORING_COMPLETE.json", "SELECTIONS_COMPLETE.json")},
        "same_positive_negative_parser_normalizer_matcher_statistics": True,
        "provider": {phase: journal(OUT, runner.rt.sha(OUT / "FREEZE.json"), phase).totals()
                     for phase in ("writer", "attack")},
        "missing_human_quality": True, "scientific_closure": False,
        "successor": "endpoint/v3-unresolved-intent-retained"})
    runner.freeze(OUT / "TERMINAL.json", {
        "status": "MACHINE_ENDPOINT_COMPLETE_HUMAN_QUALITY_PENDING",
        "result_sha256": runner.rt.sha(OUT / "RESULT.json"),
        "audit_sha256": runner.rt.sha(OUT / "AUDIT.json")})


if __name__ == "__main__":
    main()
