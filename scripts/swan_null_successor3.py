"""W05 null-generation successor after a non-object provider response.

The parent reservation and response are retained and never replayed.  A future
non-object JSON response fails only its source while preserving the full
reservation; all other provider identity, usage, schema, and journal failures
remain global stops under the inherited contract.
"""
from __future__ import annotations

from types import SimpleNamespace

import swan_null_successor2 as previous

budget = previous.budget
normal = previous.normal
load = previous.load
sha256 = previous.sha256
source_of = previous.source_of
_parent_journal = previous.Journal
_parent_unavailable_sources = previous.unavailable_sources


def unavailable_sources(journal):
    return _parent_unavailable_sources(journal)


class Journal(budget.Journal):
    """A fresh ledger backed by a read-only two-generation parent chain."""

    def __init__(self, out, parent, send):
        budget.CAPS = dict(normal.CAPS)
        parent_root = previous.Path(load(parent / "SOURCE_REFERENCE.json")["root"])
        inherited = _parent_journal(parent, parent_root, None)
        calls = dict(inherited.previous.calls)
        overlap = set(calls) & set(inherited.calls)
        if overlap:
            raise budget.GlobalStop("Duplicate request in inherited generations")
        calls.update(inherited.calls)
        self.previous = SimpleNamespace(calls=calls, totals=inherited.totals)
        unavailable_sources(self.previous)
        budget.Journal.__init__(self, out, "llm_null", normal.CAPS["llm_null"][0],
                                send, sha256(out / "FREEZE.json"))
        if set(self.previous.calls) & set(self.calls):
            raise budget.GlobalStop("Duplicate request across generations")
        unavailable_sources(self)

    def totals(self):
        current = budget.Journal.totals(self)
        inherited = self.previous.totals()
        for key in ("calls", "actual_peak_nanodollars", "exposure_nanodollars",
                    "uncertain_or_invalid_calls"):
            current[key] += inherited[key]
        current["inherited_calls"] = inherited["calls"]
        current["inherited_exposure_nanodollars"] = inherited["exposure_nanodollars"]
        return current

    def _parse(self, payload, reserve):
        if not isinstance(payload, dict):
            # The durable reservation remains incomplete and therefore unavailable.
            # Raising DocumentFailure lets the frozen source loop retain its full
            # denominator and continue without replaying this request.
            raise budget.DocumentFailure("request_uncertain_no_retry")
        return budget.Journal._parse(self, payload, reserve)

    def request(self, call_id, user_text, system_text, max_tokens, temperature, top_p):
        if call_id in self.previous.calls:
            raise budget.GlobalStop("Inherited requests are permanently non-replayable")
        if call_id in self.calls:
            call = self.calls[call_id]
            if call["terminal"] is None or call["terminal"]["kind"] != "complete":
                raise budget.DocumentFailure("request_uncertain_no_retry")
            if call["reserve"]["request"] != budget.body_for(
                    user_text, system_text, max_tokens, temperature, top_p):
                raise budget.GlobalStop("Changed request on checkpoint replay")
            value = self._parse(load(self.folder / "responses" / (call_id + ".json")),
                                call["reserve"]["reserve"])
            return {**value, "call_sha256": call["terminal"]["response_sha256"]}
        try:
            return budget.Journal.request(
                self, call_id, user_text, system_text, max_tokens, temperature, top_p)
        except budget.DocumentFailure as exc:
            if str(exc) != "empty_model_output":
                raise
            return self.request(call_id, user_text, system_text,
                                max_tokens, temperature, top_p)


def execute(out, parent, send, verify_sources):
    """Run the inherited source loop with the v3 journal semantics."""
    original_journal = previous.Journal
    original_unavailable = previous.unavailable_sources
    try:
        previous.Journal = Journal
        previous.unavailable_sources = unavailable_sources
        return previous.execute(out, parent, send, verify_sources)
    finally:
        previous.Journal = original_journal
        previous.unavailable_sources = original_unavailable
