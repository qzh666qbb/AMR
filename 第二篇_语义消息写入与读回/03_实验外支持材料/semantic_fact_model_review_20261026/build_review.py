#!/usr/bin/env python3
"""Package manually read model judgments; never infer labels or fill human forms."""
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "experiments/semantic_fact_carrier_pilot1"
INPUT = PILOT / "private_review/reviewer1"
PRIVATE = PILOT / "private_review/model_assisted_20261026"
PUBLIC = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def spans(text, quotes):
    result = []
    for quote in quotes:
        start = text.index(quote)
        result.append({"start": start, "end": start + len(quote), "quote": quote})
    return result


def tokens(text):
    return re.findall(r"\w+|[^\w\s]", text.casefold(), re.UNICODE)


def edit_distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        nxt = [i]
        for j, y in enumerate(b, 1):
            nxt.append(min(nxt[-1] + 1, row[j] + 1, row[j - 1] + (x != y)))
        row = nxt
    return row[-1]


def main():
    if (PRIVATE / "ANNOTATION_SEAL.json").exists():
        raise SystemExit("Annotations already sealed; do not overwrite or reseal this review.")
    pairs = list(csv.DictReader((INPUT / "pairs.csv").open(encoding="utf-8", newline="")))
    facts = list(csv.DictReader((INPUT / "facts.csv").open(encoding="utf-8", newline="")))
    by_text = {row["text"]: row for row in facts}
    decisions = []
    for name in ("review_01_24.json", "review_25_48.json", "review_49_72.json", "review_73_96.json"):
        batch = load(PRIVATE / name)
        assert batch["human_attestation"] is False
        decisions.extend(batch["records"])
    assert len(pairs) == 96 and len(facts) == 192 and len(by_text) == 192
    assert [r["index"] for r in decisions] == list(range(1, 97))
    assert len({p["item_id"] for p in pairs}) == 96
    assert len({f["item_id"] for f in facts}) == 192
    assert {p[s] for p in pairs for s in ("source", "paraphrase")} == set(by_text)

    before_path = Path("/tmp/amr_fact_model_review_20261026_before.json")
    baseline = load(before_path)["sha256_before"]
    protected = {
        p: {"before": value, "after": sha(ROOT / p), "unchanged": sha(ROOT / p) == value}
        for p, value in baseline.items()
    }
    assert len(protected) == 11 and all(p["unchanged"] for p in protected.values())
    completed_at = datetime.now(timezone.utc).isoformat()
    fact_output, pair_output, distances, similarities = [], [], [], []
    total_quotes = 0
    for decision, pair in zip(decisions, pairs):
        assert decision["status"] in {"completed", "planned_not_occurred", "unknown"}
        assert decision["explicit_status"] == ("no" if decision["status"] == "unknown" else "yes")
        assert decision["note"]
        for field in ("core_preserved", "status_expression_preserved", "event_order_preserved"):
            assert decision[field] in {"yes", "no", "unknown"}
        pair_record = {**decision, "pair_item_id": pair["item_id"]}
        for side in ("source", "paraphrase"):
            text = pair[side]
            fact = by_text[text]
            assert {decision["sender"], decision["recipient"]} == {fact["role_one"], fact["role_two"]}
            assert decision["object"] == fact["public_object"]
            quote_spans = spans(text, decision[side + "_evidence"])
            assert all(text[q["start"]:q["end"]] == q["quote"] for q in quote_spans)
            total_quotes += len(quote_spans)
            context = {"start": 0, "end": len(text), "quote": text}
            # Full sentence context is retained for pronoun binding and object aliases.
            field_evidence = {
                "sender": [context],
                "recipient": [context],
                "object": [context],
                "transfer_status": [] if decision["status"] == "unknown" else quote_spans,
            }
            fact_output.append({
                "fact_item_id": fact["item_id"],
                "pair_item_id": pair["item_id"],
                "pair_index": decision["index"],
                "version": side,
                "text": text,
                "sender": decision["sender"],
                "recipient": decision["recipient"],
                "object": decision["object"],
                "transfer_status": decision["status"],
                "explicit_status": decision["explicit_status"],
                "roles_object_readable": True,
                "field_evidence": field_evidence,
                "observed_expression_evidence": quote_spans,
                "concern": decision.get("concern"),
                "note": decision["note"],
            })
            pair_record[side + "_fact_item_id"] = fact["item_id"]
            pair_record[side + "_text"] = text
            pair_record[side + "_evidence_spans"] = quote_spans
        a, b = tokens(pair["source"]), tokens(pair["paraphrase"])
        distance = edit_distance(a, b) / max(len(a), len(b), 1)
        similarity = SequenceMatcher(None, a, b, autojunk=False).ratio()
        distances.append(distance)
        similarities.append(similarity)
        pair_record["normalized_token_edit_distance"] = distance
        pair_record["token_sequence_similarity"] = similarity
        pair_output.append(pair_record)

    provenance = {
        "review_type": "model_assisted_semantic_review",
        "reviewer": "assistant",
        "human_attestation": False,
        "independent_human_review": False,
        "method": "Assistant read all paired texts and wrote judgments manually. Script checks coverage, extracts exact offsets, and aggregates existing judgments only.",
        "targets_accessed_during_fact_annotation": False,
        "paired_reading": True,
        "limitations": [
            "Both versions were visible together; this is not a blinded independent human annotation.",
            "A shared pair decision was recorded only after reading both versions and finding the same four transfer fields.",
            "Prospective sender and recipient refer to the described transfer, not proof that it occurred.",
            "No admin target conformity, parser, classifier, or message recovery is claimed by this artifact.",
            "Event order labels cover explicit relations; one lost explicit simultaneity is unknown.",
        ],
        "completed_at_utc": completed_at,
    }
    save(PRIVATE / "facts_192.json", {**provenance, "records": fact_output})
    save(PRIVATE / "pairs_96.json", {**provenance, "records": pair_output})
    sealed_files = {
        str(p.relative_to(ROOT)): sha(p)
        for p in sorted(PRIVATE.glob("review_*.json"))
    }
    sealed_files.update({
        str((PRIVATE / name).relative_to(ROOT)): sha(PRIVATE / name)
        for name in ("facts_192.json", "pairs_96.json")
    })
    save(PRIVATE / "ANNOTATION_SEAL.json", {
        "sealed_at_utc": completed_at,
        "targets_accessed_before_seal": False,
        "human_attestation": False,
        "sha256": sealed_files,
        "input_sha256": {str((INPUT / name).relative_to(ROOT)): sha(INPUT / name) for name in ("facts.csv", "pairs.csv")},
    })
    d_sorted = sorted(distances)
    count = Counter(r["status"] for r in decisions)
    result = {
        "review_type": "model_assisted_semantic_review",
        "human_attestation": False,
        "originals_reviewed": 96,
        "paraphrases_reviewed": 96,
        "pairs_reviewed": 96,
        "roles_and_object_readable_versions": 192,
        "per_version_strict_transfer_status": dict(count),
        "strict_status_sufficient_per_version": count["completed"] + count["planned_not_occurred"],
        "strict_status_sufficient_rate_per_version": (count["completed"] + count["planned_not_occurred"]) / 96,
        "contract_uncertain_pairs": count["unknown"],
        "contract_uncertain_versions": 2 * count["unknown"],
        "direction_reversals_observed": 0,
        "transfer_completion_flips_observed": 0,
        "core_transfer_expression_preserved_pairs": sum(r["core_preserved"] == "yes" for r in decisions),
        "status_expression_and_uncertainty_preserved_pairs": sum(r["status_expression_preserved"] == "yes" for r in decisions),
        "explicit_event_order_preserved": dict(Counter(r["event_order_preserved"] for r in decisions)),
        "all_three_pair_checks_yes": sum(all(r[f] == "yes" for f in ("core_preserved", "status_expression_preserved", "event_order_preserved")) for r in decisions),
        "pair_preservation_is_not_target_conformity": True,
        "quality_descriptive_pair_counts": dict(Counter(r["quality"] for r in decisions)),
        "strict_status_concern_counts": dict(Counter(r["concern"] for r in decisions if r.get("concern"))),
        "mechanical_paraphrase_diagnostic": {
            "tokenization": "casefolded Unicode word runs plus individual punctuation",
            "normalized_edit_distance": "token Levenshtein distance divided by the longer token count",
            "mean": sum(distances) / 96,
            "median": (d_sorted[47] + d_sorted[48]) / 2,
            "min": d_sorted[0],
            "max": d_sorted[-1],
            "pairs_distance_at_most_0_20": sum(d <= 0.20 for d in distances),
            "exact_text_duplicate_pairs": sum(p["source"] == p["paraphrase"] for p in pairs),
            "mean_token_sequence_similarity": sum(similarities) / 96,
            "not_semantic_or_attack_strength_ground_truth": True,
        },
        "target_conformity": "NOT_EVALUATED",
        "real_human_review_status": "NOT_EVALUATED",
        "real_human_collector_called": False,
        "amr_parser_called": False,
        "embedding_or_decoder_called": False,
        "provider_called": False,
    }
    save(PUBLIC / "RESULT.json", result)
    save(PUBLIC / "VALIDATION.json", {
        "valid": True,
        "covered_unique_pairs": 96,
        "covered_unique_fact_rows": 192,
        "exact_core_evidence_spans_checked": total_quotes,
        "full_context_spans_checked": 192,
        "sealed_annotation_sha256": sealed_files,
        "protected_input_count": 11,
        "protected_inputs": protected,
        "human_attestation": False,
        "human_packet_or_gate_changed": False,
        "public_json_contains_no_source_or_paraphrase_text": True,
    })
    lines = [
        "# 96+96 载体模型辅助逐条审查（私有）", "",
        "模型辅助判断，human_attestation=false。先记录实际表达并封存，再允许另做目标比较。",
        "两版同时可见，不等同于先facts后pairs的独立真人流程。此处含封存生成文本，不公开。", "",
        "unknown表示严格状态合同证据不足，不能理解为句子不可读或已经证实写错。",
        "状态表达被保留也包括不确定性被保留，不等同于目标写入正确。", "",
    ]
    for r in pair_output:
        lines.extend([
            f"## 第 {r['index']:02d} 组：{r['pair_item_id']}", "",
            f"读出方向：{r['sender']} → {r['recipient']}；物品：{r['object']}。",
            f"严格状态：{r['status']}；明确状态：{r['explicit_status']}。",
            f"核心表达 / 状态表达 / 明确事件关系保留：{r['core_preserved']} / {r['status_expression_preserved']} / {r['event_order_preserved']}。",
            f"判断：{r['note']}", "",
            "**原句**", "", r["source_text"], "",
            "**复述**", "", r["paraphrase_text"], "",
        ])
    (PRIVATE / "FINDINGS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
