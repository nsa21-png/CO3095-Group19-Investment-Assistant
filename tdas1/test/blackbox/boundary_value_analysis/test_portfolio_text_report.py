# Testing technique: Boundary value analysis. Tool: unittest.

import tempfile
import unittest
from pathlib import Path

from investment_assistant.products import portfolio_text_report
from tdas1.test.report_fixtures import make_portfolio, small_position


class TestPortfolioTextReport(unittest.TestCase):
    def test_zero_one_and_two_holdings(self):
        for count in (0, 1, 2):
            with self.subTest(count=count):
                report = portfolio_text_report(make_portfolio(count))
                self.assertEqual(report.count("(stock):"), count)
                self.assertIn(f"Total value: {count * 250:.2f}", report)
                if count:
                    self.assertIn(f"Number of holdings: {count}", report)
                else:
                    self.assertIn("No holdings yet.", report)

    def test_either_side_of_half_a_penny(self):
        for units, value, weight in ((0.0049, "0.00", "0.00%"),
                                     (0.0051, "0.01", "100.00%")):
            with self.subTest(units=units):
                report = portfolio_text_report(small_position(units))
                self.assertIn("No price set; valued at cost.", report)
                self.assertIn("Total value: " + value, report)
                self.assertIn("stock: " + weight, report)
                self.assertEqual("Return:" in report, value == "0.01")

    def test_blank_and_shortest_text_filename(self):
        portfolio = make_portfolio(priced=False)
        for path in ("", " ", "\t"):
            with self.subTest(path=path), self.assertRaisesRegex(
                    ValueError, "cannot be empty"):
                portfolio_text_report(portfolio, path)
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            with self.assertRaisesRegex(ValueError, "must end in"):
                portfolio_text_report(portfolio, str(directory / ".txt"))
            path = directory / "a.TXT"
            text = portfolio_text_report(portfolio, f" {path} ")
            self.assertEqual(path.read_text(encoding="utf-8"), text)
            with self.assertRaisesRegex(ValueError, "already exists"):
                portfolio_text_report(make_portfolio(0), str(path))
            self.assertEqual(path.read_text(encoding="utf-8"), text)
