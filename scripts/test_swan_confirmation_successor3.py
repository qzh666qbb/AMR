import unittest

import swan_confirmation_successor3 as runner


class Successor3PolicyTests(unittest.TestCase):
    def test_non_object_is_source_failure(self):
        journal = object.__new__(runner.Journal)
        with self.assertRaisesRegex(runner.BUDGET.DocumentFailure,
                                   "request_uncertain_no_retry"):
            journal._parse(None, {"input_token_bound": 1, "output_token_bound": 1,
                                  "nanodollars": 1})

    def test_object_stays_strict(self):
        journal = object.__new__(runner.Journal)
        with self.assertRaises(runner.BUDGET.GlobalStop):
            journal._parse({}, {"input_token_bound": 1, "output_token_bound": 1,
                                "nanodollars": 1})

    def test_parent_request_is_not_replayed(self):
        journal = object.__new__(runner.Journal)
        journal.previous = type("Parent", (), {"calls": {"x-slot-00-attempt-00": {}}})()
        journal.calls = {}
        with self.assertRaisesRegex(runner.BUDGET.GlobalStop, "non-replayable"):
            journal.request("x-slot-00-attempt-00", "u", "s", 50, .7, .9)


if __name__ == "__main__":
    unittest.main()
