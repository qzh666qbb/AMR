import importlib.util
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "m3", ROOT / "scripts/run_short_text_multiparser_replication1.py")
M3 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M3)


class TestShortTextMultiparserReplication(unittest.TestCase):
    def test_frozen_input_denominator_and_units(self):
        data = json.loads((ROOT / "experiments/short_text_multiparser_replication1/INPUTS.json").read_text())
        self.assertEqual(len(data["records"]), 30)
        for row in data["records"]:
            self.assertEqual([row["conditions"][name]["unit_count"] for name in M3.CONDITIONS], [5, 1, 5])

    def test_threshold_mapping(self):
        self.assertEqual(M3.THRESHOLD_MAP, {
            "original": "clean",
            "merged_sentence": "semicolon_all",
            "merged_exact_clause": "semicolon_all",
        })

    def test_exact_mcnemar(self):
        self.assertEqual(M3.binomial_two_sided(0, 0), 1.0)
        self.assertAlmostEqual(M3.binomial_two_sided(29, 0), 2 / (2 ** 29))
        self.assertEqual(M3.binomial_two_sided(2, 2), 1.0)


if __name__ == "__main__":
    unittest.main()
