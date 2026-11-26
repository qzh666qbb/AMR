"""Export the sealed full support universe for private human review."""
import base64
import gzip
import hashlib
import json
from pathlib import Path

out = Path("/workspace/swan-elastic-reconstruct/atomic_alignment_scoring1_runtime")
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text())
freeze_sha = sha(out / "FREEZE.json")
assert freeze_sha == "3bf00933100034b0f7f846e46ec8980c1fa589b4de0fbd33853d4443acf9b07b"
seal = read(out / "OBSERVATION_SEAL.json")
assert sha(out / "private/BLIND_INPUTS.json") == seal["blind_inputs_sha256"]
assert sha(out / "private/POST_SELECTION_SCORES.json") == seal["post_selection_scores_sha256"]
blind = read(out / "private/BLIND_INPUTS.json")
common = {r["row_id"]: r["universe"] for r in read(out / "private/POST_SELECTION_SCORES.json")}
rows = [{k: r[k] for k in ("row_id", "text", "candidate_texts", "candidate_amrs", "events")}
        | {"pairs": common[r["row_id"]]} for r in blind]
assert len(rows) == 84 and sum(len(r["pairs"]) for r in rows) == 23229
packet = {
    "schema": "atomic-support-private-review/v1", "freeze_sha256": freeze_sha,
    "prediction_seal_sha256": sha(out / "PREDICTION_SEAL.json"),
    "blind_inputs_sha256": seal["blind_inputs_sha256"], "rows": rows,
    "scope": "short development only; no formal calibration or test roles",
    "scores_included": False, "predicted_alignment_included": False,
}
payload = json.dumps(packet, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
print(json.dumps({"sha256": hashlib.sha256(payload).hexdigest(),
                  "gzip_base64": base64.b64encode(gzip.compress(payload)).decode()}))
