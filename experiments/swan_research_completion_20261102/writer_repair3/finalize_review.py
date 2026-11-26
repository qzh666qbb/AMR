"""Record the assistant's explicit final edits, preserving every remote artifact."""
import base64
import copy
import hashlib
import json
from pathlib import Path
import re

OUT = Path(__file__).resolve().parent
WORD = re.compile(r"[A-Za-z0-9]+(?:['\u2019-][A-Za-z0-9]+)*")
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text())


def immutable(path, value):
    path.parent.mkdir(exist_ok=True, parents=True)
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if path.exists():
        assert path.read_text() == raw
    else:
        path.write_text(raw)
        if "private" in path.parts:
            path.chmod(0o600)


names = ["normal_writer_repair3_" + n for n in ("full1", "full2", "guard1", "quality1")]
packets, audit_runs = {}, []
for name in names:
    path = OUT / "private" / (name + ".json")
    packet = read(path)
    assert packet["terminal_and_all_output_sha_verified"]
    folder = OUT / name
    for filename in ("FREEZE.json", "RESULT.json", "AUDIT.json", "TERMINAL.json"):
        raw = base64.b64decode(packet["exports"][filename]["base64"], validate=True)
        assert hashlib.sha256(raw).hexdigest() == packet["exports"][filename]["sha256"]
        assert (folder / filename).read_bytes() == raw
    terminal = read(folder / "TERMINAL.json")
    assert terminal["result_sha256"] == sha(folder / "RESULT.json")
    assert terminal["audit_sha256"] == sha(folder / "AUDIT.json")
    packets[name] = packet
    audit_runs.append({"runtime": name, "packet_sha256": sha(path),
                      "freeze_sha256": sha(folder / "FREEZE.json"),
                      "result_sha256": sha(folder / "RESULT.json"),
                      "audit_sha256": sha(folder / "AUDIT.json"),
                      "remote_all_output_sha_verified": True})

quality = packets[names[-1]]
finals, review_rows = [], []
for original in quality["documents"]:
    record = copy.deepcopy(original)
    sid = record["source_id"]
    rows = record["edited"]["sentences"]
    changes = []
    if sid.endswith("0000"):
        changes.append({"sentence": 4, "reason": "Preserve the planned seated posture explicitly."})
        rows[3]["text"] = "Across the room, the tournament winners sit studying their own games."
    elif sid.endswith("0002"):
        changes.append({"sentence": 10, "reason": "Express service recovery as one linked outcome instead of two repetitive halves."})
        rows[9]["text"] = (
            "The extra lawyers ease the backlog, shortening waits and improving member satisfaction as steady service returns.")
    elif sid.endswith("0003"):
        changes.extend([
            {"sentence": 6, "reason": "Mention the correction note once while retaining continued online availability."},
            {"sentence": 8, "reason": "Combine the overlapping caution and fact-checking lesson."},
            {"sentence": 9, "reason": "Close with the distinct return to music; retain its fact ID."},
        ])
        rows[5]["text"] = "The broadcaster added a correction note beneath the clip, which remains online."
        rows[7] = {"text": "The episode became a brief fact-checking lesson as commentators warned against haste.",
                   "fact_ids": [14, 16]}
        rows[8] = {"text": "Fans returned their attention to Cohen's music and Canadian roots.", "fact_ids": [15]}
        record["edited"]["merged_duplicates"] = [[11, 13], [14, 16]]
    ids = [i for row in rows for i in row["fact_ids"]]
    assert sorted(ids) == list(range(1, 17))
    texts = [r["text"] for r in rows]
    assert len(texts) == len(set(texts)) and 8 <= len(texts) <= 14
    words = len(WORD.findall(" ".join(texts)))
    assert 100 <= words <= 220
    record.update(words=words, reviewer_type="assistant_model", independent_human=False,
                  assistant_edited=True, assistant_quality="PASS_WITHIN_FICTIONAL_DRAFT_SCOPE",
                  original_remote_document_preserved=True, changes=changes,
                  automatic_review_applies_to="remote_original_before_assistant_edits",
                  word_gate="quality baseline only; not old7-12word/16slot writer")
    immutable(OUT / "private/final_drafts" / (sid + ".json"), record)
    finals.append(record)
    review_rows.append({"source_id": sid, "sentences": len(rows), "words": words,
                        "fact_id_coverage": "16/16", "watermarked": False,
                        "assistant_quality": record["assistant_quality"], "changes": changes,
                        "draft_sha256": sha(OUT / "private/final_drafts" / (sid + ".json"))})

markdown = [
    "# 篇章编辑后的4篇开发草稿",
    "",
    "仅供内部科研复核。以下是允许虚构延续的模型编辑样本，不是事实报道，"
    "也不是水印写入成功文本。每篇保留16个计划事实ID；合并相关或重复内容，"
    "不再强制16个7–12词短句。原始API响应、计划与失败运行均保留。",
    "",
]
for record in finals:
    rows = record["edited"]["sentences"]
    markdown.extend([
        "## " + record["source_id"],
        "",
        f"{record['words']}词，{len(rows)}句；水印状态：未写入；助手模型复核通过。",
        "",
        " ".join(r["text"] for r in rows),
        "",
        "| 句子 | 计划事实ID |",
        "|---|---|",
        *[f"| {i+1} | {', '.join(map(str, r['fact_ids']))} |" for i, r in enumerate(rows)],
        "",
    ])
draft_path = OUT / "private/FINAL_DRAFTS.md"
draft_raw = "\n".join(markdown) + "\n"
if draft_path.exists():
    assert draft_path.read_text() == draft_raw
else:
    draft_path.write_text(draft_raw)
    draft_path.chmod(0o600)
immutable(OUT / "MODEL_REVIEW_FINAL.json", {
    "reviewer_type": "assistant_model", "independent_human": False, "posthoc": True,
    "source_packet_sha256": sha(OUT / "private" / (names[-1] + ".json")),
    "automatic_provider_quality": "4/4 on remote originals",
    "assistant_final_quality": "4/4 after explicit local edits",
    "algorithm_only_quality_claim": False, "watermark_success_claim": False,
    "source_facts_are_fictional": True, "documents": review_rows,
    "warnings": [
        "Fact-ID coverage is syntactic accounting; it does not itself prove semantic entailment.",
        "The provider missed within-sentence repetition; two passages received local substantive polishing.",
        "These edits were made by the assistant and were not independently blind-reviewed or re-scored.",
        "All four development sources have been used repeatedly; no held-out effectiveness claim."
    ],
    "readable_drafts_sha256": sha(draft_path),
})
last = quality["RESULT.json"]["budget"]
immutable(OUT / "FINAL_AUDIT.json", {
    "status": "SCOPED_QUALITY_REPAIR_AND_WRITE_FAILURE_AUDITED", "runs": audit_runs,
    "new_calls": sum(p["RESULT.json"]["budget"]["new_version"]["calls"] for p in packets.values()),
    "new_nanodollars": sum(p["RESULT.json"]["budget"]["new_version"]["exposure_nanodollars"] for p in packets.values()),
    "cumulative_calls": last["cumulative_calls"],
    "cumulative_exposure_nanodollars": last["cumulative_exposure_nanodollars"],
    "uncertain_calls": sum(p["RESULT.json"]["budget"]["new_version"]["uncertain_or_invalid_calls"] for p in packets.values()),
    "full_writer_documents": "0/4 full1; 0/4 full2", "original_generation": "0/200 unchanged",
    "quality_baseline": "4/4 provider; 4/4 after assistant edits; unwatermarked",
    "semantic_guard_synthetic": "7/8 overall; 4/4 duplicate rejects; 2/2 novel accepts; physical plausibility missed",
    "tests": {"full1_remote": 14, "full2_remote": 14, "quality_contract": 4},
    "confirmation_sources_used": 0, "human_reviews": 0, "automatic_scale_up": False,
    "review_sha256": sha(OUT / "MODEL_REVIEW_FINAL.json"),
})
print(json.dumps({"audit": read(OUT / "FINAL_AUDIT.json"), "drafts": review_rows}, indent=2))
