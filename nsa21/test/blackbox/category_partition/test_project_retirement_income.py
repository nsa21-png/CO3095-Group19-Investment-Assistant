"""NED-07 black-box tests: category partition.

Tools: TSLgenerator and unittest. The specification is
project_retirement_income.txt. TSLgenerator turned it into the 28 test
frames in project_retirement_income.tsl.

Frames 13 to 28 use 10% growth, one year before retirement, and a State
Pension of 12000. Expected results come from the value at retirement of the
savings used. For example, in frame 24 the savings are 55000 at 67 and pay
10000 a year. Seven years cost 10000 x (1 + 1/1.1 + ... + 1/1.1^6) = 53553
and eight cost 58684, so the income is short from 67 + 7 = 74.
"""

import unittest

from investment_assistant.calculators import project_retirement_income

# Frames marked [error] in the specification.
ERROR_FRAMES = [
    (1, (17, 67, 1000, 0, 5, 20000, 12000)),
    (2, (70, 67, 1000, 0, 5, 20000, 12000)),
    (3, (40, 78, 1000, 0, 5, 20000, 12000)),
    (4, (40, 67, -1000, 0, 5, 20000, 12000)),
    (5, (40, 67, 0, 0, 5, 20000, 12000)),
    (7, (40, 67, 1000, 0, -100, 20000, 12000)),
    (10, (40, 67, 1000, 0, 5, 0, 12000)),
    (11, (40, 67, 1000, 0, 5, 20000, -1)),
]

# Frame, retirement age, savings, monthly contribution, target income, first
# age when the income is short, income in the last year.
VALID_FRAMES = [
    (13, 65, 115000, 0, 22000, None, 22000),
    (14, 65, 30000, 0, 22000, 66, 12000),
    (15, 65, 60000, 0, 22000, 70, 12000),
    (16, 65, 30000, 0, 12000, None, 12000),
    (17, 65, 15000, 0, 12000, 66, 12000),
    (18, 65, 115000, 100, 22000, None, 22000),
    (19, 65, 30000, 100, 22000, 66, 12000),
    (20, 65, 60000, 100, 22000, 70, 12000),
    (21, 65, 30000, 100, 12000, None, 12000),
    (22, 65, 15000, 100, 12000, 66, 12000),
    (23, 67, 90000, 0, 22000, None, 22000),
    (24, 67, 50000, 0, 22000, 74, 12000),
    (25, 67, 50000, 0, 10000, None, 12000),
    (26, 67, 90000, 100, 22000, None, 22000),
    (27, 67, 50000, 100, 22000, 74, 12000),
    (28, 67, 50000, 100, 10000, None, 12000),
]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the TSLgenerator frames."""

    def test_error_frames(self):
        """Frames 1 to 5, 7, 10 and 11: expected ValueError."""
        for frame, inputs in ERROR_FRAMES:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    project_retirement_income(*inputs)

    def test_contributions_only(self):
        """Frame 6: expected 100 x 12 x 5 years = 6000 at retirement."""
        result = project_retirement_income(62, 67, 0, 100, 0, 13000, 12000)
        self.assertEqual(6000, result["pot"])
        self.assertEqual(73, result["short_from"])

    def test_negative_growth(self):
        """Frame 8: 40000 halves to 20000, pays 10000, then halves again.

        Expected: 5000 at 68, so the income is short from 68.
        """
        result = project_retirement_income(
            66, 67, 40000, 0, -50, 22000, 12000)
        self.assertEqual(20000, result["pot"])
        self.assertEqual((68, 17000), result["incomes"][1])
        self.assertEqual(68, result["short_from"])

    def test_zero_growth_and_no_state_pension(self):
        """Frames 9 and 12: expected 23 years of 1000, with 0 left."""
        result = project_retirement_income(66, 67, 23000, 0, 0, 1000, 0)
        self.assertIsNone(result["short_from"])
        self.assertEqual(0, result["left"])

    def test_valid_frames(self):
        """Frames 13 to 28: expected results above."""
        for (frame, retirement_age, savings, monthly, target, short_from,
             last_income) in VALID_FRAMES:
            with self.subTest(frame=frame):
                result = project_retirement_income(
                    retirement_age - 1, retirement_age, savings, monthly, 10,
                    target, 12000)
                self.assertEqual(short_from, result["short_from"])
                self.assertEqual(last_income, result["incomes"][-1][1])


if __name__ == "__main__":
    unittest.main()
