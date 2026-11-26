"""Synthetic validator fixtures only; never create claimed real submissions."""
from datetime import datetime, timezone
from pathlib import Path
import os
import sys
import unittest

ROOT = Path(os.environ.get("AMR_READER_ROOT", Path.cwd())).resolve()
sys.path.insert(0, str(ROOT))
from scripts.collect_semantic_graph_fact_reviews_v2 import adjudicator_identity_errors, bound_packet
from scripts.collect_semantic_graph_fact_reviews import identity_errors, load


class CollectionGateTests(unittest.TestCase):
    def fixture(self):
        return {
            "reviewer_code": "synthetic-third-fixture",
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "human_attestation": True, "independent_attestation": True,
            "no_model_or_target_answers_used": True,
            "review_binding_sha256": "synthetic-binding",
        }

    def test_missing_real_human_declaration_rejected(self):
        meta = self.fixture()
        meta["human_attestation"] = False
        self.assertIn("missing_real_human_or_independence_attestations",
                      adjudicator_identity_errors(meta, ["first", "second"], "synthetic-binding"))

    def test_third_reviewer_must_declare_independence(self):
        meta = self.fixture()
        meta["independent_attestation"] = False
        self.assertIn("missing_independent_adjudicator_attestation",
                      adjudicator_identity_errors(meta, ["first", "second"], "synthetic-binding"))

    def test_same_person_code_cannot_adjudicate(self):
        meta = self.fixture()
        self.assertIn("adjudicator_not_distinct",
                      adjudicator_identity_errors(meta, [meta["reviewer_code"], "second"], "synthetic-binding"))

    def test_wrong_reader_version_binding_rejected(self):
        self.assertIn("missing_or_wrong_v2_review_binding",
                      adjudicator_identity_errors(self.fixture(), ["first", "second"], "old-binding"))

    def test_fixture_with_all_validator_conditions_has_no_schema_error(self):
        self.assertEqual(adjudicator_identity_errors(
            self.fixture(), ["first", "second"], "synthetic-binding"), [])

    def test_main_reviewer_without_raw_then_text_order_rejected(self):
        meta = self.fixture()
        meta["raw_graph_read_without_text_answers"] = True
        self.assertIn("raw_graph_phase_must_precede_text_phase", identity_errors(meta))

    def test_original_blank_packets_never_count_as_independent_evidence(self):
        private = ROOT / "experiments/semantic_fact_layers_v4_readout1/private_review"
        sources = {r["case_id"]: r for r in load(private / "FORMAL_CANONICAL_INPUTS.json")}
        result = bound_packet(private / "reviewer1", sources, "new-v2-binding")
        self.assertEqual(len(result["checked"]), 0)
        self.assertIn("missing_or_wrong_v2_review_binding", result["errors"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
