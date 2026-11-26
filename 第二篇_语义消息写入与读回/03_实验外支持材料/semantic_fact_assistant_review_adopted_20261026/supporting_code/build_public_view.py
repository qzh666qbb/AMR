"""Build a text-free status projection from adopted assistant reviews.

The source facts, graphs, layer candidates, and rationale stay in private_results.
Only opaque IDs, category labels, and completed/program statuses are exported.
"""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import shutil

BUNDLE = Path(__file__).resolve().parents[1]
VIEW = BUNDLE / "review-status"
SKILL = Path("/Users/bytedance/.trae-cn/plugins/trae-remote-official/"
             "html-report-presentation/0.1.0/skills/html-report")
LABELS = {
    "no_focal_error_detected": "未发现目标事实错误",
    "parser_structure_audit_exclusion": "解析结构审计排除",
    "unresolved_pronoun_coreference": "代词指代尚未确定",
    "denial_object_head_mismatch": "否认对象中心词不一致",
    "concession_scope_reader_candidate": "让步分句作用范围",
    "receive_source_role_error": "接收事件来源角色",
    "receipt_clause_omitted": "接收分句缺失",
    "negative_denial_clause_omitted": "否认分句缺失",
    "named_recipient_identity_missing": "接收者姓名缺失",
    "object_relation_reader_candidate": "物品限定关系",
    "named_sender_replaced_by_pronoun": "发送者姓名被代词替换",
    "motion_transfer_reader_candidate": "移动与交付表达",
}
STATE_LABELS = {
    "ORIGINAL_GRAPH_READOUT_MATCH": "原图已一致",
    "SAVED_REVISION_READOUT_MATCH": "修订后恢复",
    "FROZEN_STRUCTURAL_EXCLUSION": "结构排除",
    "REVIEWED_READOUT_UNRESOLVED": "仍待程序处理",
}


def build():
    rows = json.loads((BUNDLE / "private_results/ADOPTED_CASES192.json").read_text())
    result = json.loads((BUNDLE / "RESULT.json").read_text())
    public = []
    for row in rows:
        if not row["assistant_review_completed"] or not row["project_review_adopted"]:
            raise RuntimeError("Cannot display an unfinished review as complete")
        public.append({
            "canonical_index": row["canonical_index"],
            "case_id": row["case_id"],
            "condition_label": {"original": "原文", "paraphrase": "改写"}[row["condition"]],
            "in_new171": row["in_new171"],
            "category_label": LABELS[row["adopted_assistant_category"]],
            "review_status": "已完成并采纳",
            "technical_state": row["technical_state"],
        })
    public.sort(key=lambda row: row["canonical_index"])
    if len(public) != 192 or len({row["case_id"] for row in public}) != 192:
        raise RuntimeError("192-case identity mismatch")
    for key in ["new171", "all192"]:
        batch = [row for row in public if key == "all192" or row["in_new171"]]
        metric = result[key]
        if len(batch) != metric["denominator"]:
            raise RuntimeError("Batch count mismatch")
        if dict(Counter(row["technical_state"] for row in batch)) != metric["technical_state_counts"]:
            raise RuntimeError("Technical state count mismatch")
        remaining = [row["canonical_index"] for row in batch
                     if row["technical_state"] == "REVIEWED_READOUT_UNRESOLVED"]
        if remaining != metric["remaining_eligible_readout_cases"]:
            raise RuntimeError("Unresolved case identity mismatch")
        with (VIEW / f"assets/COMPLETED_{len(batch)}.csv").open("w", encoding="utf-8-sig", newline="") as handle:
            columns = ["规范索引", "案例ID", "文本类型", "已采纳归因", "评审状态", "程序状态"]
            writer = csv.writer(handle)
            writer.writerow(columns)
            for row in batch:
                writer.writerow([
                    row["canonical_index"], row["case_id"], row["condition_label"],
                    row["category_label"], row["review_status"], STATE_LABELS[row["technical_state"]],
                ])
    data = {"metrics": {key: result[key] for key in ["new171", "all192"]}, "rows": public}
    (VIEW / "assets/review-data.js").write_text(
        "window.AMR_REVIEW_STATUS = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8")
    for name in ["InstrumentSans-Regular.ttf", "InstrumentSans-Bold.ttf", "InstrumentSans-OFL.txt",
                 "IBMPlexMono-Regular.ttf", "IBMPlexMono-OFL.txt"]:
        shutil.copy2(SKILL / "canvas-fonts" / name, VIEW / "_shared/fonts" / name)
    shutil.copy2(SKILL / "assets/js/echarts.min.js", VIEW / "_shared/js/echarts.min.js")
    print(json.dumps({
        "reviews_displayed": len(public), "new_batch_reviews": sum(row["in_new171"] for row in public),
        "public_fields": list(public[0]),
        "private_text_or_graph_exported": False,
    }, ensure_ascii=False))


if __name__ == "__main__":
    build()
