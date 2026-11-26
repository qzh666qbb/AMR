import copy
import hashlib
from pathlib import Path
import sqlite3
import tempfile
import unittest

from experiments.swan_elastic_length_boundary_audited2.validate_completion import (
    recovery_summary, verify_cache, verify_calibration,
)
from src.core.null_calibration import EmpiricalNullCalibrator
from src.core.parser_recovery_audit import AUDIT_VERSION
from src.core.sqlite_cache import text_sha256


class CompletionAuditTests(unittest.TestCase):
    def test_calibration_rejects_changed_old_bucket_or_extra_test_score(self):
        sample = lambda value: type("Result", (), {"statistic": value})()
        legacy = EmpiricalNullCalibrator.fit(
            [(" ".join(["word"] * 100), sample(0.2))], "detector", "bank", "sha", "parser",
        ).artifact
        extended = EmpiricalNullCalibrator.fit(
            [(" ".join(["word"] * 100), sample(0.2)), ("short text", sample(0.1))],
            "detector", "bank", "sha", "parser",
        ).artifact
        extended["extension_provenance"] = {"test_used_for_fitting": False}
        short = [{"detection": {"statistic": 0.1}}]
        old = [{"detection": {"statistic": 0.2}}]
        verify_calibration(extended, legacy, short, old)
        changed = copy.deepcopy(extended)
        changed["bucket_statistics"]["words-081-160"] = [0.3]
        with self.assertRaisesRegex(ValueError, "Original length bucket"):
            verify_calibration(changed, legacy, short, old)
        polluted = copy.deepcopy(extended)
        polluted["global_statistics"].append(0.9)
        with self.assertRaisesRegex(ValueError, "Global Null"):
            verify_calibration(polluted, legacy, short, old)

    def test_recovery_errors_distinguish_rejected_and_selected_beams(self):
        def record(digest, selected):
            events = [{"span_index": 0, "beam_index": 0, "level": "ERROR"}]
            return {
                "version": AUDIT_VERSION, "parser_fingerprint": "parser",
                "text_sha256": digest, "selected_beam": selected, "events": events,
                "attempts": [{"span_index": 0, "beam_index": index,
                              "accepted": index == selected}
                             for index in range(selected + 1)],
            }
        records, summary = recovery_summary([record("a", 1), record("b", 0)], "parser")
        self.assertEqual(len(records), 2)
        self.assertEqual(summary["spans_with_error_events"], 2)
        self.assertEqual(summary["spans_with_selected_beam_errors"], 1)
        invalid = record("c", 0)
        invalid["events"][0]["span_index"] = None
        with self.assertRaisesRegex(ValueError, "Unbound"):
            recovery_summary([invalid], "parser")

    def test_cache_rejects_changed_graph_and_missing_output_binding(self):
        text, graph = "short text", "(x / test)"
        amr = "# ::snt " + text + "\n" + graph
        sha = lambda value: hashlib.sha256(value.encode()).hexdigest()
        digest = text_sha256(text)
        records = {digest: {"amr_output_sha256": sha(amr),
                            "attempts": [{"accepted": True, "graph_sha256": sha(graph)}]}}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cache.db"
            with sqlite3.connect(path) as connection:
                connection.execute(
                    "CREATE TABLE amr_records (text_sha256 TEXT, parser_fingerprint TEXT, "
                    "normalized_text TEXT, amr TEXT, graph_valid INTEGER, roundtrip_valid INTEGER)"
                )
                connection.execute("INSERT INTO amr_records VALUES (?, ?, ?, ?, 1, 1)",
                                   (digest, "parser", text, amr))
            self.assertEqual(verify_cache(path, "parser", records, {digest: text}), 1)
            changed = copy.deepcopy(records)
            changed[digest]["attempts"][0]["graph_sha256"] = sha("(x / altered)")
            with self.assertRaisesRegex(ValueError, "Selected beam graph"):
                verify_cache(path, "parser", changed, {digest: text})
            with self.assertRaisesRegex(ValueError, "lacks journal or cache"):
                verify_cache(path, "parser", {}, {digest: text})


if __name__ == "__main__":
    unittest.main()
