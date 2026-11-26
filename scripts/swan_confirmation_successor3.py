"""W04 v3 continuation after a non-object provider response.

The v2 ledger is read-only.  Its unresolved reservation is retained once and
never dispatched again; a fresh v3 ledger continues the unchanged cohort.
"""
from __future__ import annotations

from types import SimpleNamespace

import swan_confirmation_successor2 as previous

BUDGET = previous.BUDGET
run = previous.run
load = previous.load
sha256 = previous.sha256
source_of = previous.source_of
_parent_journal = previous.Journal
_parent_unavailable = previous.unavailable
_parent_validate_document = previous.validate_document
ROOT = previous.ROOT
OUT = ROOT / "experiments/swan_v4_independent_confirmation3"
PARENT = ROOT.parent / "v4_confirmation2_runtime/experiments/swan_v4_independent_confirmation2"


def unavailable(journal):
    return _parent_unavailable(journal)


def validate_document(source, path):
    """Validate an inherited document through its original lineage adapter."""
    reference = load(OUT / "SOURCE_REFERENCE.json")
    relative = str(path.relative_to(OUT))
    if relative not in reference["inherited_documents"]:
        return previous.ORIGINAL_VALIDATE(source, path)
    parent_parent = previous.Path(load(PARENT / "SOURCE_REFERENCE.json")["parent"])
    saved_out, saved_parent, saved_run_out = previous.OUT, previous.PARENT, run.OUT
    try:
        previous.OUT, previous.PARENT, run.OUT = PARENT, parent_parent, PARENT
        return _parent_validate_document(source, PARENT / relative)
    finally:
        previous.OUT, previous.PARENT, run.OUT = saved_out, saved_parent, saved_run_out


class Journal(BUDGET.Journal):
    """Fresh ledger with a read-only v1+v2 lineage."""

    def __init__(self, out, parent, send=None):
        BUDGET.CAPS = {"pilot": (run.CALL_CAP, run.COST_CAP)}
        parent_root = previous.Path(load(parent / "SOURCE_REFERENCE.json")["parent"])
        inherited = _parent_journal(parent, parent_root, None)
        calls = dict(inherited.previous.calls)
        if set(calls) & set(inherited.calls):
            raise BUDGET.GlobalStop("Duplicate request in inherited generations")
        calls.update(inherited.calls)
        self.previous = SimpleNamespace(calls=calls, totals=inherited.totals)
        unavailable(self.previous)
        BUDGET.Journal.__init__(self, out, "pilot", run.CALL_CAP, send,
                                sha256(out / "FREEZE.json"))
        if set(self.previous.calls) & set(self.calls):
            raise BUDGET.GlobalStop("Duplicate request across generations")
        unavailable(self)

    def totals(self):
        current, inherited = BUDGET.Journal.totals(self), self.previous.totals()
        for key in ("calls", "actual_peak_nanodollars", "exposure_nanodollars",
                    "uncertain_or_invalid_calls"):
            current[key] += inherited[key]
        current["inherited_calls"] = inherited["calls"]
        current["inherited_exposure_nanodollars"] = inherited["exposure_nanodollars"]
        return current

    def _parse(self, payload, reserve):
        if not isinstance(payload, dict):
            raise BUDGET.DocumentFailure("request_uncertain_no_retry")
        return BUDGET.Journal._parse(self, payload, reserve)

    def request(self, call_id, user_text, system_text, max_tokens, temperature, top_p):
        if call_id in self.previous.calls:
            raise BUDGET.GlobalStop("Inherited requests are permanently non-replayable")
        if call_id in self.calls:
            call = self.calls[call_id]
            if call["terminal"] is None or call["terminal"]["kind"] != "complete":
                raise BUDGET.DocumentFailure("request_uncertain_no_retry")
            if call["reserve"]["request"] != BUDGET.body_for(
                    user_text, system_text, max_tokens, temperature, top_p):
                raise BUDGET.GlobalStop("Changed request on checkpoint replay")
            value = self._parse(load(self.folder / "responses" / (call_id + ".json")),
                                call["reserve"]["reserve"])
            return {**value, "call_sha256": call["terminal"]["response_sha256"]}
        try:
            return BUDGET.Journal.request(
                self, call_id, user_text, system_text, max_tokens, temperature, top_p)
        except BUDGET.DocumentFailure as exc:
            if str(exc) != "empty_model_output":
                raise
            return self.request(call_id, user_text, system_text,
                                max_tokens, temperature, top_p)


def configure():
    previous.OUT = OUT
    previous.PARENT = PARENT
    previous.configure()
    previous.Journal = Journal
    previous.unavailable = unavailable
    previous.validate_document = validate_document
    run.validate_document = validate_document


def main():
    configure()
    return previous.main()


if __name__ == "__main__":
    raise SystemExit(main())
