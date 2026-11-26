"""Install pinned scoring-only overlay; leave shared site-packages untouched."""
import json
from pathlib import Path
import subprocess
import sys

root = Path("/workspace/swan-elastic-reconstruct/atomic_scoring_dependencies1")
if root.exists():
    raise RuntimeError("Fresh dependency directory required")
root.mkdir(mode=0o700)
(root / "wheels").mkdir()
packages = ["sentence-transformers==3.2.1", "scikit-learn==1.6.1",
            "Pillow==11.0.0", "joblib==1.4.2", "threadpoolctl==3.5.0"]
(root / "requirements.txt").write_text("\n".join(packages) + "\n")
commands = [
    [sys.executable, "-m", "pip", "download", "--disable-pip-version-check",
     "--no-cache-dir", "--only-binary=:all:", "--no-deps", "--dest", str(root / "wheels"), *packages],
    [sys.executable, "-m", "pip", "install", "--disable-pip-version-check",
     "--no-index", "--no-deps", "--no-compile", "--target", str(root / "overlay"),
     "--find-links", str(root / "wheels"), *packages],
]
for index, command in enumerate(commands):
    with (root / ("install_%d.log" % index)).open("w") as log:
        result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        print((root / ("install_%d.log" % index)).read_text()[-4000:])
        raise RuntimeError("Dependency installation failed")
print(json.dumps({"status": "OVERLAY_INSTALLED", "pins": packages,
                  "shared_environment_modified": False}))
