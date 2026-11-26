#!/usr/bin/env python3
"""Freeze the 30-document input bundle for the short-text multiparser replication."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "experiments" / "confirmation_mechanism30"
DEST = ROOT / "experiments" / "short_text_multiparser_replication1"
SUMMARY = SOURCE / "summary.json"
EXPECTED_SUMMARY_SHA256 = (
    "ce4772da0f0d4225d485a76105995676b423d944a99e5bb4c7f3a03e90e5b3bf"
)
CONDITIONS = ("original", "merged_sentence", "merged_exact_clause")
EXPECTED_UNITS = {"original": 5, "merged_sentence": 1, "merged_exact_clause": 5}
TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_sha256(value: object) -> str:
    return sha256_bytes(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    )


def lexical_tokens(sentences: list[str]) -> list[str]:
    return TOKEN_RE.findall(" ".join(sentences))


def main() -> None:
    summary_sha = file_sha256(SUMMARY)
    if summary_sha != EXPECTED_SUMMARY_SHA256:
        raise SystemExit(f"source summary SHA mismatch: {summary_sha}")
    summary = json.loads(SUMMARY.read_text())
    frozen_hashes = summary["input_sha256"]

    records = []
    for index in range(250, 280):
        prompt_id = f"c4-validation-{index}"
        relative = f"detected/punctuation-{prompt_id}.json"
        source_path = SOURCE / relative
        actual_sha = file_sha256(source_path)
        if frozen_hashes.get(relative) != actual_sha:
            raise SystemExit(f"source file SHA mismatch: {relative}")
        source = json.loads(source_path.read_text())
        record = source["record"]
        if record["prompt_id"] != prompt_id:
            raise SystemExit(f"prompt ID mismatch: {relative}")

        conditions = {}
        reference_tokens = None
        for condition in CONDITIONS:
            sentences = record["segments"][condition]
            if len(sentences) != EXPECTED_UNITS[condition]:
                raise SystemExit(f"unit count mismatch: {prompt_id}/{condition}")
            tokens = lexical_tokens(sentences)
            if reference_tokens is None:
                reference_tokens = tokens
            elif tokens != reference_tokens:
                raise SystemExit(f"lexical mismatch: {prompt_id}/{condition}")
            conditions[condition] = {
                "unit_count": len(sentences),
                "sentences": sentences,
                "sentence_sha256": [sha256_bytes(text.encode()) for text in sentences],
                "joined_text_sha256": sha256_bytes("\n".join(sentences).encode()),
            }

        source_lexical_sha = sha256_bytes(json.dumps(reference_tokens).encode())
        if source_lexical_sha != record["lexical_sha256"]:
            raise SystemExit(f"lexical SHA mismatch: {prompt_id}")
        records.append(
            {
                "prompt_id": prompt_id,
                "source_relative_path": relative,
                "source_file_sha256": actual_sha,
                "source_text_sha256": record["text_sha256"],
                "lexical_sha256": record["lexical_sha256"],
                "word_count": len(reference_tokens),
                "conditions": conditions,
            }
        )

    bundle = {
        "schema": "short_text_multiparser_replication_input_v1",
        "frozen_on": "2026-11-09",
        "source_summary_relative_path": "experiments/confirmation_mechanism30/summary.json",
        "source_summary_sha256": summary_sha,
        "condition_threshold_mapping": {
            "original": "clean",
            "merged_sentence": "semicolon_all",
            "merged_exact_clause": "semicolon_all",
        },
        "fixed_threshold_sensitivity": 2.33,
        "record_count": len(records),
        "records": records,
    }
    DEST.mkdir(parents=True, exist_ok=True)
    input_path = DEST / "INPUTS.json"
    input_path.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n")

    manifest = {
        "schema": "short_text_multiparser_replication_input_manifest_v1",
        "record_count": len(records),
        "condition_unit_counts": EXPECTED_UNITS,
        "source_summary_sha256": summary_sha,
        "inputs_sha256": file_sha256(input_path),
        "protocol_sha256": file_sha256(DEST / "PROTOCOL.md"),
        "preparation_script_sha256": file_sha256(Path(__file__)),
    }
    (DEST / "INPUT_MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
