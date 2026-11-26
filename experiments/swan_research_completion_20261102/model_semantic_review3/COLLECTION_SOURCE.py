"""Validate a sealed model review and replay the unchanged frozen CPU selector."""
import base64
from collections import Counter, defaultdict
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

ROOT = Path("/Users/bytedance/AMR/experiments/swan_research_completion_20261102")
OUT = ROOT / "model_semantic_review3"
OLD = ROOT / "assisted_semantic_review2"
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def put(path, obj):
    assert not path.exists(), str(path)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


source = read(ROOT / "atomic_human_formal1/private/REVIEW_SOURCE.json")
labels = read(OUT / "private/LABELS.json")
rules = read(OUT / "private/EVENT_RULES.json")
seal = read(OUT / "LABEL_SEAL.json")
for name, key in (("private/LABELS.json", "labels_sha256"),
                  ("private/EVENT_RULES.json", "rules_sha256"),
                  ("private/ADJUDICATIONS.json", "adjudications_sha256"),
                  ("POLICY.json", "policy_sha256")):
    assert sha(OUT / name) == seal[key]
spec = importlib.util.spec_from_file_location("prior_evaluator", OLD / "private/REVIEW_SOURCE.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
originals = {r["row_id"]: r for r in source["rows"]}
assert len(labels["rows"]) == len(originals) == 84
seen, evidence_count, used_rules = set(), 0, set()
counts = defaultdict(Counter)
for row in labels["rows"]:
    original = originals[row["row_id"]]
    key = lambda p: (p["candidate_index"], p["event_id"], p["event_candidate_index"])
    assert {key(p) for p in original["pairs"]} == {key(p) for p in row["pairs"]}
    assert len(row["pairs"]) == len(original["pairs"])
    events = {e["event_id"]: e for e in original["events"]}
    for pair in row["pairs"]:
        identity = (row["row_id"], *key(pair))
        assert identity not in seen
        seen.add(identity)
        rule = rules[pair["rule_id"]]
        used_rules.add(pair["rule_id"])
        assert rule["predicate"] == events[pair["event_id"]]["predicate"]
        candidate = original["candidate_texts"][pair["candidate_index"]]
        value, evidence, reason = module.evaluate(rule, candidate)
        assert value is pair["support"] and evidence == pair["evidence"]
        assert reason == pair["reason_code"]
        if value is True:
            assert evidence
        norm = re.sub(r"\s+", " ", candidate).strip().lower()
        for e in evidence:
            assert norm[e["normalized_start"]:e["normalized_end"]] == e["text"]
            evidence_count += 1
        counts[row["source"]][str(value)] += 1
assert used_rules == set(rules)
put(OUT / "VALIDATION.json", {
    "status": "PASS_MECHANICAL_VALIDATION",
    "pairs": len(seen), "evidence_spans": evidence_count,
    "used_root_sense_specific_rules": len(used_rules),
    "all_rule_outputs_replayed": True,
    "source_universe_unchanged": True,
    "all_label_rule_and_policy_hashes_match": True,
    "not_semantic_certification": True,
    "human_answers_modified": False})

# Reasons and examples make the actual review inspectable without exposing scores.
notes = ["# 私有模型语义复审", "", "GPT-6单模型事后复审；旧311条规则继承，145条歧义规则新裁决。",
         "规则展开不等于23,229次独立模型推理。保留语义/本体歧义，不宣称真人金标准。", ""]
for rid, rule in sorted(rules.items()):
    if rule["provenance"] == "inherited_v2_model_review":
        continue
    notes += [f"## {rid}", f"`{rule['description']}`", "",
              f"判定：{rule['mode']}。{rule['reason']}", ""]
    examples = {}
    for row in labels["rows"]:
        for p in row["pairs"]:
            if p["rule_id"] == rid and str(p["support"]) not in examples:
                examples[str(p["support"])] = row, p
    for value, (row, p) in examples.items():
        text = originals[row["row_id"]]["candidate_texts"][p["candidate_index"]]
        notes += [f"- 标签 {value}；行 `{row['row_id']}`；候选 {p['candidate_index']}；事件 `{p['event_id']}`",
                  "  原文：" + text, "  证据：" + "；".join(e["text"] for e in p["evidence"])]
    notes.append("")
(OUT / "private/REVIEW_NOTES.md").write_text("\n".join(notes))

code = (OLD / "SCORING_SOURCE.py").read_text()
code = code.replace("A2_assisted", "A2_model_v3")
code = code.replace("complete_assisted_rows", "complete_model_rows")
code = code.replace("atomic-assisted-diagnostic/v2", "atomic-model-adjudication/v3")
code = code.replace("ASSISTED_DIAGNOSTIC_COMPLETE_HUMAN_A2_PENDING",
                    "MODEL_ADJUDICATION_REPLAY_COMPLETE")
code = code.replace("One assistant, manual descriptor review plus rule expansion; not independent human evidence",
                    "One assistant, 145 unresolved descriptor rules reassessed plus inherited model labels; rule-expanded, post hoc, not independent human evidence")
(OUT / "SCORING_SOURCE.py").write_text(code)
packet = Path("/tmp/swan_model3_scoring_packet.json")
packet.write_text(json.dumps({
    "labels": labels,
    "labels_raw_base64": base64.b64encode((OUT / "private/LABELS.json").read_bytes()).decode(),
    "label_seal": seal, "policy": read(OUT / "POLICY.json")}))
packet.chmod(0o600)
command = "/workspace/swan-elastic-reconstruct/.venv/bin/python -c " + shlex.quote(code)
response = subprocess.run(
    [sys.executable, "/tmp/swan_transfer_remote_20261102.py", str(packet)],
    input=command, text=True, capture_output=True, timeout=600)
if response.returncode:
    # Do not print private source text or transport configuration.
    raise RuntimeError("Read-only replay failed with exit " + str(response.returncode)
                       + "; error type/tail: " + response.stderr[-500:])
envelope = json.loads(response.stdout)
raw = gzip.decompress(base64.b64decode(envelope["gzip_base64"]))
assert hashlib.sha256(raw).hexdigest() == envelope["sha256"]
assert sha(OUT / "private/LABELS.json") == seal["labels_sha256"]
result = json.loads(raw)
assert result["audit"]["status"] == "PASS"
assert result["audit"]["exact_universe_pairs_verified"] == 23229
(OUT / "private/RESULT.json").write_bytes(raw)
for name in ("summary", "audit"):
    put(OUT / (name.upper() + ".json"), result[name])
per_source = []
for source_id, c in sorted(counts.items()):
    selected = [r for r in result["rows"] if r["source"] == source_id]
    per_source.append({"source": source_id, "rows": len(selected), "labels": dict(c),
                       "complete_model_rows": sum(r["A2_model_v3"] is not None for r in selected),
                       "matching_cardinality_lower": sum(r["matching_cardinality_interval"][0] for r in selected),
                       "matching_cardinality_upper": sum(r["matching_cardinality_interval"][1] for r in selected)})
put(OUT / "PER_SOURCE_SUMMARY.json", per_source)
put(OUT / "RESULT_SEAL.json", {
    "remote_and_local_result_sha256": envelope["sha256"],
    "summary_sha256": sha(OUT / "SUMMARY.json"),
    "audit_sha256": sha(OUT / "AUDIT.json"),
    "scoring_source_sha256": sha(OUT / "SCORING_SOURCE.py"),
    "label_seal_sha256": sha(OUT / "LABEL_SEAL.json")})
(OUT / "COLLECTION_SOURCE.py").write_bytes(Path(__file__).read_bytes())
print(json.dumps({"validation": read(OUT / "VALIDATION.json"),
                  "summary": result["summary"],
                  "audit": {k:result["audit"][k] for k in (
                      "status", "frozen_code_files_verified", "frozen_observation_files_verified",
                      "all_checksums_unchanged_after_analysis", "cpu_elapsed_seconds")}},
                 ensure_ascii=False, indent=2))
