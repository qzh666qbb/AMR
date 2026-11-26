"""Materialize the assistant's completed document-level semantic judgments."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
packet_path = OUT / "private/normal_writer_repair2_full1.json"
packet = json.loads(packet_path.read_text())
assert packet["terminal_and_all_output_sha_verified"]
judgments = {
    "0000": {
        "quality": "FAIL",
        "reasons": ["One physically implausible equipment-maintenance action at sentence 13.",
                    "Mixed sporting settings without narrative support.",
                    "Sixteen identical grammatical frames form an activity list rather than a coherent continuation."],
        "issue_sentence_numbers": [4, 5, 10, 11, 13],
        "factual_plausibility": "FAIL", "topic_coherence": "WEAK",
        "semantic_repetition": "MINOR", "stylistic_rigidity": "MAJOR",
    },
    "0001": {
        "quality": "FAIL",
        "reasons": ["The promotion/career-advice prompt drifts into office, warehouse and branding maintenance.",
                    "Several office/workspace improvement claims substantially overlap.",
                    "The fixed grammatical frame dominates all sixteen sentences."],
        "issue_sentence_numbers": [7, 8, 9, 10, 11, 14, 15, 16],
        "factual_plausibility": "NO_OBVIOUS_PHYSICAL_ERROR", "topic_coherence": "FAIL",
        "semantic_repetition": "MODERATE", "stylistic_rigidity": "MAJOR",
    },
    "0002": {
        "quality": "INCOMPLETE",
        "reasons": ["Only twelve sentences were accepted; the next slot exhausted fifty attempts.",
                    "The partial passage is not a completed normal-length document."],
        "issue_sentence_numbers": [],
        "factual_plausibility": "NOT_FULLY_ASSESSED", "topic_coherence": "NOT_FULLY_ASSESSED",
        "semantic_repetition": "NOT_FULLY_ASSESSED", "stylistic_rigidity": "MAJOR",
    },
    "0003": {
        "quality": "FAIL",
        "reasons": ["Repeated music playback clauses often describe overlapping rather than distinct facts.",
                    "The continuation loses the initial public-tribute/nationality-error focus.",
                    "An inventory of recordings and instruments replaces narrative development."],
        "issue_sentence_numbers": [1, 2, 3, 4, 5, 9, 11, 12, 14],
        "factual_plausibility": "NO_OBVIOUS_PHYSICAL_ERROR", "topic_coherence": "WEAK",
        "semantic_repetition": "MAJOR", "stylistic_rigidity": "MAJOR",
    },
}
rows = []
for doc in packet["documents"]:
    suffix = doc["source_id"].rsplit("-", 1)[1]
    path = "private/documents/" + doc["source_id"] + ".json"
    rows.append({
        "source_id": doc["source_id"],
        "document_file_sha256": packet["AUDIT.json"]["files"][path],
        "text_sha256": hashlib.sha256(doc["text"].encode()).hexdigest(),
        "machine_complete": doc["eligible"], "sentence_count": len(doc["sentences"]),
        "word_count": doc["words"], "grammar": "COMPLETE_SENTENCES",
        **judgments[suffix],
    })
review = {
    "reviewer_type": "assistant_model", "independent_human": False,
    "rubric_status": "post-generation model document-quality audit; not an independent preregistered human endpoint",
    "rubric": ["plausible actions", "meaningful connection to the source topic",
               "limited semantic repetition", "coherent multi-sentence continuation"],
    "factual_entailment_not_required": "Original protocol allows plausible fictional details.",
    "packet_sha256": hashlib.sha256(packet_path.read_bytes()).hexdigest(),
    "full_result_sha256": packet["exports"]["RESULT.json"]["sha256"],
    "rows": rows, "machine_complete": 3, "model_quality_pass": 0,
    "model_quality_fail_among_complete": 3, "incomplete": 1,
    "scale_up_allowed": False,
}
(OUT / "MODEL_REVIEW_FULL1.json").write_text(json.dumps(review, indent=2) + "\n")
decision = {
    "machine_feasibility": "PASS_3_OF_4_WITH_48_FRESH_READBACKS",
    "document_quality": "MODEL_AUDIT_NO_GO",
    "overall_scale_up": "NO_GO",
    "old_0_of_200_preserved": True,
    "full_result_sha256": packet["exports"]["RESULT.json"]["sha256"],
    "full_terminal_sha256": packet["exports"]["TERMINAL.json"]["sha256"],
    "model_review_sha256": hashlib.sha256((OUT / "MODEL_REVIEW_FULL1.json").read_bytes()).hexdigest(),
    "no_200_document_rerun_started": True,
    "next_required_mechanism": "Document-level semantic planning and coherence control that preserve Bank membership.",
    "new_experiment_authorized_by_this_decision": False,
}
(OUT / "DECISION.json").write_text(json.dumps(decision, indent=2) + "\n")
print(json.dumps(decision, indent=2))
