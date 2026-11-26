import unittest

import swan_null_successor3 as runner


class ParsePolicyTests(unittest.TestCase):
    def test_parent_journal_reference_is_stable_during_execute_patch(self):
        self.assertIsNot(runner._parent_journal, runner.Journal)
        original = runner.previous.Journal
        try:
            runner.previous.Journal = runner.Journal
            self.assertIsNot(runner._parent_journal, runner.previous.Journal)
        finally:
            runner.previous.Journal = original

    def test_unavailable_wrapper_uses_frozen_parent_function(self):
        journal = type("Journal", (), {"calls": {
            "source-null-slot-00-attempt-00": {"terminal": None}
        }})()
        self.assertEqual(runner.unavailable_sources(journal), {"source"})

    def test_non_object_response_is_source_failure(self):
        journal = object.__new__(runner.Journal)
        with self.assertRaisesRegex(runner.budget.DocumentFailure,
                                   "request_uncertain_no_retry"):
            journal._parse(None, {"input_token_bound": 1, "output_token_bound": 1,
                                  "nanodollars": 1})

    def test_dict_schema_still_uses_strict_parent_parser(self):
        journal = object.__new__(runner.Journal)
        with self.assertRaises(runner.budget.GlobalStop):
            journal._parse({}, {"input_token_bound": 1, "output_token_bound": 1,
                                "nanodollars": 1})

    def test_inherited_request_is_never_replayed(self):
        journal = object.__new__(runner.Journal)
        journal.previous = type("Parent", (), {"calls": {"source-null-slot-00-attempt-00": {}}})()
        journal.calls = {}
        with self.assertRaisesRegex(runner.budget.GlobalStop, "non-replayable"):
            journal.request("source-null-slot-00-attempt-00", "u", "s", 50, .7, .9)

    def test_incomplete_current_request_is_not_replayed(self):
        journal = object.__new__(runner.Journal)
        journal.previous = type("Parent", (), {"calls": {}})()
        journal.calls = {"source-null-slot-00-attempt-00": {"terminal": None}}
        with self.assertRaisesRegex(runner.budget.DocumentFailure,
                                   "request_uncertain_no_retry"):
            journal.request("source-null-slot-00-attempt-00", "u", "s", 50, .7, .9)


if __name__ == "__main__":
    unittest.main()
