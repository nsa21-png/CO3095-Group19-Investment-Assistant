"""NED-07 white-box tests: branch coverage.

Tools: unittest and coverage.py with --branch. Every decision is taken both
ways.

Decision                              True test       False test
B1  age below 18 or not below         test_b1_to_b3   test_b4
    retirement_age
B2  retirement_age > 75               test_b1_to_b3   test_b4
B3  target_income <= 0 or             test_b1_to_b3   test_b4
    state_pension < 0
B4  loop over the retirement years    test_b4         loop exit, same test
B5  year_age >= 67                    test_b4         test_b4
B6  left < drawn                      test_b6         test_b4
B7  short_from is None                test_b6         test_b6, next year
"""

import unittest

from investment_assistant.calculators import project_retirement_income


class TestBranchCoverage(unittest.TestCase):
    """Takes every branch at least once."""

    def test_b1_to_b3(self):
        """Expected: ValueError each time."""
        for inputs in [(67, 67, 1, 0, 0, 1, 0), (67, 77, 1, 0, 0, 1, 0),
                       (40, 67, 1, 0, 0, 1, -1)]:
            with self.subTest(inputs=inputs):
                self.assertRaises(
                    ValueError, project_retirement_income, *inputs)

    def test_b4(self):
        """2 years of 20000 then 23 of 8000 use 224000 of savings.

        Expected: 20000 every year from 65 to 89, with 1000 left.
        """
        result = project_retirement_income(
            64, 65, 225000, 0, 0, 20000, 12000)
        self.assertEqual([(age, 20000) for age in range(65, 90)],
                         result["incomes"])
        self.assertIsNone(result["short_from"])
        self.assertEqual(1000, result["left"])

    def test_b6(self):
        """Expected: 9000 at 67, then nothing, and short from 67."""
        result = project_retirement_income(66, 67, 9000, 0, 0, 10000, 0)
        self.assertEqual([(67, 9000), (68, 0)], result["incomes"][:2])
        self.assertEqual(67, result["short_from"])


if __name__ == "__main__":
    unittest.main()
