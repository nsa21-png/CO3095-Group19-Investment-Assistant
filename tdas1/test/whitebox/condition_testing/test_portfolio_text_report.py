# Testing technique: Condition testing. Tool: unittest.

import tempfile
import unittest
from pathlib import Path

from investment_assistant.products import portfolio_text_report
from tdas1.test.report_fixtures import make_portfolio, small_position


class TestPortfolioTextReport(unittest.TestCase):
    def test_portfolio_type_and_empty_state(self):
        with self.assertRaisesRegex(ValueError, "valid portfolio"):
            portfolio_text_report(None)
        empty = portfolio_text_report(make_portfolio(0))
        self.assertIn("No holdings yet.", empty)
        self.assertIn("HOLDINGS", portfolio_text_report(make_portfolio()))

    def test_path_conditions(self):
        portfolio = make_portfolio()
        text = portfolio_text_report(portfolio, None)
        for path in (10, "", "   ", "report.pdf"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                portfolio_text_report(portfolio, path)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "Report.TxT"
            self.assertEqual(portfolio_text_report(portfolio, str(path)), text)
            self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_return_and_weight_depend_on_different_totals(self):
        # The cost rounds to zero. A quote can still give a nonzero value.
        portfolio = small_position()
        before = portfolio_text_report(portfolio)
        self.assertIn("stock: 0.00%", before)
        self.assertIn("valued at cost", before)
        self.assertNotIn("Return:", before)

        portfolio.prices["SMALL"] = 10000
        after = portfolio_text_report(portfolio)
        self.assertIn("stock: 100.00%", after)
        self.assertNotIn("valued at cost", after)
        self.assertNotIn("Return:", after)
        priced = portfolio_text_report(make_portfolio())
        self.assertIn("Return: 25.00%", priced)
