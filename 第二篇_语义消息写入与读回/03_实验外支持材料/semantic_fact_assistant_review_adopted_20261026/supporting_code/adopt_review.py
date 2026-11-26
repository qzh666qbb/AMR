"""Adopt completed assistant reviews for this batch's internal project acceptance.

This changes the acceptance basis, not human identity or independent evidence.
Original sealed packages and human templates are never overwritten.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from pathlib import Path
import shutil
import sys

ROOT = Path.cwd().resolve()
sys.path.insert(0, str(ROOT))
from scripts.run_semantic_fact_graph_readout_v2 import (
    ASSISTANT, DEFAULT_OUT as V2, source_audit, verify, load, sha, dump, utc, evidence_audit,
)
from src.core.semantic_fact_layers import actual_signature
from src.core.semantic_graph_fact_reader_v2 import VERSION, read_graph_facts

FORMAL = ROOT / "report_assets/semantic_fact_formal_review_v2_171_20261026"
DEFAULT_OUT = ROOT / "report_assets/semantic_fact_assistant_review_adopted_20261026"
AUTHORIZATION = "你评审过了，就是好了，以你的为准"


def checked_sources():
    source = source_audit()
    counts = {
        "v2_development": verify(V2, load(V2 / "SHA256.json")["files"]),
        "v2_independent_review_entry": verify(FORMAL, load(FORMAL / "SHA256.json")["files"]),
    }
    verify(ROOT, load(FORMAL / "FREEZE.json")["code_sha256"])
    return source, counts


def adopt(out):
    if out.exists():
        raise RuntimeError("Use a new acceptance directory; sealed evidence is not overwritten")
    source, counts = checked_sources()
    cases = load(ASSISTANT / "private_assistant_attribution/CASES.json")
    selected = load(ASSISTANT / "private_assistant_attribution/NEW_171_CASES.json")
    selected_ids = {r["case_id"] for r in selected}
    if len(cases) != 192 or len({r["case_id"] for r in cases}) != 192 or len(selected_ids) != 171:
        raise RuntimeError("192/171 batch identity mismatch")
    if not all(r["assistant_review_completed"] is True for r in cases):
        raise RuntimeError("An unfinished assistant review cannot be adopted as complete")
    raw = {r["case_id"]: r["v2"] for r in load(V2 / "private_development/GRAPH_ONLY_READOUTS.json")}
    revised = {r["case_id"]: r["graph_readback"]
               for r in load(FORMAL / "private_review/ASSISTANT_REVISED_GRAPH_READOUTS_171.json")}
    previous = [r for r in cases if r["case_id"] not in selected_ids]
    if len(previous) != 21 or len(revised) != 171:
        raise RuntimeError("Previous/new review identity mismatch")
    # Only the missing prior 21 v2 revisions need reading; the other 171 were
    # already replayed and sealed. No original graph or assistant repair changes.
    fresh = []
    for row in previous:
        result = read_graph_facts(row["revised_penman"], row["public_contract"])
        if result["original_penman_sha256"] != row["revised_penman_sha256"]:
            raise RuntimeError("Saved revision literal drift")
        evidence_audit(result)
        revised[row["case_id"]] = result
        fresh.append({"case_id": row["case_id"], "graph_readback": result})
    out.mkdir(parents=True)
    private = out / "private_results"
    private.mkdir(mode=0o700)
    supporting = out / "supporting_code"
    supporting.mkdir()
    shutil.copy2(__file__, supporting / "adopt_review.py")
    (out / ".gitignore").write_text("private_results/\n__pycache__/\n", encoding="utf-8")
    dump(private / "PRIOR21_REVISED_GRAPH_READOUTS_V2.json", fresh)
    rows = []
    for row in cases:
        case_id = row["case_id"]
        original, repaired = raw[case_id], revised[case_id]
        text_sig = actual_signature(row["text_fact_candidates"])
        original_match = text_sig is not None and actual_signature(original["facts"]) == text_sig
        revised_match = text_sig is not None and actual_signature(repaired["facts"]) == text_sig
        eligible = row["structurally_eligible"]
        if not eligible:
            technical_state = "FROZEN_STRUCTURAL_EXCLUSION"
        elif original_match:
            technical_state = "ORIGINAL_GRAPH_READOUT_MATCH"
        elif revised_match:
            technical_state = "SAVED_REVISION_READOUT_MATCH"
        else:
            technical_state = "REVIEWED_READOUT_UNRESOLVED"
        rows.append({
            "canonical_index": row["canonical_index"], "case_id": case_id,
            "condition": row["condition"], "in_new171": case_id in selected_ids,
            "assistant_review_completed": True, "project_review_adopted": True,
            "project_review_status": "COMPLETED_AND_ADOPTED",
            "adopted_assistant_category": row["category"],
            "adopted_candidate_layers": row["candidate_layers"],
            "adopted_rationale": row["rationale"],
            "text_fact_reference": row["text_fact_candidates"],
            "original_v2_four_fact_match": original_match,
            "saved_revision_v2_four_fact_match": revised_match,
            "original_v2_facts": original["facts"], "saved_revision_v2_facts": repaired["facts"],
            "structurally_eligible": eligible, "technical_state": technical_state,
            "prior_layer_uncertainty": row["attribution_layer_unresolved"],
            "human_confirmed": False, "independent_review": False,
            "independent_human_attribution_confirmed": False,
            "original_penman_sha256": row["original_penman_sha256"],
            "saved_revision_sha256": row["revised_penman_sha256"],
        })
    selected_rows = [r for r in rows if r["in_new171"]]
    remaining = [r for r in rows if r["technical_state"] == "REVIEWED_READOUT_UNRESOLVED"]
    for name, group in [
        ("ADOPTED_CASES192", rows), ("ADOPTED_CASES171", selected_rows), ("REMAINING_READOUT_CASES", remaining)
    ]:
        dump(private / (name + ".json"), group)
        columns = [
            "canonical_index", "case_id", "condition", "in_new171",
            "assistant_review_completed", "project_review_adopted", "adopted_assistant_category",
            "structurally_eligible", "technical_state",
            "original_v2_four_fact_match", "saved_revision_v2_four_fact_match",
            "independent_human_attribution_confirmed",
        ]
        with (private / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows({key: r[key] for key in columns} for r in group)

    def metrics(group):
        return {
            "denominator": len(group),
            "assistant_review_completed": sum(r["assistant_review_completed"] for r in group),
            "project_review_adopted": sum(r["project_review_adopted"] for r in group),
            "structural_exclusions": sum(not r["structurally_eligible"] for r in group),
            "original_v2_primary_matches": sum(
                r["structurally_eligible"] and r["original_v2_four_fact_match"] for r in group),
            "saved_revision_v2_primary_matches": sum(
                r["structurally_eligible"] and r["saved_revision_v2_four_fact_match"] for r in group),
            "remaining_eligible_readout_cases": [
                r["canonical_index"] for r in group if r["technical_state"] == "REVIEWED_READOUT_UNRESOLVED"],
            "technical_state_counts": dict(Counter(r["technical_state"] for r in group)),
        }

    result = {
        "status": "PROJECT_ASSISTANT_REVIEW_COMPLETED_AND_ADOPTED",
        "at": utc(), "user_authorization": AUTHORIZATION,
        "reference_basis": "COMPLETED_ASSISTANT_REVIEW_ADOPTED_BY_USER",
        "reader_version": VERSION, "all192": metrics(rows), "new171": metrics(selected_rows),
        "independent_human_review_is_required_for_this_internal_acceptance": False,
        "independent_human_confirmed": 0,
        "independent_human_templates_modified": False,
        "prior_layer_uncertainties_relabelled_as_certain": False,
        "all171_technically_recovered": False,
        "new_graph_readout_calls": 21, "cached_sealed_revision_readouts_reused": 171,
        "new_parser_provider_detector_gpu_calls": 0,
        "source_packages_modified": False,
    }
    if result["new171"]["saved_revision_v2_primary_matches"] != 147:
        raise RuntimeError("Sealed 171 result changed during adoption")
    if result["new171"]["original_v2_primary_matches"] != 109:
        raise RuntimeError("Sealed original 171 result changed during adoption")
    dump(out / "RESULT.json", result)
    dump(out / "STATUS.json", {
        "status": result["status"], "current_acceptance_basis": result["reference_basis"],
        "assistant_review_completed_171": 171, "assistant_review_completed_192": 192,
        "project_review_adopted_171": 171, "project_review_adopted_192": 192,
        "human_templates_are_not_current_acceptance_gate": True,
        "technical_readout_backlog": result["new171"]["remaining_eligible_readout_cases"],
        "independent_human_confirmed": 0,
    })
    report = f"""# 助手评审采纳结果：本批项目归因已完成

171/171 条已完成助手评审，并按用户“{AUTHORIZATION}”的要求作为本批项目归因和验收依据。
连同此前 21 条，全部 192/192 条助手评审均已完成并采纳。
此前显示为空的是另外创建的独立真人模板，不代表这 171 条没有被评审。
本批不再以填写该模板作为项目验收前置条件。

## 已评审与程序恢复

评审完成表示每条已有助手的事实判断、原因说明和证据；
程序恢复表示读图器能按这些事实读出完整结果。评审已完成，程序仍有待处理案例。

| 项目 | 本批 171 条 | 全部 192 条 |
|---|---:|---:|
| 助手评审已完成并采纳 | 171 | 192 |
| v2 原图读出一致 | {result['new171']['original_v2_primary_matches']} | {result['all192']['original_v2_primary_matches']} |
| v2 保存修订图读出一致 | {result['new171']['saved_revision_v2_primary_matches']} | {result['all192']['saved_revision_v2_primary_matches']} |
| 冻结结构排除，保留在分母 | {result['new171']['structural_exclusions']} | {result['all192']['structural_exclusions']} |
| 合格但仍未完整读出 | {len(result['new171']['remaining_eligible_readout_cases'])} | {len(result['all192']['remaining_eligible_readout_cases'])} |

本批修订图的 147 条通过、19 条冻结排除、5 条未完整读出，合计 171 条。
“评审完成并采纳”不把排除或未恢复改写成程序成功。

## 留下的程序问题

| 规范索引 | 当前具体问题 | 处理状态 |
|---|---|---|
| 54、55 | ink roller 的逆向限定关系未被读出 | 评审完成，物品关系仍待处理 |
| 77 | sample tin 的 ARG0 限定不在读取规则内 | 评审完成，限定角色语义仍待处理 |
| 151 | pass-04 不能按交付 frame 读取 | 评审完成，frame／事件连接仍待处理 |
| 183 | 移动方向 she 未绑定，保持保守擦除 | 评审完成，方向绑定仍待处理 |

逐条采纳原助手给出的原因和证据，保留原有多层疑问与不确定性；
用户采纳不会自动把尚未证明的责任层改写为唯一确定结论。
这 5 条不需要用户重新判读；它们进入程序问题清单，已有助手判断保留在逐条记录中。

## 当前证据口径

当前项目参考答案是用户采纳的助手评审。独立真人证据尚未取得，保留为研究方法元数据，
不阻断本批内部验收。没有填写真人声明或把助手身份标成真人；
本批结果也不包装为独立盲评、整图人工金标准或正式 FPR／TPR。

旧真人入口、v1／v2 冻结读出和先前报告保留为历史材料。本报告是当前项目验收入口。
171 条修订图使用已封印的回放，另外 21 条补做 v2 字面三元组核验；
没有新生成、解析模型、检测模型或 GPU 调用。

## 已完成清单与来源

- [171 条已完成评审清单](private_results/ADOPTED_CASES171.csv)
- [全部 192 条已完成评审清单](private_results/ADOPTED_CASES192.csv)
- [5 条程序问题清单](private_results/REMAINING_READOUT_CASES.csv)
- [全部逐条采纳事实和归因记录](private_results/ADOPTED_CASES192.json)
- [采纳状态与计数](RESULT.json)
- [源 SHA 核验](SOURCE_SHA256.json)
- [交付 SHA](SHA256.json)
- [原助手全量评审](../semantic_fact_assistant_attribution_all192_20261026/REPORT.md)
- [171 条 v2 回放来源](../semantic_fact_formal_review_v2_171_20261026/REPORT.md)

私有目录中的人物事实和案例记录仅用于本地审阅。公开材料限定为本报告、
汇总状态、SHA 和支持脚本，不包含私有原文、图或逐条事实。
"""
    (out / "REPORT.md").write_text(report, encoding="utf-8")
    (out / "START.md").write_text(
        "# 当前项目评审入口\n\n171/171 条助手评审已完成并采纳；全部为 192/192。\n"
        "请看 [采纳结果与清单](REPORT.md)。真人空模板不是本批验收前置。\n",
        encoding="utf-8")
    after, after_counts = checked_sources()
    if after["maps"] != source["maps"] or after_counts != counts:
        raise RuntimeError("Source seals changed")
    dump(out / "SOURCE_SHA256.json", {
        "original_source_verification": source, "additional_sealed_packages_verified": counts,
        "verified_after": after["verified_at"],
        "adoption_script_sha256": sha(supporting / "adopt_review.py"),
        "user_authorization": AUTHORIZATION,
    })
    files = {str(p.relative_to(out)): sha(p) for p in sorted(out.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts and p.name != "SHA256.json"}
    dump(out / "SHA256.json", {"algorithm": "SHA256", "self_hash_excluded": True, "files": files})
    verify(out, files)
    print({"output": str(out), "all192": result["all192"], "new171": result["new171"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    adopt(args.out.resolve())
