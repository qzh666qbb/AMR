"""Read-only review and formal endpoint readiness inventory, no source text output."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path("/workspace/swan-elastic-reconstruct")
ATOMIC = ROOT / "atomic_alignment_scoring1_runtime"
NORMAL = ROOT / "normal_completion1_runtime"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text())
fsha = sha(ATOMIC / "FREEZE.json")
psha = sha(ATOMIC / "PREDICTION_SEAL.json")
sys.path[:0] = [str(ATOMIC / "private/code"), str(ATOMIC / "private/code/scripts")]
from collect_atomic_alignment_oracle1 import review_errors
from collect_atomic_alignment_oracle2 import resolve

seal = read(ATOMIC / "OBSERVATION_SEAL.json")
assert sha(ATOMIC / "private/BLIND_INPUTS.json") == seal["blind_inputs_sha256"]
assert sha(ATOMIC / "private/POST_SELECTION_SCORES.json") == seal["post_selection_scores_sha256"]
score_rows = read(ATOMIC / "private/POST_SELECTION_SCORES.json")
common = {r["row_id"]: r["universe"] for r in score_rows}
packets = []
for folder in (ATOMIC / "private/human_review", ATOMIC / "private/submissions",
               ATOMIC / "submissions", ROOT / "atomic_alignment_completion3_runtime/private/human_review"):
    if not folder.exists():
        continue
    for p in sorted(folder.rglob("*.json")):
        value = read(p)
        labels = [pair for row in value.get("rows", []) for pair in row.get("pairs", [])]
        packets.append({"path": str(p), "sha256": sha(p), "rows": len(value.get("rows", [])),
                        "pairs": len(labels), "answered": sum(type(q.get("same_fact_supported")) is bool for q in labels),
                        "with_rationale": sum(bool(q.get("rationale", "").strip()) for q in labels),
                        "validation_errors": review_errors(value, fsha, psha)})
unfilled = [ATOMIC / "private/human_review" / ("reviewer%d_UNFILLED.json" % n) for n in (1, 2)]
labels, disputes, status = resolve(common, [read(p) for p in unfilled],
                                    [sha(p) for p in unfilled], fsha, psha)
normal = {"exists": NORMAL.exists()}
if NORMAL.exists():
    normal["freeze_sha256"] = sha(NORMAL / "FREEZE.json")
    normal["frozen_files_verified"] = sum(
        sha(NORMAL / p) == h for p, h in read(NORMAL / "FREEZE.json")["files"].items())
    normal["frozen_files"] = len(read(NORMAL / "FREEZE.json")["files"])
    design = read(NORMAL / "private/ALIGNMENT_DESIGN.json")
    normal["design_source_counts"] = {k: len(v) for k, v in design.items()}
    normal["artifacts"] = {}
    for name in ("MAIN_GENERATION_SEAL.json", "LLM_NULL_GENERATION_SEAL.json", "INPUT_SEAL.json",
                 "RESULT.json", "AUDIT.json", "TERMINAL.json", "HALT.json",
                 "alignment/FREEZE.json", "alignment/RESULT.json", "alignment/BASELINE_SELECTION.json",
                 "alignment/TERMINAL.json", "alignment/HALT.json"):
        p = NORMAL / name
        normal["artifacts"][name] = {"exists": p.exists(), "sha256": sha(p) if p.exists() else None}
    for p in sorted(NORMAL.glob("*HALT*.json")):
        value = read(p)
        normal.setdefault("halts", []).append({
            "file": p.name, "sha256": sha(p),
            **{k: v for k, v in value.items() if k in (
                "phase", "stage", "type", "resume_allowed", "scientific_result", "at")}})
    for folder in ("documents", "null_documents", "raw_graphs", "scores", "rows"):
        files = list((NORMAL / "private" / folder).glob("*.json"))
        summary = {"files": len(files)}
        if folder in ("documents", "null_documents"):
            summary["eligible"] = sum(read(p).get("eligible") is True for p in files)
        normal[folder] = summary
    normal["json_markers"] = [str(p.relative_to(NORMAL)) for p in NORMAL.glob("*.json")]
    normal["alignment_rows"] = len(list((NORMAL / "alignment/private/rows").glob("*.sha.json")))
print(json.dumps({
    "atomic_freeze_sha256": fsha, "prediction_seal_sha256": psha,
    "review_inventory": packets, "collector_status": status, "A2_computed_rows": len(labels),
    "required_rows_per_reviewer": len(common), "required_pairs_per_reviewer": sum(map(len, common.values())),
    "normal_formal": normal, "private_text_exported": False,
}, indent=2))
