#!/usr/bin/env python3
"""Restore split assets from this publication and verify SHA256."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    manifest = json.loads(Path(__file__).with_name("MANIFEST.json").read_text())
    for item in manifest["split_assets"]:
        target = args.root / item["original"]
        temporary = target.with_name(target.name + ".reconstructing")
        target.parent.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256()
        try:
            with temporary.open("wb") as output:
                for part in item["parts"]:
                    source = args.root / part["path"]
                    data = source.read_bytes()
                    if hashlib.sha256(data).hexdigest() != part["sha256"]:
                        raise ValueError(f"Part checksum mismatch: {source}")
                    digest.update(data)
                    output.write(data)
            if digest.hexdigest() != item["sha256"] or temporary.stat().st_size != item["bytes"]:
                raise ValueError(f"Asset checksum mismatch: {target}")
            temporary.replace(target)
            print(f"Verified: {item['original']}")
        finally:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
