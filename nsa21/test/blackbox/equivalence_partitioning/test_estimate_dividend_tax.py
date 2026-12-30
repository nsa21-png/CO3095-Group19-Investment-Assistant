"""NED-06 black-box tests: equivalence partitioning.

Tool: unittest. Inputs and outputs are split into classes, and one value
stands for each class.

Class  Input or output       Range                       Value   Expected
EP1    number of dividends   below 1 (invalid)           0       ValueError
EP2    number of dividends   1 to 50 (valid)             3       accepted
EP3    number of dividends   above 50 (invalid)          60      ValueError
EP4    a dividend            below 0 (invalid)           -25     ValueError
EP5    a dividend            0 or more (valid)           1000    accepted
EP6    other income          below 0 (invalid)           -300    ValueError
EP7    other income          below the allowance         10570   part covered
EP8    other income          allowance or more           29570   not covered
EP9    total income          up to 100000                32570   12570
EP10   total income          100000 to 125140            110500  7320
EP11   total income          above 125140                132500  0
EP12   tax rates that apply  none                        500     no tax
EP13   tax rates that apply  one                         2500    one rate
EP14   tax rates that apply  more than one               5000    two rates

EP9 to EP11 expect the Personal Allowance shown.
"""

import unittest

from investment_assistant.calculators import estimate_dividend_tax


class TestEquivalencePartitioning(unittest.TestCase):
    """At least one test for each equivalence class."""

    def test_gov_uk_example(self):
        """EP2, EP5, EP8, EP9 and EP13: the example on GOV.UK.

        3000 of dividends on top of 29570 of wages. Expected: 500 untaxed,
        then 2500 x 10.75% = 268.75.
        """
        result = estimate_dividend_tax([1000, 1500, 500], 29570)
        self.assertEqual(3000, result["total"])
        self.assertEqual(12570, result["personal_allowance"])
        self.assertEqual(500, result["untaxed"])
        self.assertEqual([(10.75, 2500)], result["taxed"])
        self.assertEqual(268.75, result["tax"])

    def test_invalid_classes(self):
        """EP1, EP3, EP4 and EP6: expected ValueError."""
        cases = [("EP1", [], 20000), ("EP3", [10] * 60, 20000),
                 ("EP4", [100, -25], 20000), ("EP6", [100], -300)]
        for name, dividends, income in cases:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    estimate_dividend_tax(dividends, income)

    def test_income_below_the_personal_allowance(self):
        """EP7: 2000 is covered. Expected: 2000 x 10.75% = 215."""
        result = estimate_dividend_tax([4500], 10570)
        self.assertEqual(2000, result["covered"])
        self.assertEqual(215, result["tax"])

    def test_higher_incomes(self):
        """EP10 and EP11: expected 2000 x 35.75% and 2000 x 39.35%."""
        for income, allowance, tax in [(108000, 7320, 715),
                                       (130000, 0, 787)]:
            with self.subTest(income=income):
                result = estimate_dividend_tax([2500], income)
                self.assertEqual(allowance, result["personal_allowance"])
                self.assertEqual(tax, result["tax"])

    def test_number_of_rates(self):
        """EP12 and EP14: expected no tax, then 715 + 983.75."""
        result = estimate_dividend_tax([500], 20000)
        self.assertEqual([], result["taxed"])
        self.assertEqual(0, result["tax"])
        result = estimate_dividend_tax([5000], 122640)
        self.assertEqual([(35.75, 2000), (39.35, 2500)], result["taxed"])
        self.assertEqual(1698.75, result["tax"])


if __name__ == "__main__":
    unittest.main()
