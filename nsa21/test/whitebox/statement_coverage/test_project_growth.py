"""NED-01 white-box tests: statement coverage.

Tools: unittest and coverage.py. The tests run every statement of
project_growth at least once.

    coverage run -m unittest nsa21.test.whitebox.statement_coverage\
.test_project_growth
    coverage report -m
"""

import unittest

from investment_assistant.calculators import project_growth


class TestStatementCoverage(unittest.TestCase):
    """The smallest set of tests that runs every statement."""

    def test_negative_lump_sum_statement(self):
        """Runs the first raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Lump sum"):
            project_growth(-1, 100, 5, 1)

    def test_negative_contribution_statement(self):
        """Runs the second raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Monthly contribution"):
            project_growth(1000, -1, 5, 1)

    def test_nothing_invested_statement(self):
        """Runs the third raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Enter a lump sum"):
            project_growth(0, 0, 5, 1)

    def test_rate_statement(self):
        """Runs the fourth raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Annual rate"):
            project_growth(1000, 100, 101, 1)

    def test_years_statement(self):
        """Runs the fifth raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Years"):
            project_growth(1000, 100, 5, 0)

    def test_gain_paid_at_start(self):
        """Runs the pay-at-start and gain statements. Expected: 2282.26."""
        result = project_growth(1000, 100, 5, 1, True)
        self.assertAlmostEqual(2282.26, result["final_value"], places=2)
        self.assertEqual("gain", result["outcome"])

    def test_loss_paid_at_end(self):
        """Runs the pay-at-end and loss statements. Expected: 2122.25."""
        result = project_growth(1000, 100, -5, 1)
        self.assertAlmostEqual(2122.25, result["final_value"], places=2)
        self.assertEqual("loss", result["outcome"])

    def test_no_change(self):
        """Runs the no-change statement. Expected: 2200.00."""
        result = project_growth(1000, 100, 0, 1)
        self.assertEqual(2200, result["final_value"])
        self.assertEqual("no change", result["outcome"])


if __name__ == "__main__":
    unittest.main()
