import unittest

import audit_swan_crossbank_nearduplicate2 as audit


class NearDuplicateAuditTest(unittest.TestCase):
    def test_text_normalization_and_classification(self):
        self.assertEqual(audit.normalize_text(" A\u3000 B\n"), "A B")
        self.assertEqual(audit.classify(.95, .95, .9), "primary")
        self.assertEqual(audit.classify(.92, .95, .9), "review")
        self.assertEqual(audit.classify(.89, .95, .9), "below")

    def test_pair_hash_stable_and_direction_bound(self):
        value = audit.pair_hash("a", "1", "b", "2")
        self.assertEqual(value, audit.pair_hash("a", "1", "b", "2"))
        self.assertNotEqual(value, audit.pair_hash("b", "2", "a", "1"))

    def test_variable_renaming_isomorphic(self):
        left = audit.graph_features("(a / ask-01 :ARG0 (b / boy) :ARG1 (c / question))")
        right = audit.graph_features("(x / ask-01 :ARG0 (y / boy) :ARG1 (z / question))")
        self.assertTrue(audit.graph_isomorphic(left["graph"], right["graph"]))
        self.assertEqual(audit.weighted_jaccard(left["bag"], right["bag"]), 1.0)

    def test_edge_direction_changes_structure(self):
        left = audit.graph_features("(a / ask-01 :ARG0 (b / boy))")
        right = audit.graph_features("(a / ask-01 :ARG0-of (b / boy))")
        self.assertFalse(audit.graph_isomorphic(left["graph"], right["graph"]))
        self.assertLess(audit.weighted_jaccard(left["bag"], right["bag"]), 1.0)

    def test_histogram_preserves_denominator(self):
        result = audit.histogram([-.2, .55, .92, .97])
        self.assertEqual(sum(row["count"] for row in result), 4)


if __name__ == "__main__":
    unittest.main()
