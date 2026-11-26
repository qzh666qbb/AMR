"""Replay existing API ledger read-only; never dispatch or repair a request."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

out = Path("/workspace/swan-elastic-reconstruct/normal_completion1_runtime")
sys.path[:0] = [str(out / "private/code"), str(out / "private/code/scripts")]
import swan_final1_budget as budget
budget.CAPS = {"main": (160000, 40_000_000_000), "llm_null": (640000, 15_000_000_000)}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
report = {}
for phase in ("main", "llm_null"):
    path = out / "private" / phase / "journal.jsonl"
    if not path.exists():
        report[phase] = {"journal_exists": False}
        continue
    before = sha(path)
    journal = budget.Journal(out, phase, 1, None, sha(out / "FREEZE.json"), allow_halted=True)
    unresolved = []
    for call_id, call in journal.calls.items():
        terminal = call["terminal"]
        if terminal is None or terminal["kind"] != "complete":
            unresolved.append({
                "call_id_sha256": hashlib.sha256(call_id.encode()).hexdigest(),
                "terminal": terminal["kind"] if terminal else None,
                "saved_response_exists": (journal.folder / "responses" / (call_id + ".json")).exists(),
                "reserved_nanodollars": call["reserve"]["reserve"]["nanodollars"]})
    assert sha(path) == before
    report[phase] = {"journal_sha256": before, "chain_and_response_sha_verified": True,
                     "totals": journal.totals(),
                     "event_kinds": dict(Counter(e["kind"] for e in journal.events)),
                     "unresolved": unresolved, "journal_unchanged": True}
print(json.dumps({"phases": report, "new_provider_calls": 0}, indent=2))
