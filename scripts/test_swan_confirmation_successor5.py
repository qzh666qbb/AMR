import unittest

import swan_confirmation_successor5 as runner


class LineageSuccessorTests(unittest.TestCase):
    def test_output_identity(self):
        self.assertEqual(runner.implementation.OUT.name,
                         "swan_v4_independent_confirmation5")

    def test_parent_is_v2_evidence(self):
        self.assertEqual(runner.implementation.PARENT.name,
                         "swan_v4_independent_confirmation2")


if __name__ == "__main__":
    unittest.main()
