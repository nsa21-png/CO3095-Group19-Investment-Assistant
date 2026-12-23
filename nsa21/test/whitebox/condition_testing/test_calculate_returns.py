"""NED-03 white-box tests: condition testing.

Tool: unittest. Every single condition is made both true and false,
including each half of the two combined decisions.

Condition                True case  False case
amount_invested <= 0     C1         C7
years < 1                C2         C7
years > 60               C3         C7
inflation_rate <= -100   C4         C7
inflation_rate > 100     C5         C7
value < 0                C6         C7
previous > 0             C7         C8
real_annualised > 0      C7         C8
real_annualised < 0      C8         C9
"""

import unittest

from investment_assistant.calculators import calculate_returns


class TestConditions(unittest.TestCase):
    """Makes each condition true and false at least once."""

    def test_c1_to_c6_invalid_inputs(self):
        """One condition true in each case. Expected: ValueError."""
        cases = [
            ("C1", (0, [1100], 3)),
            ("C2", (1000, [], 3)),
            ("C3", (1000, [1100] * 61, 3)),
            ("C4", (1000, [1100], -100)),
            ("C5", (1000, [1100], 100.5)),
            ("C6", (1000, [1100, -1], 3)),
        ]
        for case, inputs in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    calculate_returns(*inputs)

    def test_c7_growth(self):
        """Expected: 10% a year, ahead of inflation."""
        result = calculate_returns(1000, [1100], 3)
        self.assertAlmostEqual(10, result["annualised_return"], places=2)
        self.assertEqual("ahead of inflation", result["outcome"])

    def test_c8_year_starting_at_zero(self):
        """Expected: 0% for the second year, behind inflation."""
        result = calculate_returns(1000, [0, 500], 3)
        self.assertEqual([-100.0, 0.0], result["yearly_returns"])
        self.assertEqual("behind inflation", result["outcome"])

    def test_c9_no_real_change(self):
        """Expected: level with inflation."""
        result = calculate_returns(1000, [1030], 3)
        self.assertEqual("level with inflation", result["outcome"])


if __name__ == "__main__":
    unittest.main()
