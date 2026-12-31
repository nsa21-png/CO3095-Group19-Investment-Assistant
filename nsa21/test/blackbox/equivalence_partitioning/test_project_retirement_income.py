"""NED-07 black-box tests: equivalence partitioning.

Tool: unittest. Inputs and outputs are split into classes, and one value
stands for each class.

Class  Input or output         Range                     Value   Expected
EP1    age                     below 18 (invalid)        10      ValueError
EP2    age                     18 to retirement (valid)  66      accepted
EP3    age                     at retirement (invalid)   70      ValueError
EP4    retirement age          up to 66 (valid)          65      accepted
EP5    retirement age          67 to 75 (valid)          75      accepted
EP6    retirement age          above 75 (invalid)        80      ValueError
EP7    savings, contribution   below 0 (invalid)         -500    ValueError
EP8    target income           0 or less (invalid)       -100    ValueError
EP9    State Pension           below 0 (invalid)         -100    ValueError
EP10   yearly growth           -100 or less (invalid)    -150    ValueError
EP11   yearly growth           above 100 (invalid)       150     ValueError
EP12   target income           above the State Pension   22000   savings used
EP13   target income           State Pension or less     10000   none used
EP14   savings                 last until 90             250000  never short
EP15   savings                 run out before 90         100000  short at 77
"""

import unittest

from investment_assistant.calculators import project_retirement_income


class TestEquivalencePartitioning(unittest.TestCase):
    """At least one test for each equivalence class."""

    def test_savings_that_last(self):
        """EP2, EP12 and EP14: 10000 a year is used for 23 years.

        Expected: 22000 every year and 250000 - 230000 = 20000 left.
        """
        result = project_retirement_income(66, 67, 250000, 0, 0, 22000, 12000)
        self.assertEqual([(age, 22000) for age in range(67, 90)],
                         result["incomes"])
        self.assertIsNone(result["short_from"])
        self.assertEqual(20000, result["left"])

    def test_savings_that_run_out(self):
        """EP15: 100000 pays 10000 a year for 10 years, from 67 to 76.

        Expected: short from 77, with only the State Pension after that.
        """
        result = project_retirement_income(66, 67, 100000, 0, 0, 22000, 12000)
        self.assertEqual(77, result["short_from"])
        self.assertEqual((76, 22000), result["incomes"][9])
        self.assertEqual((77, 12000), result["incomes"][10])
        self.assertEqual(0, result["left"])

    def test_early_retirement(self):
        """EP4: expected 20000 a year from savings until 67, then 8000."""
        result = project_retirement_income(64, 65, 48000, 0, 0, 20000, 12000)
        self.assertEqual(68, result["short_from"])

    def test_growth_before_and_after_retirement(self):
        """EP5: 10000 grows by 10% to 11000, then 1000 is used each year.

        Expected: 10000 grows back to 11000 every year, so 11000 is left.
        """
        result = project_retirement_income(74, 75, 10000, 0, 10, 1000, 0)
        self.assertEqual(11000, result["pot"])
        self.assertEqual(11000, result["left"])

    def test_state_pension_covers_the_target(self):
        """EP13: expected income of 12000 and no savings used."""
        result = project_retirement_income(66, 67, 5000, 0, 0, 10000, 12000)
        self.assertEqual((67, 12000), result["incomes"][0])
        self.assertEqual(5000, result["left"])

    def test_invalid_classes(self):
        """EP1, EP3 and EP6 to EP11: expected ValueError."""
        cases = [
            ("EP1", (10, 67, 1000, 0, 0, 20000, 12000)),
            ("EP3", (70, 70, 1000, 0, 0, 20000, 12000)),
            ("EP6", (40, 80, 1000, 0, 0, 20000, 12000)),
            ("EP7 savings", (40, 67, -500, 0, 0, 20000, 12000)),
            ("EP7 contribution", (40, 67, 0, -500, 0, 20000, 12000)),
            ("EP8", (40, 67, 1000, 0, 0, -100, 12000)),
            ("EP9", (40, 67, 1000, 0, 0, 20000, -100)),
            ("EP10", (40, 67, 1000, 0, -150, 20000, 12000)),
            ("EP11", (40, 67, 1000, 0, 150, 20000, 12000)),
        ]
        for name, inputs in cases:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    project_retirement_income(*inputs)


if __name__ == "__main__":
    unittest.main()
