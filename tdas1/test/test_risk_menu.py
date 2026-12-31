"""Integration testing. Tool: unittest.

Drive the risk calculation through the application.
"""

import unittest

from tdas1.test.test_product_menu import session


class TestRiskMenu(unittest.TestCase):
    def test_product_prices(self):
        out = session("4", "5", "10.00  9 9.90", "0", "0")
        self.assertIn("5. Risk measures for a product or portfolio", out)
        self.assertIn("Falling periods  1 out of 2", out)
        self.assertIn("Volatility per period  10.00%", out)
        self.assertIn("Largest drop from a peak  10.00%", out)
        self.assertIn("Worst period return  -10.00%", out)

    def test_recover_then_measure_portfolio_totals(self):
        out = session("4", "5", "bad 123", "5", "5", "5", "12 0 5",
                      "5", "12000 9000 8100", "0", "0")
        self.assertEqual(out.count("Please check your answers."), 3)
        self.assertIn("Largest drop from a peak  32.50%", out)
        self.assertIn("Volatility per period  7.50%", out)

    def test_two_prices_show_single_period_warning(self):
        out = session("4", "5", "£10.50 £0", "0", "0")
        self.assertIn("Only one return", out)
        self.assertIn("Largest drop from a peak  100.00%", out)
        self.assertIn("Worst period return  -100.00%", out)

    def test_bad_amounts_return_to_menu(self):
        for text in ("", "1 1.001", "0 20", "10 -1", "20 nan", "1 £",
                     "0.01 10000000000000000000000000000"):
            with self.subTest(text=text):
                out = session("4", "5", text, "5", "100 100 100", "0", "0")
                self.assertEqual(out.count("Please check your answers."), 1)
                self.assertIn("Volatility per period  0.00%", out)
                self.assertNotIn("Only one return", out)
