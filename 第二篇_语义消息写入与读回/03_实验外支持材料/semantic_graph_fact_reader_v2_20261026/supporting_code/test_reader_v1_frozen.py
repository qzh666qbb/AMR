import copy
import json
from pathlib import Path
import sys
import unittest

sys.path[:0] = ["/tmp/amr_fact_readout_deps", "/Users/bytedance/AMR"]
from src.core.semantic_graph_fact_reader import read_graph_facts, compare_development

CONTRACT = {"role_one": "Mina", "role_two": "Theo", "object": "label box"}
PERSONS = '(m / person :name (mn / name :op1 "Mina"))'
SECOND = '(t / person :name (tn / name :op1 "Theo"))'
BOX = '(b / box :mod (l / label))'
COMPLETE = f'(a / and :op1 (h / hand-01 :ARG0 {PERSONS} :ARG1 {BOX} :ARG2 {SECOND}) :op2 (r / receive-01 :ARG0 t :ARG1 b))'
PLANNED = f'(a / multi-sentence :snt1 (d / decide-01 :ARG0 {PERSONS} :ARG1 (h / hand-over-02 :ARG0 m :ARG1 {BOX} :ARG2 {SECOND})) :snt2 (h2 / hand-over-02 :ARG0 m :ARG1 b :ARG2 t :polarity - :time (y / yet)))'
REFERENCE = {"sender": "Mina", "recipient": "Theo", "object": "label box",
             "transfer_status": "completed", "explicit_status": "yes", "readability": "clear"}


class GraphFactTests(unittest.TestCase):
    def read(self, graph=COMPLETE):
        return read_graph_facts(graph, CONTRACT)

    def test_completed_four_facts_and_A(self):
        result = self.read()
        self.assertEqual(result["prediction"], "A")
        self.assertEqual({k: result["facts"][k] for k in REFERENCE}, REFERENCE)

    def test_reverse_completed_B(self):
        graph = COMPLETE.replace('"Mina"', '"swap"').replace('"Theo"', '"Mina"').replace('"swap"', '"Theo"')
        self.assertEqual(self.read(graph)["prediction"], "B")

    def test_planned_and_not_yet_C(self):
        self.assertEqual(self.read(PLANNED)["prediction"], "C")

    def test_reverse_planned_D(self):
        graph = PLANNED.replace('"Mina"', '"swap"').replace('"Theo"', '"Mina"').replace('"swap"', '"Theo"')
        self.assertEqual(self.read(graph)["prediction"], "D")

    def test_plan_without_denial_erased(self):
        self.assertIsNone(self.read(PLANNED.replace(":polarity -", ""))["prediction"])

    def test_denial_without_not_yet_erased(self):
        self.assertIsNone(self.read(PLANNED.replace(":time (y / yet)", ""))["prediction"])

    def test_plan_not_treated_as_completion(self):
        graph = f'(d / decide-01 :ARG0 {PERSONS} :ARG1 (a / and :op1 (h / hand-01 :ARG0 m :ARG1 {BOX} :ARG2 {SECOND}) :op2 (r / receive-01 :ARG0 t :ARG1 b)))'
        self.assertIsNone(self.read(graph)["prediction"])

    def test_want_not_definite_current_plan(self):
        self.assertIsNone(self.read(PLANNED.replace("decide-01", "want-01"))["prediction"])

    def test_reported_plan_not_narrator_assertion(self):
        graph = f'(s / say-01 :ARG0 (p / person) :ARG1 {PLANNED})'
        self.assertIsNone(self.read(graph)["prediction"])

    def test_pronoun_not_guessed(self):
        graph = PLANNED.replace(":ARG0 m :ARG1 b :ARG2 t :polarity", ":ARG0 (s / she) :ARG1 b :ARG2 t :polarity")
        self.assertIsNone(self.read(graph)["prediction"])

    def test_wrong_object_modifiers_not_replaced_by_contract(self):
        self.assertIsNone(self.read(COMPLETE.replace("(l / label)", "(l / pencil)"))["prediction"])

    def test_head_only_not_full_object(self):
        self.assertIsNone(self.read(COMPLETE.replace(":mod (l / label)", ""))["prediction"])

    def test_receive_optional_source_merge(self):
        self.assertEqual(self.read()["prediction"], "A")

    def test_receive_explicit_wrong_source_not_treated_as_omitted(self):
        graph = COMPLETE.replace(":op2 (r / receive-01 :ARG0 t :ARG1 b)",
                                 ':op2 (r / receive-01 :ARG0 t :ARG1 b :ARG2 (p / person :name (n / name :op1 "Other")))')
        self.assertIsNone(self.read(graph)["prediction"])

    def test_contradictory_receipt_and_denial_erased(self):
        graph = COMPLETE[:-1] + ' :op3 (h2 / hand-01 :ARG0 m :ARG1 b :ARG2 t :polarity - :time (y / yet)))'
        self.assertTrue(self.read(graph)["facts"]["contradiction"])
        self.assertIsNone(self.read(graph)["prediction"])

    def test_metadata_cannot_change_predictions(self):
        result = self.read('# ::snt Theo never gave a pencil case to Mina. Intended D.\n' + COMPLETE)
        self.assertEqual(result["prediction"], "A")
        self.assertEqual(result["graph_only_sha256"], self.read()["graph_only_sha256"])

    def test_unexpected_target_key_rejected(self):
        with self.assertRaises(ValueError):
            read_graph_facts(COMPLETE, {**CONTRACT, "intended_symbol": "D"})

    def test_each_evidence_triple_exists_in_original_decoded_graph(self):
        result = self.read()
        triples = set(tuple(t) for t in result["normalized_triples"])
        for field, evidence in result["evidence_triples"].items():
            self.assertTrue(evidence, field)
            self.assertTrue(all(tuple(t) in triples for t in evidence))

    def test_inverse_edges_normalized(self):
        graph = f'(h / hand-01 :ARG0 {PERSONS} :ARG1 {BOX} :ARG2 (t / person :name (tn / name :op1 "Theo") :ARG0-of (r / receive-01 :ARG1 b)))'
        self.assertEqual(self.read(graph)["prediction"], "A")

    def test_structural_exclusion_remains_in_development_denominator(self):
        result = compare_development(text_reference=REFERENCE, graph_readback=self.read(),
                                     public_contract=CONTRACT, structurally_eligible=False)
        self.assertEqual(result["graph_only_prediction"], "A")
        self.assertIsNone(result["primary_prediction"])
        self.assertFalse(result["primary_symbol_correct"])
        self.assertFalse(result["formal_attribution_confirmed"])

    def test_development_compare_does_not_claim_human_confirmation(self):
        result = compare_development(text_reference=REFERENCE, graph_readback=self.read(),
                                     public_contract=CONTRACT)
        self.assertEqual(result["status"], "DEVELOPMENT_COMPARISON_COMPLETE")
        self.assertTrue(result["primary_symbol_correct"])
        self.assertFalse(result["formal_attribution_confirmed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
