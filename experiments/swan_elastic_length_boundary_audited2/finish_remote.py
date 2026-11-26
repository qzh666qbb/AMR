"""Wait for frozen evaluation, then validate and write its scoped decision."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import time


OUTPUT = Path(__file__).resolve().parent
ROOT = OUTPUT.parents[1]
sys.path.insert(0, str(ROOT))

from experiments.swan_elastic_length_boundary_audited2.validate_completion import validate
from src.core.formal_null_evaluation import _atomic_write, _json_bytes, sha256_file
from src.core.length_boundary_validation import read_json


def write_decision(evidence):
    result = read_json(OUTPUT / "results/RESULT.json")
    summary = result["summary"]["calibration"]
    recovery = evidence["parser_recovery_audit"]
    fmt = lambda item: f"{item['successes']}/{item['trials']} ({item['rate']:.2%})" if item["trials"] else "n/a"
    lines = [
        "# 冻结短文本/句界验证裁决", "",
        "全量检测、原有零模型审计及独立完成审计已通过。",
        f"严格1%统计支撑：{summary['clean_short_fpr']['strict_1pct_supported']}。",
        f"统计/压力工程门：{summary['engineering_go']}。",
        f"联合工程Go：{result['overall_engineering_go']}。",
        f"选中beam ERROR Span：{recovery['spans_with_selected_beam_errors']}。",
        "", "| 指标 | 扩充后calibration结果 |", "|---|---:|",
    ]
    for key, label in (
        ("clean_short_fpr", "干净短文本独立FPR"),
        ("baseline_detection", "既有开发正例检出"),
        ("historical_boundary_attack_detection", "既有句界攻击检出"),
        ("survival_all_five_variants", "五个固定标点变体全部条件存活"),
        ("any_of_five_null_false_positive_rate", "独立Null任一变体误报"),
    ):
        lines.append(f"| {label} | {fmt(summary[key])} |")
    upper = summary["clean_short_fpr"]["confidence_interval"]["one_sided_upper_95"]
    lines.extend([
        "", f"干净短文本FPR单侧95%上界：{upper:.4%}。",
        "2%为预声明的探索性工程门，不能替代严格1%结论。",
        "", "## 后续动作", "",
        "本轮参数、阈值、来源和全分母保持冻结。失败诊断不通过删除样本或追改门限消除。",
    ])
    if recovery["spans_with_selected_beam_errors"]:
        lines.append(
            "先审查恢复ERROR对应的原始反序列化与选中图，设计带来源记录的解析质量策略；"
            "若改变输出、拒识或beam选择，作为新检测流程独立版本化，整体重新校准。")
    if not summary["engineering_go"]:
        lines.append(
            "按变体定位边界覆盖、AMR打分与Null误报来源，开发集仅用于诊断。"
            "若扩充候选边界，冻结新版本、新开发/测试身份及资源门，再运行独立校准和消融。")
    else:
        lines.append(
            "统计/压力门通过只允许准备下一轮独立确认；不得把本轮30篇已观察开发正例称为正式TPR。")
    lines.extend([
        "正式正常长度确认需新来源、100–220词、严格注入及独立质量资格；"
        "单篇126词case不能替代新cohort。付费生成须先有具体预算，不恢复旧失败生成或certificate路线。",
        "", "## 主张限制", "",
        "固定标点只保证词汇序列保持，不保证语义/语法质量；不报告Valid ASR。",
        "自然人类Null与模板注入正例的分布仍不同；五变体按原文档计相关分母。",
        "新运行具有上游恢复审计，历史长文本calibration仍缺该记录。",
        "本裁决不会自动升级旧CL04–CL08、CL12或CR08。",
        "", f"RESULT SHA256：`{sha256_file(OUTPUT / 'results/RESULT.json')}`。",
        f"完成审计SHA256：`{sha256_file(OUTPUT / 'COMPLETION_AUDIT.json')}`。", "",
    ])
    _atomic_write(OUTPUT / "DECISION.md", "\n".join(lines).encode())


def main():
    while not ((OUTPUT / "AUDIT.json").exists() and (OUTPUT / "results/RESULT.json").exists()):
        if (OUTPUT / "FAILURE.json").exists():
            raise RuntimeError("Frozen evaluation stopped with FAILURE.json")
        status = subprocess.run(
            ["supervisorctl", "status", "swan-elastic-length-boundary-audited2"],
            capture_output=True, text=True, check=False,
        ).stdout.strip()
        if any(f" {state} " in f" {status} " for state in ("EXITED", "FATAL", "STOPPED", "BACKOFF")):
            if (OUTPUT / "AUDIT.json").exists() and (OUTPUT / "results/RESULT.json").exists():
                break
            raise RuntimeError(f"Evaluation ended before complete audit: {status}")
        time.sleep(10)
    evidence = validate(OUTPUT, ROOT / "build/length_boundary_audited_v2.db")
    _atomic_write(OUTPUT / "COMPLETION_AUDIT.json", _json_bytes(evidence))
    write_decision(evidence)
    print("Independent completion audit and scoped decision written.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        _atomic_write(OUTPUT / "FINALIZATION_FAILURE.json", _json_bytes({
            "type": type(exc).__name__, "message": str(exc),
            "occurred_at": datetime.now(timezone.utc).isoformat(),
        }))
        raise
