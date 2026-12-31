"""NED-08 white-box tests: statement coverage.

Tools: unittest and coverage.py. The tests run every statement of
compare_debt_and_investing at least once.
"""

import unittest

from investment_assistant.calculators import compare_debt_and_investing


class TestStatementCoverage(unittest.TestCase):
    """The smallest set of tests that runs every statement."""

    def test_error_statements(self):
        """Runs the four raise statements. Expected: their messages."""
        cases = [((0, 5, 100, 100, 5, 1), "Enter a debt"),
                 ((500, -1, 100, 100, 5, 1), "Debt interest"),
                 ((500, 5, 100, 100, -100, 1), "Growth must"),
                 ((500, 5, 100, 100, 5, 0), "Years must")]
        for inputs, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    compare_debt_and_investing(*inputs)

    def test_each_advice(self):
        """Runs the three advice statements.

        1000 is cleared in month 5 at 200 a month, without interest.
        Expected: 2400 - 1000 = 1400 left when nothing grows.
        """
        result = compare_debt_and_investing(1000, 0, 100, 100, 0, 1)
        self.assertEqual(5, result["debt_first_cleared"])
        self.assertEqual(1400, result["debt_first"])
        self.assertEqual("no difference", result["advice"])
        for debt_rate, growth, advice in [(30, 0, "pay off debt"),
                                          (0, 30, "invest")]:
            with self.subTest(advice=advice):
                result = compare_debt_and_investing(
                    1000, debt_rate, 100, 100, growth, 1)
                self.assertEqual(advice, result["advice"])


if __name__ == "__main__":
    unittest.main()
