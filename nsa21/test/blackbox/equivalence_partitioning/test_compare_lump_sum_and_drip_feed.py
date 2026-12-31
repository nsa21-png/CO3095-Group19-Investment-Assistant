"""NED-09 black-box tests: equivalence partitioning.

Tool: unittest. Inputs and outputs are split into classes, and one value
stands for each class.

Class  Input or output     Range                        Value    Expected
EP1    amount              0 or less (invalid)          -100     ValueError
EP2    amount              above 0 (valid)              12000    accepted
EP3    months              below 2, above 60 (invalid)  -3, 80   ValueError
EP4    months              2 to 60 (valid)              12       accepted
EP5    yearly growth       -100 or less, over 100       -150     ValueError
EP6    cash interest       outside 0 to 100             -5, 150  ValueError
EP7    market fall         outside 0 to 90              -5, 95   ValueError
EP8    month of the fall   not one of the months        -1, 20   ValueError
EP9    yearly growth       above 0                      7        lump sum
EP10   yearly growth       below 0                      -7       drip-feeding
EP11   market fall         above 0 (valid)              50       drip-feeding
EP12   cash interest       above 0 (valid)              5        drip-feeding
EP13   difference          none                         0        same
"""

import unittest

from investment_assistant.calculators import compare_lump_sum_and_drip_feed


class TestEquivalencePartitioning(unittest.TestCase):
    """At least one test for each equivalence class."""

    def test_which_option_is_ahead(self):
        """EP2, EP4, EP9, EP10, EP12 and EP13: expected option above."""
        for growth, interest, ahead in [(7, 0, "lump sum"),
                                        (-7, 0, "drip-feeding"),
                                        (0, 5, "drip-feeding"),
                                        (0, 0, "same")]:
            with self.subTest(growth=growth, interest=interest):
                result = compare_lump_sum_and_drip_feed(
                    12000, 12, growth, interest, 0, 1)
                self.assertEqual(ahead, result["ahead"])

    def test_growth(self):
        """EP9: a year at 7%. Expected: 12000 x 1.07 = 12840."""
        result = compare_lump_sum_and_drip_feed(12000, 12, 7, 0, 0, 1)
        self.assertEqual(12840, result["lump_sum"])
        self.assertEqual(12000, result["lump_sum_lowest"])

    def test_market_fall(self):
        """EP11: the market halves in month 7 of 12.

        Expected: 6000 left of the lump sum. Drip-feeding has invested
        7000, so it has 3500 plus 5 more payments of 1000.
        """
        result = compare_lump_sum_and_drip_feed(12000, 12, 0, 0, 50, 7)
        self.assertEqual(6000, result["lump_sum"])
        self.assertEqual(8500, result["drip_feed"])
        self.assertEqual(8500, result["drip_feed_lowest"])
        self.assertEqual(2500, result["difference"])
        self.assertEqual("drip-feeding", result["ahead"])

    def test_invalid_classes(self):
        """EP1, EP3 and EP5 to EP8: expected ValueError."""
        cases = [("EP1", (-100, 12, 5, 3, 0, 1)),
                 ("EP3 low", (12000, -3, 5, 3, 0, 1)),
                 ("EP3 high", (12000, 80, 5, 3, 0, 1)),
                 ("EP5 low", (12000, 12, -150, 3, 0, 1)),
                 ("EP5 high", (12000, 12, 150, 3, 0, 1)),
                 ("EP6 low", (12000, 12, 5, -5, 0, 1)),
                 ("EP6 high", (12000, 12, 5, 150, 0, 1)),
                 ("EP7 low", (12000, 12, 5, 3, -5, 1)),
                 ("EP7 high", (12000, 12, 5, 3, 95, 1)),
                 ("EP8 low", (12000, 12, 5, 3, 20, -1)),
                 ("EP8 high", (12000, 12, 5, 3, 20, 20))]
        for name, inputs in cases:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    compare_lump_sum_and_drip_feed(*inputs)


if __name__ == "__main__":
    unittest.main()
