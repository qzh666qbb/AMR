from collections import Counter
import hashlib
import importlib
import json
from pathlib import Path
import sys
import time

root = Path("/workspace/swan-elastic-reconstruct")
old = root / "normal_completion1_runtime"
cal = root / "independent_calibration2_runtime"
code = cal / "private/code"
sys.path[:0] = [str(code / "scripts"), str(code),
               str(code / "third_party/swan_s2match_runtime_711a231d")]
import run_multiscale_transfer as rt
import run_swan_independent_calibration1 as calibration
matcher = object.__new__(calibration.Matcher)
matcher.mod = importlib.import_module("s2match")
matcher.logger = rt.BoundLogger()
matcher.logger.warning = matcher.logger.error
matcher.mod.log_helper = importlib.import_module("amr_py3").log_helper = matcher.logger
matcher.glove = root / "vectors/glove.6B.100d.txt"
assert rt.sha(matcher.glove) == rt.read(cal / "FREEZE.json")["glove_sha256"]
vectors = matcher.mod.load_vecs(str(matcher.glove))
matcher.mod.load_vecs = lambda _: vectors
bank = [r["normalized_template_amr"] for r in rt.read(old / "private/amr_bank_50.json")]
design = rt.read(old / "private/ALIGNMENT_DESIGN.json")
ids = design["positive_development"]
rows, cache = [], {}
started = time.monotonic()
for source in ids:
    for attempt in range(4):
        path = old / "private/attempts" / (source + f"-slot-00-attempt-{attempt:02d}.json")
        if not path.exists():
            continue
        a = rt.read(path)
        graph = a.get("candidate_template")
        scores = None
        if graph:
            if graph not in cache:
                cache[graph] = [matcher.fresh(graph, t) for t in bank]
            scores = cache[graph]
        rows.append({"source_id": source, "attempt": attempt, "attempt_sha256": rt.sha(path),
                     "old_accepted": a["accepted"], "old_rejection": a.get("rejection"),
                     "old_score": a.get("score"), "max_bank_score": max(scores) if scores else None,
                     "argmax_bank": scores.index(max(scores)) if scores else None,
                     "valid_sentence": a.get("rejection") is None and graph is not None,
                     "new_accepted_same_length": a.get("rejection") is None and
                     scores is not None and max(scores) >= .75})
result = {"scope": "first four already paid candidates from slot zero of 40 development sources",
          "confirmation_sources_used": 0, "rows": rows, "n": len(rows),
          "old_accepted": sum(r["old_accepted"] for r in rows),
          "any_bank_same_length": sum(r["new_accepted_same_length"] for r in rows),
          "any_bank_ignoring_length": sum(r["max_bank_score"] is not None and
                                        r["max_bank_score"] >= .75 for r in rows),
          "seconds": time.monotonic() - started, "new_provider_calls": 0, "new_parser_calls": 0}
print(json.dumps(result, indent=2))
