"""Preserve fetched JSON bytes and validate local cross-artifact SHA bindings."""
import base64
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path("/Users/bytedance/AMR")
OUT = ROOT / "experiments/swan_research_completion_20261102/atomic_scoring1"
data = json.loads(Path("/tmp/atomic_scoring1_final_export.json").read_text())
manifest = {}
for name, record in data["files"].items():
    relative = Path(name)
    assert not relative.is_absolute() and ".." not in relative.parts
    payload = base64.b64decode(record["base64"], validate=True)
    identity = hashlib.sha256(payload).hexdigest()
    assert identity == record["sha256"]
    path = OUT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == payload
    else:
        path.write_bytes(payload)
    manifest[name] = identity

read = lambda name: json.loads((OUT / name).read_text())
sha = lambda name: hashlib.sha256((OUT / name).read_bytes()).hexdigest()
assert read("TERMINAL.json")["result_sha256"] == read("RESULT_AGGREGATE.json")["source_result_sha256"]
assert read("TERMINAL.json")["audit_sha256"] == sha("AUDIT.json")
assert read("SOURCE_AUDIT_BEFORE.json") == read("SOURCE_AUDIT_AFTER.json")
assert read("readiness/TERMINAL.json")["result_sha256"] == sha("readiness/RESULT.json")
assert read("readiness/TERMINAL.json")["audit_sha256"] == sha("readiness/AUDIT.json")
assert read("bank/TERMINAL.json")["result_sha256"] == sha("bank/RESULT.json")
assert read("bank/TERMINAL.json")["audit_sha256"] == sha("bank/AUDIT.json")
assert read("FREEZE.json")["source_reference_sha256"] == sha("SOURCE_REFERENCE.json")
assert read("FREEZE.json")["environment_sha256"] == sha("RUNTIME_ENVIRONMENT.json")
for action in ("readiness", "run"):
    receipt = read("queue/" + action + "_TERMINAL.json")
    assert receipt["status"] == "success"
    assert receipt["manifest_sha256"] == sha("queue/MANIFEST.json")
assert read("FINAL_AUDIT.json")["closure"] is True
extras = {
    "SCORING_CODE.tar.gz": Path("/tmp/atomic_scoring1_code.tar.gz"),
    "INSTALL_DEPENDENCIES.py": Path("/tmp/install_atomic_scoring_deps1.py"),
    "FINAL_AUDIT_SOURCE.py": Path("/tmp/audit_atomic_scoring1_20261103.py"),
}
for name, source in extras.items():
    shutil.copyfile(source, OUT / name)
    manifest[name] = sha(name)
(OUT / "SHA256.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
print(json.dumps({"status": "LOCAL_DELIVERY_VERIFIED", "files": len(manifest),
                  "final_audit": read("FINAL_AUDIT.json"),
                  "result": read("RESULT_AGGREGATE.json"),
                  "readiness": read("readiness/RESULT.json")}, indent=2))
