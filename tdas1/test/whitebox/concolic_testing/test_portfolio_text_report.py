# Testing technique: Concolic testing. Tool: unittest.

import unittest

from tdas1.report_path_checks import execute, load_rows


class TestReportConcolicExecution(unittest.TestCase):

    def test_parent_based_negations(self):
        rows = load_rows()
        self.assertEqual(len(rows), 43)
        observed = []

        for number, row in enumerate(rows, 1):
            route, args, expected, parent, pos = row

            with self.subTest(run=number):
                events, outcome = execute(*args)
                _, original = execute(*args, instrument=False)
                self.assertEqual(original, expected)
                self.assertEqual(events, route)
                self.assertEqual(outcome, expected)

                if number == 1:
                    self.assertIsNone(parent)
                    self.assertEqual(args, ["priced", "none"])
                    self.assertEqual(outcome[0], "success")
                else:
                    self.assertTrue(0 < parent < number)
                    self.assertGreaterEqual(pos, 0)

                    base = observed[parent - 1]

                    self.assertNotEqual(args, rows[parent - 1][1])
                    self.assertEqual(base[:pos], events[:pos])
                    self.assertEqual(base[pos][0], events[pos][0])
                    self.assertNotEqual(base[pos][1], events[pos][1])

            observed.append(events)
