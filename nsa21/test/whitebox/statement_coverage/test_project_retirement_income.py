"""NED-07 white-box tests: statement coverage.

Tools: unittest and coverage.py. The tests run every statement of
project_retirement_income at least once.
"""

import unittest

from investment_assistant.calculators import project_retirement_income


class TestStatementCoverage(unittest.TestCase):
    """The smallest set of tests that runs every statement."""

    def test_error_statements(self):
        """Runs the three raise statements. Expected: their messages."""
        cases = [((17, 67, 1, 0, 0, 1, 0), "Your age must"),
                 ((40, 76, 1, 0, 0, 1, 0), "Retirement age cannot"),
                 ((40, 67, 1, 0, 0, 0, 0), "Enter a target income")]
        for inputs, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    project_retirement_income(*inputs)

    def test_savings_run_out(self):
        """25000 pays 10000 a year. Expected: 5000 for the third year."""
        result = project_retirement_income(74, 75, 25000, 0, 0, 22000, 12000)
        self.assertEqual(25000, result["pot"])
        self.assertEqual((77, 17000), result["incomes"][2])
        self.assertEqual(77, result["short_from"])
        self.assertEqual(0, result["left"])


if __name__ == "__main__":
    unittest.main()
