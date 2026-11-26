import unittest

import run_causal_chain_a2_construction_preflight1 as m


class ConstructionTests(unittest.TestCase):
    def test_sentence_spans_and_merge(self):
        text = "The team completed the first review. The group reported the final result."
        self.assertEqual(len(m.sentence_spans(text)), 2)
        rows = m.merge_candidates(text)
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(m.sentence_spans(m.apply(text, rows))), 1)

    def test_split_candidate(self):
        text = "The team completed the review; The group reported the result. Another team checked the record."
        rows = m.split_candidates(text)
        self.assertTrue(rows)
        self.assertEqual(len(m.sentence_spans(m.apply(text, [rows[0]]))), 3)

    def test_token_sequence_ignores_only_punctuation(self):
        a = "The group checked the record. The team reported it."
        b = "The group checked the record; The team reported it."
        self.assertEqual(m.tokens(a), m.tokens(b))
        self.assertEqual(len(a), len(b))

    def test_construct_full_invariants(self):
        text = (
            "The team completed the initial review. The group reported the first result. "
            "The committee checked the record; The agency published the finding. "
            "The office prepared the next report. The board accepted the final document. "
            "The council reviewed the plan; The department approved the proposal. "
            "The staff archived the supporting files. The director signed the closing note."
        )
        row = m.construct("fixture", text)
        self.assertTrue(row["constructed"], row)
        self.assertEqual(row["conditions"]["C0"]["units"], row["conditions"]["C2"]["units"])
        self.assertEqual(row["conditions"]["C0"]["units"], row["conditions"]["C3"]["units"])
        self.assertEqual(row["conditions"]["C0"]["text"], row["conditions"]["C4"]["text"])


if __name__ == "__main__":
    unittest.main()
