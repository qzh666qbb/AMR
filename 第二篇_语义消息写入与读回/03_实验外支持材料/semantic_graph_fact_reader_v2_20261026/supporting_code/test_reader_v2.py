"""Synthetic rule counterexamples only; these are not evaluation observations."""
import importlib.util
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(os.environ.get("AMR_READER_ROOT", Path.cwd())).resolve()
sys.path.insert(0, str(ROOT))
from src.core.semantic_graph_fact_reader import read_graph_facts as read_v1
from src.core.semantic_graph_fact_reader_v2 import read_graph_facts, compare_development

FROZEN_TEST = Path(__file__).with_name("test_reader_v1_frozen.py")
if not FROZEN_TEST.exists():
    FROZEN_TEST = ROOT / "experiments/semantic_fact_layers_v4_readout1/private_review/frozen_code/test_semantic_graph_fact_reader.py"
spec = importlib.util.spec_from_file_location("frozen_v1_tests", FROZEN_TEST)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
base.read_graph_facts = read_graph_facts
base.compare_development = compare_development
GraphFactTests = base.GraphFactTests
CONTRACT, PERSONS, SECOND, BOX = base.CONTRACT, base.PERSONS, base.SECOND, base.BOX


def concession(inverse=False):
    relation = ":concession-of" if inverse else ":concession"
    return (
        f'(d / decide-01 :ARG0 {PERSONS} :ARG1 '
        f'(h / hand-01 :ARG0 m :ARG1 {BOX} :ARG2 {SECOND} '
        f'{relation} (h2 / hand-01 :ARG0 m :ARG1 b :ARG2 t '
        ':polarity - :time (y / yet))))'
    )


def motion(frame="slide-01", item="b", target=None):
    target = f":beneficiary {SECOND}" if target is None else target
    received = item
    return (
        f'(a / and :op1 (s / {frame} :ARG0 {PERSONS} :ARG1 {BOX} '
        f':ARG2 (x / across :op1 (tb / table)) {target}) '
        f':op2 (r / receive-01 :ARG0 t :ARG1 {received}))'
    )


class SuccessorTests(unittest.TestCase):
    def read(self, graph):
        result = read_graph_facts(graph, CONTRACT)
        original = {tuple(t) for t in result["normalized_triples"]}
        self.assertFalse(result["decode_diagnostics"], graph)
        for proof in result["evidence_triples"].values():
            self.assertTrue(all(tuple(t) in original for t in proof))
        for event in result["events"]:
            for proof in event["evidence"].values():
                self.assertTrue(all(tuple(t) in original for t in proof))
        for trace in result["rule_trace"]:
            self.assertTrue(all(tuple(t) in original for t in trace["evidence_triples"]))
        self.assertEqual(result["normalized_triples"], read_v1(graph, CONTRACT)["normalized_triples"])
        self.assertFalse(result["reference_or_target_accessed"])
        self.assertFalse(result["formal_attribution_confirmed"])
        return result

    def erased(self, graph):
        result = self.read(graph)
        self.assertIsNone(result["prediction"])
        self.assertEqual(result["facts"]["transfer_status"], "unknown")
        return result

    def test_direct_concession_local_plan_and_denial(self):
        result = self.read(concession())
        self.assertEqual(result["prediction"], "C")
        self.assertTrue(any(t["rule"] == "local_plan_concession" for t in result["rule_trace"]))

    def test_inverse_concession_preserves_actual_direction(self):
        result = self.read(concession(True))
        self.assertEqual(result["prediction"], "C")
        self.assertIn(["h2", ":concession", "h"], result["normalized_triples"])
        self.assertNotIn(["d", ":concession", "h2"], result["normalized_triples"])

    def test_concession_reported_assertions_remain_erased(self):
        for inverse in (False, True):
            for frame in ("say-01", "want-01", "believe-01"):
                with self.subTest(inverse=inverse, frame=frame):
                    self.erased(f'(w / {frame} :ARG1 {concession(inverse)})')

    def test_concession_outer_plan_is_not_actual_denial(self):
        self.erased(f'(w / plan-01 :ARG0 m :ARG1 {concession()})')

    def test_concession_disjunction_remains_erased(self):
        self.erased(f'(o / or :op1 {concession()} :op2 (q / quiet))')

    def test_concession_outer_condition_and_purpose_remain_erased(self):
        self.erased(concession().replace('(d / decide-01', '(d / decide-01 :condition (q / rain-01)'))
        self.erased(f'(w / work-01 :purpose {concession()})')
        self.erased(f'(w / work-01 :condition {concession()})')

    def test_concession_future_and_even_if_remain_erased(self):
        self.erased(concession().replace('(d / decide-01', '(d / decide-01 :time (f / future)'))
        self.erased(concession().replace(':time (y / yet)', ':time (y / yet) :condition (q / possible-01)'))
        self.erased(concession().replace(':time (y / yet)', ':time (y / yet) :concession (q / even-if)'))

    def test_concession_unbound_agent_not_guessed(self):
        self.erased(concession().replace(PERSONS, '(m / i)'))

    def test_concession_wrong_denial_roles_not_joined(self):
        self.erased(concession().replace('h2 / hand-01 :ARG0 m :ARG1 b :ARG2 t',
                                          'h2 / hand-01 :ARG0 t :ARG1 b :ARG2 m'))

    def test_concession_different_objects_not_joined(self):
        self.erased(concession().replace('h2 / hand-01 :ARG0 m :ARG1 b',
                                          'h2 / hand-01 :ARG0 m :ARG1 (b2 / box :mod (l2 / label))'))

    def test_concession_not_yet_and_definite_plan_required(self):
        self.erased(concession().replace(':time (y / yet)', ''))
        self.erased(concession().replace('decide-01', 'want-01'))
        self.erased(concession().replace('(d / decide-01', '(d / decide-01 :polarity -'))

    def test_concession_multiple_denials_do_not_get_scope_bypass(self):
        graph = concession().replace(':time (y / yet))))',
            ':time (y / yet)) :concession (h3 / hand-01 :ARG0 m :ARG1 b :ARG2 t :polarity - :time y)))')
        self.erased(graph)

    def test_slide_plus_unique_receipt_completes(self):
        result = self.read(motion())
        self.assertEqual(result["prediction"], "A")
        self.assertEqual(result["events"][0]["facts"]["recipient"], None)
        self.assertTrue(any(t["rule"] == "movement_receipt_join" for t in result["rule_trace"]))

    def test_motion_alone_never_proves_completion(self):
        graph = motion().replace(' :op2 (r / receive-01 :ARG0 t :ARG1 b)', '')
        self.erased(graph)

    def test_pass05_spatial_ARG2_uses_receipt(self):
        result = self.read(motion("pass-05"))
        self.assertEqual(result["prediction"], "A")
        self.assertTrue(any(t["rule"] == "movement_receipt_join" for t in result["rule_trace"]))

    def test_pass04_is_not_given_transfer(self):
        result = self.erased(motion("pass-04"))
        self.assertEqual(result["facts"]["sender"], "unknown")
        self.assertEqual(result["facts"]["recipient"], "Theo")
        self.assertEqual(result["facts"]["object"], "label box")
        self.assertTrue(result["unsupported_events"])

    def test_slide_ARG4_is_consistency_hint_not_getter(self):
        result = self.read(motion(target=f":ARG4 {SECOND}"))
        self.assertEqual(result["prediction"], "A")
        self.assertEqual(result["events"][0]["facts"]["recipient"], None)
        self.erased(motion(target=f":ARG4 {SECOND}").replace(' :op2 (r / receive-01 :ARG0 t :ARG1 b)', ''))

    def test_slide_direction_pronoun_and_foreign_name_erased(self):
        self.erased(motion(target=f":beneficiary {SECOND} :direction (p / she)"))
        self.erased(motion(target=f":beneficiary {SECOND} :direction (p / person :name (pn / name :op1 \"Other\"))"))

    def test_conflicting_motion_targets_erased(self):
        self.erased(motion(target=f":beneficiary {SECOND} :ARG4 m"))
        self.erased(motion(target=f":beneficiary {SECOND} :beneficiary m"))

    def test_receive_explicit_unbound_source_is_not_omitted(self):
        self.erased(motion().replace(':op2 (r / receive-01', ':op2 (r / receive-01 :ARG2 (p / she)'))
        self.erased(motion().replace(':op2 (r / receive-01',
            ':op2 (r / receive-01 :ARG2 (p / person :name (pn / name :op1 "Other"))'))
        result = self.read(motion().replace(':op2 (r / receive-01', ':op2 (r / receive-01 :ARG2 t'))
        self.assertIsNone(result["prediction"])
        self.assertFalse(any(t["rule"] == "movement_receipt_join" for t in result["rule_trace"]))

    def test_two_motions_or_two_receipts_erased(self):
        extra = ' :op3 (s2 / slide-01 :ARG0 m :ARG1 b :beneficiary t))'
        result = self.erased(motion()[:-1] + extra)
        self.assertTrue(result["join_diagnostics"])
        self.assertTrue(all(not d["unique"] for d in result["join_diagnostics"]))
        self.erased(motion()[:-1] + ' :op3 (r2 / receive-01 :ARG0 t :ARG1 b))')

    def test_competing_movement_with_unresolved_target_erased(self):
        self.erased(motion()[:-1] + ' :op3 (s2 / slide-01 :ARG0 m :ARG1 b :direction (q / she)))')
        self.erased(motion()[:-1] + ' :op3 (s2 / slide-01 :ARG0 (q / she) :ARG1 b :beneficiary t))')

    def test_negative_modal_conditional_future_motion_erased(self):
        for frame in ("slide-01", "pass-05"):
            for modifier in (":polarity -", ":condition (q / rain-01)", ":time (q / future)"):
                with self.subTest(frame=frame, modifier=modifier):
                    self.erased(motion(frame).replace(f'(s / {frame}', f'(s / {frame} {modifier}'))
            for wrapper in ("want-01", "say-01", "plan-01"):
                self.erased(f'(w / {wrapper} :ARG0 m :ARG1 {motion(frame)})')

    def test_negative_receipt_erased(self):
        self.erased(motion().replace('(r / receive-01', '(r / receive-01 :polarity -'))

    def test_unbound_sender_erased_but_receipt_partial_facts_retained(self):
        result = self.erased(motion().replace(PERSONS, '(m / she)'))
        self.assertEqual(result["facts"]["recipient"], "Theo")
        self.assertEqual(result["facts"]["object"], "label box")

    def test_distinct_object_nodes_require_full_description_equality(self):
        result = self.read(motion(item="(b2 / box :mod (l2 / label))"))
        self.assertEqual(result["prediction"], "A")
        self.assertEqual(result["join_diagnostics"][0]["object_link"],
                         "equal_full_object_description_unique_pair")
        graph = motion(item="(b2 / box :mod (l2 / label) :mod (c2 / blue))")
        graph = graph.replace(BOX, '(b / box :mod (l / label) :mod (c / red))')
        self.erased(graph)

    def test_distinct_objects_with_different_quantities_or_possessors_erased(self):
        self.erased(motion(item="(b2 / box :mod (l2 / label) :quant 2)").replace(BOX, '(b / box :mod (l / label) :quant 1)'))
        self.erased(motion(item="(b2 / box :mod (l2 / label))").replace(BOX, '(b / box :mod (l / label) :poss m)'))

    def test_denied_motion_and_receipt_conflict(self):
        graph = motion()[:-1] + ' :op3 (s2 / slide-01 :ARG0 m :ARG1 b :beneficiary t :polarity -))'
        result = self.erased(graph)
        self.assertTrue(result["facts"]["contradiction"])

    def test_reified_concession_does_not_use_unimplemented_scope_bypass(self):
        embedded = concession().replace(":concession", ":manner")
        graph = f'(c / have-concession-91 :ARG1 {embedded} :ARG2 (q / rain-01))'
        result = self.erased(graph)
        self.assertFalse(any(t["rule"] == "local_plan_concession" for t in result["rule_trace"]))

    def test_metadata_does_not_supply_missing_motion_role(self):
        graph = '# ::snt Mina slid the label box to Theo. Intended A.\n' + motion().replace(PERSONS, '(m / she)')
        self.erased(graph)


if __name__ == "__main__":
    unittest.main(verbosity=2)
