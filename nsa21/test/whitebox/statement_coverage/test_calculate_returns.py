"""NED-03 white-box tests: statement coverage.

Tools: unittest and coverage.py. The tests run every statement of
calculate_returns at least once.
"""

import unittest

from investment_assistant.calculators import calculate_returns


class TestStatementCoverage(unittest.TestCase):
    """The smallest set of tests that runs every statement."""

    def test_error_statements(self):
        """Runs all four raises. Expected: the message of each."""
        cases = [
            ("Amount invested", (0, [1100], 3)),
            ("Enter values", (1000, [], 3)),
            ("Inflation", (1000, [1100], 101)),
            ("Yearly values", (1000, [-1], 3)),
        ]
        for message, inputs in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    calculate_returns(*inputs)

    def test_ahead_of_inflation(self):
        """Expected: 21% in total and 14.05% after inflation."""
        result = calculate_returns(1000, [1100, 1210], 3)
        self.assertAlmostEqual(21, result["total_return"], places=2)
        self.assertAlmostEqual(14.05, result["real_total_return"], places=2)
        self.assertEqual("ahead of inflation", result["outcome"])

    def test_behind_inflation_after_zero(self):
        """Runs the else for a year that starts at 0. Expected: -50%."""
        result = calculate_returns(1000, [0, 500], 3)
        self.assertAlmostEqual(-50, result["total_return"], places=2)
        self.assertEqual([-100.0, 0.0], result["yearly_returns"])
        self.assertEqual("behind inflation", result["outcome"])

    def test_level_with_inflation(self):
        """Expected: 0% after inflation."""
        result = calculate_returns(1000, [1030], 3)
        self.assertEqual("level with inflation", result["outcome"])


if __name__ == "__main__":
    unittest.main()
