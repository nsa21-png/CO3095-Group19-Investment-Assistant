# Testing technique: Symbolic execution. Tool: unittest.

import unittest

from tdas1.report_path_checks import execute, load_rows


class TestReportSymbolicExecution(unittest.TestCase):

    def test_bounded_symbolic_witnesses(self):
        rows = load_rows()
        self.assertEqual(len(rows), 43)

        for number, row in enumerate(rows, 1):
            route, args, expected, parent, pos = row

            with self.subTest(run=number):
                observed, outcome = execute(*args)
                _, original = execute(*args, instrument=False)

                self.assertEqual(observed, route)
                self.assertEqual(outcome, expected)
                self.assertEqual(original, expected)

                steps = "".join(tag[1] for tag in route if tag[0] == "*")

                for visit in steps.split("-"):
                    self.assertLessEqual(len(visit), 2)

    def test_condition_outcomes(self):
        events = {event for row in load_rows() for event in row[0]}

        for condition in "ABEFHIJKL":
            self.assertIn(condition + "+", events)
            self.assertIn(condition + "-", events)

        self.assertIn("C-", events)
        self.assertIn("*+", events)
        self.assertIn("*-", events)
