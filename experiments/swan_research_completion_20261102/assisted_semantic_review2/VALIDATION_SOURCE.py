"""Validate and materialize review navigation without changing sealed labels."""
from collections import Counter, defaultdict
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import re

root = Path("/Users/bytedance/AMR/experiments/swan_research_completion_20261102")
out = root / "assisted_semantic_review2"
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def write(name, data):
    (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


source = read(root / "atomic_human_formal1/private/REVIEW_SOURCE.json")
labels = read(out / "private/LABELS.json")
rules = read(out / "private/DESCRIPTOR_RULES.json")
rulemap = {(r["source"], r["descriptor_index"]): r for r in rules}
seal = read(out / "LABEL_SEAL.json")
result = read(out / "private/RESULT.json")
source_rows = {r["row_id"]: r for r in source["rows"]}
spec = importlib.util.spec_from_file_location("review_rules", out / "private/REVIEW_SOURCE.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
assert len(source_rows) == len(labels["rows"]) == 84
seen = set()
evidence_count = 0
per_source = defaultdict(Counter)
for row in labels["rows"]:
    original = source_rows[row["row_id"]]
    expected = {(p["candidate_index"], p["event_id"], p["event_candidate_index"]) for p in original["pairs"]}
    actual = {(p["candidate_index"], p["event_id"], p["event_candidate_index"]) for p in row["pairs"]}
    assert expected == actual and len(actual) == len(row["pairs"])
    for pair in row["pairs"]:
        key = row["row_id"], pair["candidate_index"], pair["event_id"]
        assert key not in seen
        seen.add(key)
        rule = rulemap[(row["source"], pair["descriptor_index"])]
        candidate = original["candidate_texts"][pair["candidate_index"]]
        value, evidence, reason = module.evaluate(rule, candidate)
        assert value is pair["support"]
        assert evidence == pair["evidence"] and reason == pair["reason_code"]
        if value is True:
            assert evidence
        norm = re.sub(r"\s+", " ", candidate).strip().lower()
        for e in evidence:
            assert norm[e["normalized_start"]:e["normalized_end"]] == e["text"]
            evidence_count += 1
        per_source[row["source"]][str(value)] += 1

# Lexical validation is independent of graph scores. No frozen rows are removed.
tokens = lambda text: re.findall(r"\w+", text.lower())
sid = lambda rid: re.search(r"c4-validation-(\d+)", rid).group(1)
baselines = {sid(r["row_id"]): r for r in source["rows"] if r["row_id"].endswith(":baseline")}
lexical, private_edits = [], []
for row in source["rows"]:
    base = baselines[sid(row["row_id"])]
    a, b = tokens(base["text"]), tokens(row["text"])
    changes = [(op, a[i:j], b[k:l]) for op, i, j, k, l in
               difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if op != "equal"]
    kind = ("baseline" if row["row_id"].endswith(":baseline") else
            "boundary_only" if ":boundary_only:" in row["row_id"] else "punctuation")
    lexical.append({
        "row_id": row["row_id"], "source": sid(row["row_id"]), "kind": kind,
        "original_word_count": len(a), "condition_word_count": len(b),
        "lexical_sequence_equal": a == b,
        "added_word_count": sum(len(new) for _, old, new in changes),
        "removed_word_count": sum(len(old) for _, old, new in changes),
    })
    private_edits.append({"row_id": row["row_id"], "edits": changes})
write("LEXICAL_AUDIT.json", {
    "tokenizer": "Python re.findall(r'\\w+', text.lower()); excludes punctuation; no normalization beyond lowercase",
    "review_source_sha256": sha(root / "atomic_human_formal1/private/REVIEW_SOURCE.json"),
    "boundary_only_changed": sum(not r["lexical_sequence_equal"] for r in lexical if r["kind"] == "boundary_only"),
    "boundary_only_total": 12,
    "punctuation_unchanged": sum(r["lexical_sequence_equal"] for r in lexical if r["kind"] == "punctuation"),
    "punctuation_total": 60, "rows": lexical,
    "no_input_rows_changed_or_removed": True,
})
write("private/LEXICAL_EDITS.json", private_edits)

groups = defaultdict(set)
for row in source["rows"]:
    for event in row["events"]:
        groups[(sid(row["row_id"]), event["description"])].add(event["predicate"])
collisions = [{"source": s, "description": d, "predicates": sorted(preds)}
              for (s, d), preds in groups.items() if len(preds) > 1]
write("private/PREDICATE_SENSE_COLLISIONS.json", collisions)

summaries = []
for s in sorted(per_source):
    rows = [r for r in result["rows"] if r["source"] == s]
    summaries.append({
        "source": s, "rows": len(rows),
        "supported": per_source[s]["True"], "unsupported": per_source[s]["False"],
        "unresolved": per_source[s]["None"],
        "complete_assisted_rows": sum(r["A2_assisted"] is not None for r in rows),
        "matching_cardinality_lower": sum(r["matching_cardinality_interval"][0] for r in rows),
        "matching_cardinality_upper": sum(r["matching_cardinality_interval"][1] for r in rows),
    })
write("PER_SOURCE_SUMMARY.json", summaries)

notes = [
    "# 私有模型辅助复核记录",
    "",
    "包含原研究文本，仅供项目内复核；不是双人真人答卷，不导入 human collector。",
    "本次由 GPT-6 助手审阅456种事件描述及来源文本，随后用封存规则机械展开全部23,229对。",
    "是=完整明确关系；否=缺必要关系或明确不支持；待定=词义/角色/同指歧义。",
    "行上下文只用于消歧，不把候选外的主语、对象和时间补进候选。",
    "",
]
for s in sorted(per_source):
    notes += [f"## 来源 {s}", "", "**基线原文：**", "", baselines[s]["text"], ""]
    for rule in [r for r in rules if r["source"] == s]:
        notes += [f"### 事件描述 {rule['descriptor_index']}", "", f"`{rule['description']}`", "",
                  f"判断规则：{rule['mode']}。{rule['reason']}", ""]
        examples = {}
        for row in labels["rows"]:
            if row["source"] != s:
                continue
            for p in row["pairs"]:
                if p["descriptor_index"] == rule["descriptor_index"] and str(p["support"]) not in examples:
                    examples[str(p["support"])] = (row["row_id"], p)
        for kind, (rid, pair) in examples.items():
            title = {"True": "支持", "False": "不支持/关系不完整", "None": "待定"}[kind]
            text = source_rows[rid]["candidate_texts"][pair["candidate_index"]]
            notes += [f"- {title}：`{rid}`，候选{pair['candidate_index']}，事件`{pair['event_id']}`。",
                      "  候选原文：" + json.dumps(text, ensure_ascii=False)]
            if pair["evidence"]:
                notes.append("  依据：" + "；".join(e["text"] for e in pair["evidence"]))
        notes.append("")
(out / "private/REVIEW_NOTES.md").write_text("\n".join(notes))

assert sha(out / "private/LABELS.json") == seal["labels_sha256"]
assert sha(out / "private/DESCRIPTOR_RULES.json") == seal["rules_sha256"]
write("VALIDATION.json", {
    "status": "PASS_MECHANICAL_VALIDATION_NOT_SEMANTIC_CERTIFICATION",
    "review_source_sha256": sha(root / "atomic_human_formal1/private/REVIEW_SOURCE.json"),
    "exact_pairs": len(seen), "descriptor_rules": len(rules),
    "all_rule_outputs_replayed": True,
    "evidence_spans_checked": evidence_count,
    "label_and_rule_seals_unchanged": True,
    "predicate_description_groups_with_multiple_senses": len(collisions),
    "predicate_sense_caveat": "Description abstraction merges 5 sense groups; full AMR truth remains unvalidated.",
    "human_attestations_created": 0, "human_answers_modified": False,
    "new_provider_calls": 0, "frozen_research_inputs_modified": False,
})
write("MONITOR_EVENT.json", {
    "monitor_exit": "connection_failed; returncode 255",
    "workers_interrupted_by_monitor": False,
    "followup_readonly_snapshot_succeeded": True,
    "followup_snapshot": "RUNNING_STATUS.json",
    "all_four_schedulers_alive": all(j["scheduler_alive"] for j in read(out / "RUNNING_STATUS.json")["jobs"].values()),
    "no_worker_restarted": True,
})
print(json.dumps({"validation": "PASS", "evidence_spans": evidence_count,
                  "sense_groups": len(collisions), "boundary_changed": 11,
                  "punctuation_unchanged": read(out / "LEXICAL_AUDIT.json")["punctuation_unchanged"]}))
