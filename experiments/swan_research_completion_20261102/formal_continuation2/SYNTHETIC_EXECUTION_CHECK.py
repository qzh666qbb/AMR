"""Synthetic 800-source execution/restart verification; no external API."""
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path[:0] = ["/Users/bytedance/AMR/scripts", "/Users/bytedance/AMR"]
import swan_null_successor2 as runner
from swan_final1_common import freeze, sha256


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    parent, out = root / "parent", root / "successor"
    for folder in (parent, out):
        freeze(folder / "FREEZE.json", {"files": {}, "synthetic": True})
    planned = [{"allocation_id": "source%04d" % i, "generation_prompt": "Synthetic context."}
               for i in range(800)]
    ids = [r["allocation_id"] for r in planned]
    freeze(out / "private/ALIGNMENT_DESIGN.json", {
        "llm_calibration": ids[:400], "llm_test": ids[400:]})
    freeze(out / "private/sources/calibration.json", planned[:400])
    freeze(out / "private/sources/test.json", planned[400:])
    def response():
        return {"id": "synthetic", "model": runner.budget.MODEL,
                "usage": {"prompt_tokens": 10, "completion_tokens": 12},
                "choices": [{"message": {"content": "Alice carefully inspected the newly repaired laboratory equipment."},
                             "finish_reason": "stop"}]}
    runner.budget.CAPS = dict(runner.normal.CAPS)
    prior = runner.budget.Journal(parent, "llm_null", 800, lambda _: response(),
                                 sha256(parent / "FREEZE.json"))
    prior.request(ids[0] + "-null-slot-00-attempt-00", "old", "", 50, .7, .9)
    doc = {"source_id": ids[0], "text": "", "sentences": [], "eligible": False,
           "failure": "slot_exhausted", "words": 0, "freeze_sha256": sha256(parent / "FREEZE.json")}
    path = out / "private/null_documents" / (ids[0] + ".json")
    freeze(path, {**doc, "record_sha256": runner.normal.rt.digest(json.dumps(doc, sort_keys=True))})
    def disconnect(_):
        raise TimeoutError("synthetic")
    prior.send = disconnect
    try:
        prior.request(ids[1] + "-null-slot-00-attempt-00", "unknown", "", 50, .7, .9)
    except runner.budget.DocumentFailure:
        pass
    reference = {"inherited_null_documents": {str(path.relative_to(out)): sha256(path)}}
    freeze(out / "SOURCE_REFERENCE.json", reference)
    actual = []
    def send(body):
        actual.append(body)
        return response()
    def exhausted_slot(out, source, slot, context, journal, tokenize):
        cid = source["allocation_id"] + f"-null-slot-{slot:02d}-attempt-00"
        result = journal.request(cid, context, "", 50, .7, .9)
        return {"text": result["text"], "accepted": False}
    with patch.object(runner.normal, "tokenizer", return_value=lambda text: [text]), \
         patch.object(runner.normal, "null_slot", side_effect=exhausted_slot):
        runner.execute(out, parent, send, lambda: reference)
        first = sha256(out / "TERMINAL.json")
        runner.execute(out, parent, lambda _: (_ for _ in ()).throw(AssertionError("Duplicate send")),
                       lambda: reference)
    result = json.loads((out / "RESULT.json").read_text())
    assert len(actual) == 798
    assert result["completed_sources"] == 800 and result["missing_response_sources"] == 1
    assert result["budget"]["calls"] == 800
    assert result["coverage"] == {
        "llm_calibration": {"eligible": 0, "n": 400},
        "llm_test": {"eligible": 0, "n": 400}}
    assert result["budget"]["exposure_nanodollars"] == prior.totals()["exposure_nanodollars"] + 798 * 17400
    assert first == sha256(out / "TERMINAL.json")
    assert json.loads((out / "private/null_documents" / (ids[1] + ".json")).read_text())["failure"] \
        == "missing_response_source_unavailable"
    print(json.dumps({"status": "PASS", "synthetic_only": True,
        "completed_denominator": 800, "missing_sources": 1, "new_simulated_calls": len(actual),
        "zero_duplicate_calls_on_terminal_replay": True, "cost_carried_once": True,
        "complete_400_400_coverage": True, "terminal_and_seal_replay": True}))
