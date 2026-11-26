"""Audit exact source/template separation for the independent-bank endpoint.

The worker emits counts and hashes only.  It never emits source text, prompts,
or template bodies, so it can be run remotely without copying sealed inputs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys


FILES = {
    "bank_inputs": "independent_banks2_runtime/private/BANK_INPUTS.json",
    "bank_result": "independent_banks2_runtime/RESULT.json",
    "calibration_inputs": "independent_calibration2_runtime/private/INPUTS.json",
    "calibration_binding": "independent_calibration2_runtime/private/BANK_BINDING.json",
    "calibration_freeze": "independent_calibration2_runtime/FREEZE.json",
    "endpoint_sources": "independent_endpoint2_runtime/private/SOURCES.json",
    "endpoint_binding": "independent_endpoint2_runtime/private/BANK_BINDING.json",
    "endpoint_detector_binding": "independent_endpoint2_runtime/private/DETECTOR_BINDING.json",
    "endpoint_freeze": "independent_endpoint2_runtime/FREEZE.json",
}


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest_json(value) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return digest_bytes(payload)


def read(root: Path, name: str):
    return json.loads((root / FILES[name]).read_text())


def cohort(rows, role, hash_key):
    selected = [row for row in rows if row["role"] == role]
    by_id = {}
    for row in selected:
        source_id = row["source_id"]
        source_hash = row[hash_key]
        if source_id in by_id and by_id[source_id] != source_hash:
            raise ValueError(f"source id changes content in {role}")
        by_id[source_id] = source_hash
    hashes = list(by_id.values())
    return {
        "records": len(selected),
        "unique_source_ids": len(by_id),
        "unique_text_sha256": len(set(hashes)),
        "duplicate_text_hashes": len(hashes) - len(set(hashes)),
        "id_set_sha256": digest_json(sorted(by_id)),
        "text_hash_set_sha256": digest_json(sorted(set(hashes))),
        "ids": set(by_id),
        "hashes": set(hashes),
    }


def endpoint_cohorts(rows):
    result = {}
    for role in sorted({row["role"] for row in rows}):
        result["endpoint_" + role] = cohort(rows, role, "source_text_sha256")
    return result


def public_summary(record):
    return {key: value for key, value in record.items() if key not in {"ids", "hashes"}}


def audit_root(root: Path):
    bank_rows = read(root, "bank_inputs")
    calibration_rows = read(root, "calibration_inputs")
    endpoint_rows = read(root, "endpoint_sources")
    calibration_binding = read(root, "calibration_binding")
    endpoint_binding = read(root, "endpoint_binding")
    bank_result = read(root, "bank_result")

    cohorts = {}
    for role in sorted({row["role"] for row in bank_rows}):
        cohorts[role] = cohort(bank_rows, role, "text_sha256")
    # Conditions intentionally alter the same source text while retaining its
    # source id.  Use the clean row as the canonical identity for separation.
    clean_calibration_rows = [
        row for row in calibration_rows if row.get("condition") == "clean"
    ]
    for role in sorted({row["role"] for row in clean_calibration_rows}):
        cohorts[role] = cohort(clean_calibration_rows, role, "text_sha256")
    cohorts.update(endpoint_cohorts(endpoint_rows))

    pairs = {}
    names = sorted(cohorts)
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            pairs[left + "__" + right] = {
                "source_id_overlap": len(cohorts[left]["ids"] & cohorts[right]["ids"]),
                "exact_text_sha256_overlap": len(
                    cohorts[left]["hashes"] & cohorts[right]["hashes"]
                ),
            }

    base_banks = {key: value for key, value in endpoint_binding["banks"].items()
                  if key in {"public", "a", "b"}}
    bank_pairs = {}
    bank_names = sorted(base_banks)
    for i, left in enumerate(bank_names):
        for right in bank_names[i + 1:]:
            bank_pairs[left + "__" + right] = len(
                set(base_banks[left]) & set(base_banks[right])
            )

    file_hashes = {
        name: digest_bytes((root / relative).read_bytes())
        for name, relative in FILES.items()
    }
    source_separation = all(
        row["source_id_overlap"] == 0 and row["exact_text_sha256_overlap"] == 0
        for row in pairs.values()
    )
    template_separation = all(value == 0 for value in bank_pairs.values())
    bank_payload_equal = all(
        calibration_binding.get(key) == endpoint_binding.get(key)
        for key in ("bank_result_sha256", "bank_terminal_sha256", "banks")
    )
    freeze_field_equal = (
        calibration_binding.get("calibration_freeze_sha256")
        == endpoint_binding.get("calibration_freeze_sha256")
    )
    result_literal = bank_result.get("literal_template_overlaps", {})
    result_literal_zero = bool(result_literal) and all(v == 0 for v in result_literal.values())

    return {
        "schema": "swan-crossbank-exact-leakage-audit-v1",
        "scope": "exact source identifiers, exact text hashes, exact template strings, bindings",
        "exclusions": [
            "semantic near-duplicate detection",
            "publisher or event-level overlap without an exact text hash match",
            "quality, detector performance, and attack outcomes",
        ],
        "source_root_label": "remote_swan_runtime",
        "files": file_hashes,
        "cohorts": {name: public_summary(value) for name, value in cohorts.items()},
        "pairwise_source_overlap": pairs,
        "template_banks": {
            name: {"size": len(values), "unique": len(set(values)),
                   "set_sha256": digest_json(sorted(set(values)))}
            for name, values in base_banks.items()
        },
        "pairwise_exact_template_overlap": bank_pairs,
        "saved_result_literal_template_overlap": result_literal,
        "checks": {
            "all_cohorts_internally_exact_text_unique": all(
                value["duplicate_text_hashes"] == 0 for value in cohorts.values()
            ),
            "all_pairwise_source_ids_and_exact_texts_disjoint": source_separation,
            "base_template_banks_exactly_disjoint": template_separation,
            "saved_result_reports_zero_literal_template_overlap": result_literal_zero,
            "calibration_and_endpoint_bank_payloads_identical": bank_payload_equal,
            "calibration_freeze_field_equal_between_bindings": freeze_field_equal,
            "calibration_binding_freeze_matches_calibration_freeze": (
                calibration_binding.get("calibration_freeze_sha256")
                == file_hashes["calibration_freeze"]
            ),
            "endpoint_binding_freeze_field_matches_endpoint_freeze": (
                endpoint_binding.get("calibration_freeze_sha256")
                == file_hashes["endpoint_freeze"]
            ),
            "endpoint_has_separate_detector_binding": bool(
                read(root, "endpoint_detector_binding").get("calibration_terminal_sha256")
            ),
            "bank_result_sha_bound_in_both_consumers": (
                calibration_binding.get("bank_result_sha256")
                == endpoint_binding.get("bank_result_sha256")
                == file_hashes["bank_result"]
            ),
        },
    }


def remote_audit(connection_file: Path, root: str):
    lines = [line.strip() for line in connection_file.read_text().splitlines() if line.strip()]
    command = next(shlex.split(line) for line in lines if line.startswith("ssh "))
    secret_lines = [line for line in lines if not line.startswith("ssh ")]
    env = os.environ.copy()
    if secret_lines:
        secret = re.sub(
            r"^(?:密码|password|pass|pwd)\s*[:：=]\s*", "", secret_lines[0], flags=re.I
        )
        env["SSHPASS"] = secret
        prefix = ["sshpass", "-e"]
        auth = ["-o", "NumberOfPasswordPrompts=1"]
    else:
        prefix = []
        auth = ["-o", "BatchMode=yes"]
    remote = "python3 - --worker --root " + shlex.quote(root)
    proc = subprocess.run(
        prefix + ["ssh", "-o", "ConnectTimeout=10"] + auth + command[1:] + [remote],
        input=Path(__file__).read_text(), capture_output=True, text=True, env=env, timeout=120,
    )
    if proc.returncode:
        raise RuntimeError(f"remote audit failed with exit {proc.returncode}")
    return json.loads(proc.stdout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--root")
    parser.add_argument("--connection-file")
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(audit_root(Path(args.root)), sort_keys=True))
        return
    if not args.output:
        parser.error("--output is required")
    if args.connection_file:
        result = remote_audit(Path(args.connection_file), args.root)
    elif args.root:
        result = audit_root(Path(args.root))
    else:
        parser.error("provide --root or --connection-file")
    result["audit_script_sha256"] = digest_bytes(Path(__file__).read_bytes())
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
