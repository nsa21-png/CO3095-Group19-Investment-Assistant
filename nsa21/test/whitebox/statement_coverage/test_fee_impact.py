"""NED-02 white-box tests: statement coverage.

Tools: unittest and coverage.py. The tests run every statement of
fee_impact and rate_after_fee at least once.
"""

import unittest

from investment_assistant.calculators import fee_impact


class TestStatementCoverage(unittest.TestCase):
    """The smallest set of tests that runs every statement."""

    def test_annual_fee_statement(self):
        """Runs the first raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Annual fee"):
            fee_impact(1000, 0, 5, 1, -1, 1)

    def test_other_fee_statement(self):
        """Runs the second raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Other fee"):
            fee_impact(1000, 0, 5, 1, 1, 11)

    def test_none_and_same(self):
        """Expected: no cost, and the same fee for both options."""
        result = fee_impact(1000, 0, 5, 1, 0, 0)
        self.assertEqual(0, result["fee_cost"])
        self.assertEqual("none", result["impact"])
        self.assertEqual("same", result["cheaper_option"])

    def test_low_and_current(self):
        """Expected: a cost of 10.50, and the current option is cheaper."""
        result = fee_impact(1000, 0, 5, 1, 1, 2)
        self.assertAlmostEqual(10.50, result["fee_cost"], places=2)
        self.assertEqual("low", result["impact"])
        self.assertEqual("current", result["cheaper_option"])

    def test_medium_and_other(self):
        """Expected: a saving of 115.49 from the other option."""
        result = fee_impact(1000, 0, 5, 10, 1, 0.25)
        self.assertAlmostEqual(115.49, result["saving"], places=2)
        self.assertEqual("medium", result["impact"])
        self.assertEqual("other", result["cheaper_option"])

    def test_high(self):
        """Expected: a cost of 483.15."""
        result = fee_impact(1000, 0, 5, 20, 1, 0)
        self.assertAlmostEqual(483.15, result["fee_cost"], places=2)
        self.assertEqual("high", result["impact"])


if __name__ == "__main__":
    unittest.main()
