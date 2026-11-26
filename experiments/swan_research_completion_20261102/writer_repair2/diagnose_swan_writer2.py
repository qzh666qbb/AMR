"""Read-only writer attribution; no provider, parser or detector invocation."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

root = Path("/workspace/swan-elastic-reconstruct")
out = root / "normal_completion1_runtime"
sys.path[:0] = [str(out / "private/code/scripts"), str(out / "private/code")]
import swan_final1_budget as budget
budget.CAPS = {"main": (160000, 40_000_000_000)}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text())
word = re.compile(r"\b[A-Za-z]+(?:['’-][A-Za-z]+)*\b")
seal = read(out / "MAIN_GENERATION_SEAL.json")
for name, expected in seal["files"].items():
    assert sha(out / name) == expected
j = budget.Journal(out, "main", 1, None, sha(out / "FREEZE.json"), allow_halted=True)
attempts = [read(p) for p in sorted((out / "private/attempts").glob("*.json"))]
slots = [read(p) for p in sorted((out / "private/slots").glob("*.json"))]
counts, lengths, scores, reason_stop = Counter(), Counter(), Counter(), Counter()
examples = defaultdict(list)
for a in attempts:
    reason = a.get("rejection") or ("accepted" if a["accepted"] else "AMR_below_0.75")
    counts[reason] += 1
    lengths[len(word.findall(a["candidate"]))] += 1
    scores[str(a.get("score"))] += 1
    reason_stop[reason + ":" + a["stop_reason"]] += 1
    if len(examples[reason]) < 4:
        examples[reason].append({k: a.get(k) for k in (
            "call_id", "template", "candidate", "candidate_template", "score", "stop_reason")})
for s in slots:
    for cid, expected in s["attempt_file_hashes"].items():
        assert sha(out / "private/attempts" / (cid + ".json")) == expected
errors = [read(p) for p in (out / "private/local_errors").glob("*.json")]
logs = []
for folder in (root / "normal_formal2_queue", root / "normal_formal2_runtime/private"):
    for p in folder.glob("*.log"):
        lines = p.read_text(errors="replace").splitlines()
        # Report only exception types and code lines; no request/context/credentials.
        selected = [line for line in lines[-45:] if
                    line.startswith(("AttributeError:", "TypeError:", "    raise normal.",
                                     "    if normal.", "    normal.", "    eligible ="))]
        if selected:
            logs.append({"name": p.name, "trace": selected})
report = {
    "parent_freeze_sha256": sha(out / "FREEZE.json"),
    "main_seal_sha256": sha(out / "MAIN_GENERATION_SEAL.json"),
    "attempts": len(attempts), "slots": len(slots),
    "accepted_slots": sum(s["accepted"] for s in slots),
    "failure_attribution": dict(counts), "word_histogram": dict(sorted(lengths.items())),
    "score_histogram": dict(scores), "rejection_by_stop": dict(reason_stop),
    "local_errors": dict(Counter((e["operation"], e.get("exception_type"))
                                .__str__() for e in errors)),
    "budget": j.totals(), "all_completed_response_and_slot_hashes_verified": True,
    "formal_null_halt": read(root / "normal_formal2_runtime/HALT.json"),
    "sanitized_null_trace": logs, "private_examples": dict(examples),
    "new_provider_calls": 0, "new_parser_calls": 0,
}
print(json.dumps(report, ensure_ascii=False, indent=2))
