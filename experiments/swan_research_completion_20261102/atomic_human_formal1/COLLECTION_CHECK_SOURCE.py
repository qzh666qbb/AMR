"""Run the frozen collector on actual available packets; preserve missing labels."""
import hashlib
import json
from pathlib import Path
import sys
root = Path("/workspace/swan-elastic-reconstruct")
experiment = root / "atomic_alignment_scoring1_runtime"
destination = root / "atomic_alignment_human_collection1"
sys.path[:0] = [str(experiment / "private/code"), str(experiment / "private/code/scripts")]
from collect_atomic_alignment_oracle2 import collect
result = collect(experiment, [experiment / "private/human_review" /
                             ("reviewer%d_UNFILLED.json" % i) for i in (1, 2)], destination)
assert result["completed_support_rows"] == 0
print(json.dumps({"collection_result": {k: v for k, v in result.items() if k != "rows"},
                  "collection_audit": json.loads((destination / "AUDIT.json").read_text()),
                  "source_result_sha256": hashlib.sha256((destination / "RESULT.json").read_bytes()).hexdigest(),
                  "source_audit_sha256": hashlib.sha256((destination / "AUDIT.json").read_bytes()).hexdigest(),
                  "missing_A2_rows": sum(r["A2"] is None for r in result["rows"])}, indent=2))
