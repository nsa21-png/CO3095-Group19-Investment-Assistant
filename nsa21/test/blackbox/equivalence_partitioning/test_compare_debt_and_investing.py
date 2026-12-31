"""NED-08 black-box tests: equivalence partitioning.

Tool: unittest. Inputs and outputs are split into classes, and one value
stands for each class.

Class  Input or output       Range                    Value   Expected
EP1    debt                  0 or less (invalid)      -50     ValueError
EP2    debt                  above 0 (valid)          2000    accepted
EP3    spare money           0 or less (invalid)      -50     ValueError
EP4    spare money           above 0 (valid)          100     accepted
EP5    normal payment        below 0 (invalid)        -50     ValueError
EP6    normal payment        0 or more (valid)        100     accepted
EP7    debt interest         outside 0 to 100         -5, 150 ValueError
EP8    growth                -100 or less, over 100   -150    ValueError
EP9    years                 outside 1 to 60          -1, 80  ValueError
EP10   debt interest         above the growth         20, 0   pay off debt
EP11   debt interest         below the growth         0, 10   invest
EP12   debt interest         same as the growth       0, 0    no difference
EP13   debt                  cleared by both          1200    two months
EP14   debt                  cleared only when first  2000    one month
EP15   debt                  not cleared              3000    None twice
"""

import unittest

from investment_assistant.calculators import compare_debt_and_investing


class TestEquivalencePartitioning(unittest.TestCase):
    """At least one test for each equivalence class."""

    def test_advice(self):
        """EP2, EP4, EP6 and EP10 to EP12: expected advice above."""
        for debt_rate, growth, advice in [(20, 0, "pay off debt"),
                                          (0, 10, "invest"),
                                          (0, 0, "no difference")]:
            with self.subTest(advice=advice):
                result = compare_debt_and_investing(
                    2000, debt_rate, 100, 100, growth, 1)
                self.assertEqual(advice, result["advice"])

    def test_debt_cleared(self):
        """EP13 to EP15: no interest or growth, so months can be counted.

        1200 takes 6 months at 200 or 12 at 100. 2000 takes 10 at 200.
        Expected: 2400 paid in, less the debt, is left either way.
        """
        for debt, first, second in [(1200, 6, 12), (2000, 10, None),
                                    (3000, None, None)]:
            with self.subTest(debt=debt):
                result = compare_debt_and_investing(debt, 0, 100, 100, 0, 1)
                self.assertEqual(first, result["debt_first_cleared"])
                self.assertEqual(second, result["invest_first_cleared"])
                self.assertEqual(2400 - debt, result["debt_first"])
                self.assertEqual(2400 - debt, result["invest_first"])

    def test_invalid_classes(self):
        """EP1, EP3, EP5 and EP7 to EP9: expected ValueError."""
        cases = [("EP1", (-50, 5, 100, 100, 5, 1)),
                 ("EP3", (2000, 5, 100, -50, 5, 1)),
                 ("EP5", (2000, 5, -50, 100, 5, 1)),
                 ("EP7 low", (2000, -5, 100, 100, 5, 1)),
                 ("EP7 high", (2000, 150, 100, 100, 5, 1)),
                 ("EP8 low", (2000, 5, 100, 100, -150, 1)),
                 ("EP8 high", (2000, 5, 100, 100, 150, 1)),
                 ("EP9 low", (2000, 5, 100, 100, 5, -1)),
                 ("EP9 high", (2000, 5, 100, 100, 5, 80))]
        for name, inputs in cases:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    compare_debt_and_investing(*inputs)


if __name__ == "__main__":
    unittest.main()
