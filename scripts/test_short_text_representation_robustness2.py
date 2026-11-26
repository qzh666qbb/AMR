import unittest

import run_short_text_representation_robustness2 as m


class StatisticsTests(unittest.TestCase):
    def test_quantile(self):
        self.assertEqual(m.quantile([0, 10], .5), 5)
        self.assertEqual(m.quantile([1, 2, 3], .5), 2)

    def test_exact_sign(self):
        self.assertEqual(m.exact_sign_p([0, 0]), 1)
        self.assertAlmostEqual(m.exact_sign_p([1] * 5), 0.0625)

    def test_holm_monotonic(self):
        adjusted = m.holm({"a": .01, "b": .02, "c": .5})
        self.assertAlmostEqual(adjusted["a"], .03)
        self.assertAlmostEqual(adjusted["b"], .04)
        self.assertAlmostEqual(adjusted["c"], .5)

    def test_clopper_boundaries(self):
        low = m.clopper_pearson(0, 30)
        high = m.clopper_pearson(30, 30)
        self.assertEqual(low[0], 0)
        self.assertEqual(high[1], 1)
        self.assertGreater(low[1], 0)
        self.assertLess(high[0], 1)

    def test_strata(self):
        self.assertEqual(m.stratum(20), "small_le_20")
        self.assertEqual(m.stratum(21), "medium_21_25")
        self.assertEqual(m.stratum(26), "large_ge_26")


if __name__ == "__main__":
    unittest.main()
