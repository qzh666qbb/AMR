import base64
import gzip
import hashlib
import json
from pathlib import Path
import shlex
import subprocess

out = Path("/Users/bytedance/AMR/experiments/swan_research_completion_20261102/assisted_semantic_review2")
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
seal = read(out / "LABEL_SEAL.json")
for rel, field in [("private/LABELS.json", "labels_sha256"), ("POLICY.json", "policy_sha256"),
                   ("private/DESCRIPTOR_RULES.json", "rules_sha256")]:
    assert sha(out / rel) == seal[field]
payload = {
    "labels": read(out / "private/LABELS.json"),
    "labels_raw_base64": base64.b64encode((out / "private/LABELS.json").read_bytes()).decode(),
    "label_seal": seal, "policy": read(out / "POLICY.json"),
}
packet = Path("/tmp/swan_assisted_scoring_packet2.json")
packet.write_text(json.dumps(payload))
packet.chmod(0o600)
source = Path("/tmp/swan_assisted_scoring_remote2.py")
code = source.read_text()
command = "/workspace/swan-elastic-reconstruct/.venv/bin/python -c " + shlex.quote(code)
response = subprocess.run(
    ["python3", "/tmp/swan_transfer_remote_20261102.py", str(packet)],
    input=command, text=True, capture_output=True, check=True)
envelope = json.loads(response.stdout)
raw = gzip.decompress(base64.b64decode(envelope["gzip_base64"]))
assert hashlib.sha256(raw).hexdigest() == envelope["sha256"]
assert sha(out / "private/LABELS.json") == seal["labels_sha256"]
assert not (out / "private/RESULT.json").exists()
(out / "private/RESULT.json").write_bytes(raw)
result = json.loads(raw)
for name in ("summary", "audit"):
    (out / (name.upper() + ".json")).write_text(json.dumps(result[name], ensure_ascii=False, indent=2) + "\n")
(out / "SCORING_SOURCE.py").write_text(code)
(out / "COLLECTION_SOURCE.py").write_text(Path(__file__).read_text())
(out / "REMOTE_RESULT_SEAL.json").write_text(json.dumps({
    "remote_and_local_result_sha256": envelope["sha256"],
    "scoring_code_sha256": sha(out / "SCORING_SOURCE.py"),
    "collector_code_sha256": sha(out / "COLLECTION_SOURCE.py"),
}, indent=2) + "\n")
print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
print(json.dumps({"audit": result["audit"]["status"],
                  "elapsed_seconds": result["audit"]["cpu_elapsed_seconds"]}))
