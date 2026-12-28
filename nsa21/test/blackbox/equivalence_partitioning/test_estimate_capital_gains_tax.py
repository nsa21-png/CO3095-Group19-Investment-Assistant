"""NED-05 black-box tests: equivalence partitioning.

Tool: unittest. Inputs and outputs are split into classes, and one value
stands for each class. A sale is (amount received, amount paid).

Class  Input or output    Range                      Value   Expected
EP1    number of sales    below 1 (invalid)          0       ValueError
EP2    number of sales    1 to 20 (valid)            2       accepted
EP3    number of sales    above 20 (invalid)         25      ValueError
EP4    taxable income     below 0 (invalid)          -400    ValueError
EP5    taxable income     0 or more (valid)          20000   accepted
EP6    amount received    below 0 (invalid)          -70     ValueError
EP7    amount paid        below 0 (invalid)          -70     ValueError
EP8    a sale             received above paid        7000    a gain
EP9    a sale             received up to paid        -2500   a loss
EP10   net gain           0 or less                  -2500   no gain
EP11   net gain           above 0 up to 3000         1200    no tax
EP12   gain and income    all inside the basic band  -       18%
EP13   gain and income    all above the basic band   -       24%
EP14   gain and income    part inside, part above    -       18% and 24%
"""

import unittest

from investment_assistant.calculators import estimate_capital_gains_tax

GAIN = (12000, 5000)
LOSS = (2000, 4500)


class TestEquivalencePartitioning(unittest.TestCase):
    """At least one test for each equivalence class."""

    def test_valid_classes(self):
        """EP2, EP5, EP8, EP9 and EP12: expected tax of 270.

        7000 - 2500 = 4500 net gain, 4500 - 3000 = 1500 taxable, and
        1500 x 18% = 270.
        """
        result = estimate_capital_gains_tax([GAIN, LOSS], 20000)
        self.assertEqual(7000, result["gains"])
        self.assertEqual(2500, result["losses"])
        self.assertEqual(4500, result["net_gain"])
        self.assertEqual(1500, result["taxable_gain"])
        self.assertEqual(270, result["tax"])
        self.assertEqual("basic rate", result["outcome"])

    def test_invalid_number_of_sales(self):
        """EP1 and EP3: expected ValueError."""
        for number in (0, 25):
            with self.subTest(number=number):
                with self.assertRaises(ValueError):
                    estimate_capital_gains_tax([GAIN] * number, 20000)

    def test_invalid_income(self):
        """EP4: expected ValueError."""
        with self.assertRaises(ValueError):
            estimate_capital_gains_tax([GAIN], -400)

    def test_invalid_amounts(self):
        """EP6 and EP7: expected ValueError."""
        for sale in [(-70, 100), (100, -70)]:
            with self.subTest(sale=sale):
                with self.assertRaises(ValueError):
                    estimate_capital_gains_tax([GAIN, sale], 20000)

    def test_classes_with_no_tax(self):
        """EP10 and EP11: expected no tax and the allowance left."""
        cases = [(LOSS, "no gain", 3000),
                 ((6200, 5000), "within allowance", 1800)]
        for sale, outcome, left in cases:
            with self.subTest(outcome=outcome):
                result = estimate_capital_gains_tax([sale], 20000)
                self.assertEqual(outcome, result["outcome"])
                self.assertEqual(0, result["tax"])
                self.assertEqual(left, result["allowance_left"])

    def test_classes_above_the_basic_band(self):
        """EP13 and EP14, for a taxable gain of 4000.

        Expected: 4000 x 24% = 960 when the band is used up. With 1000 of
        the band left, 1000 x 18% + 3000 x 24% = 900.
        """
        for income, outcome, tax in [(50000, "higher rate", 960),
                                     (36700, "both rates", 900)]:
            with self.subTest(outcome=outcome):
                result = estimate_capital_gains_tax([GAIN], income)
                self.assertEqual(outcome, result["outcome"])
                self.assertEqual(tax, result["tax"])


if __name__ == "__main__":
    unittest.main()
