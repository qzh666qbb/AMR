#!/usr/bin/env python3
"""Validate sealed manual review and create a private, focused issues index."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PUBLIC = Path(__file__).resolve().parent
PILOT = ROOT / "experiments/semantic_fact_carrier_pilot1"
PRIVATE = PILOT / "private_review/model_assisted_20261026"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    seal = load(PRIVATE / "ANNOTATION_SEAL.json")
    validation = load(PUBLIC / "VALIDATION.json")
    result = load(PUBLIC / "RESULT.json")
    pairs = load(PRIVATE / "pairs_96.json")
    facts = load(PRIVATE / "facts_192.json")
    assert seal["targets_accessed_before_seal"] is False
    assert pairs["human_attestation"] is False and facts["human_attestation"] is False
    assert all(sha(ROOT / name) == expected for name, expected in seal["sha256"].items())
    assert all(sha(ROOT / name) == expected for name, expected in seal["input_sha256"].items())
    assert all(sha(ROOT / name) == old["before"] for name, old in validation["protected_inputs"].items())
    assert len(pairs["records"]) == 96 and len(facts["records"]) == 192
    assert len({r["pair_item_id"] for r in pairs["records"]}) == 96
    assert len({r["fact_item_id"] for r in facts["records"]}) == 192
    assert Counter(r["transfer_status"] for r in facts["records"]) == {
        key: 2 * value for key, value in result["per_version_strict_transfer_status"].items()
    }
    core_spans = 0
    context_spans = 0
    for record in facts["records"]:
        text = record["text"]
        for span in record["observed_expression_evidence"]:
            assert text[span["start"]:span["end"]] == span["quote"]
            core_spans += 1
        for spans in record["field_evidence"].values():
            for span in spans:
                assert text[span["start"]:span["end"]] == span["quote"]
        if record["transfer_status"] == "unknown":
            assert record["field_evidence"]["transfer_status"] == []
        assert record["field_evidence"]["sender"][0]["quote"] == text
        context_spans += 1
    assert core_spans == 404 and context_spans == 192
    blank_counts = {}
    for reviewer in (1, 2):
        packet = PILOT / f"private_review/reviewer{reviewer}"
        for name, expected, first_label in (("facts.csv", 192, 5), ("pairs.csv", 96, 3)):
            with (packet / name).open(encoding="utf-8", newline="") as stream:
                reader = csv.DictReader(stream)
                columns = reader.fieldnames
                rows = list(reader)
            assert len(rows) == expected
            assert all(all(row[column] == "" for column in columns[first_label:]) for row in rows)
            blank_counts[f"reviewer{reviewer}/{name}"] = expected
    human_collection = load(PILOT / "HUMAN_COLLECTION.json")
    assert human_collection["human_gate"] == "NOT_EVALUATED"
    # Only derived private prose is generated; sealed annotations are not changed.
    issue_records = [r for r in pairs["records"] if r["status"] == "unknown"]
    order_records = [r for r in pairs["records"] if r["event_order_preserved"] != "yes"]
    assert len(issue_records) == 13 and len(order_records) == 1
    lines = [
        "# 私有疑点索引：13组严格状态＋1组背景关系", "",
        "模型辅助核对，不是独立真人标签。本文含封存生成文本，不公开。",
        "unknown是证据不足，不是已经证明语义错误。原句和复述都保留在完整记录中。", "",
        "## 严格状态证据不足", "",
    ]
    for r in issue_records:
        lines.extend([
            f"### 第 {r['index']:02d} 组（{r['pair_item_id']}）", "",
            f"{r['sender']} → {r['recipient']}；{r['object']}。",
            r["note"], "",
            "原句证据：", "",
            *[f"> {span['quote']}" for span in r["source_evidence_spans"]], "",
            "复述证据：", "",
            *[f"> {span['quote']}" for span in r["paraphrase_evidence_spans"]], "",
        ])
    lines.extend(["## 未明确保留背景同时关系", ""])
    for r in order_records:
        lines.extend([
            f"### 第 {r['index']:02d} 组（{r['pair_item_id']}）", "",
            r["note"], "",
            "> " + r["source_evidence_spans"][0]["quote"], "",
            "> " + r["paraphrase_evidence_spans"][0]["quote"], "",
        ])
    (PRIVATE / "ISSUES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for file in ("REPORT.md", "RESULT.json", "VALIDATION.json"):
        public_text = (PUBLIC / file).read_text(encoding="utf-8")
        assert all(record["text"] not in public_text for record in facts["records"])
    report = {
        "valid": True,
        "sealed_annotations_unchanged": True,
        "sealed_annotations_count": len(seal["sha256"]),
        "protected_inputs_unchanged": True,
        "protected_inputs_count": len(validation["protected_inputs"]),
        "unique_text_versions": 192,
        "unique_pairs": 96,
        "exact_core_evidence_spans": core_spans,
        "full_context_evidence_spans": context_spans,
        "human_packet_labels_still_blank": blank_counts,
        "human_gate": human_collection["human_gate"],
        "model_review_is_not_human_gate": True,
        "administrative_key_schema_inspected_after_seal": True,
        "target_conformity_evaluated": False,
        "public_report_contains_no_complete_sealed_text": True,
        "private_issues_count": len(issue_records) + len(order_records),
        "public_artifact_sha256": {
            file: sha(PUBLIC / file)
            for file in ("REPORT.md", "RESULT.json", "VALIDATION.json", "build_review.py", "verify_review.py")
        },
        "private_derived_report_sha256": {
            file: sha(PRIVATE / file) for file in ("ISSUES.md", "FINDINGS.md", "ANNOTATION_SEAL.json")
        },
    }
    (PUBLIC / "FINAL_AUDIT.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
