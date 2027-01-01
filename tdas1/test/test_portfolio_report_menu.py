# Testing technique: Menu integration testing. Tool: unittest.

import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from investment_assistant.portfolio import Portfolio
from investment_assistant.portfolio_menu import PORTFOLIO_MENU, PortfolioMenu
from tdas1.test.test_product_menu import session


class TestPortfolioReportMenu(unittest.TestCase):

    def setUp(self):
        self.menu = PortfolioMenu()
        self.portfolio = Portfolio("Test", "GIA", "GBP")

    def test_menu_option_registered(self):
        with patch("investment_assistant.portfolio_menu.menu.run_menu") as run:
            self.menu.open()

        options = run.call_args.args[1]

        self.assertEqual(options[11], (
            "Diversification score", self.menu.diversification
        ))
        self.assertEqual(options[12], (
            "Portfolio text report", self.menu.text_report
        ))

    def test_score_then_report_for_the_same_portfolio(self):
        with patch.object(PORTFOLIO_MENU, "portfolios", {}):
            output = session("6", "1", "Demo", "GIA", "GBP", "21",
                             "6", "Demo", "deposit", "125",
                             "12", "Demo", "13", "Demo", "", "0", "0")
        self.assertIn("12. Diversification score", output)
        self.assertIn("13. Portfolio text report", output)
        score, report = output.split("PORTFOLIO REPORT")
        self.assertIn("Diversification score for Demo", score)
        self.assertIn("Portfolio: Demo", report)
        self.assertIn("Total value: 125.00", report)

    def test_display_without_export(self):
        with patch.object(
            self.menu, "choose", return_value=self.portfolio
        ), patch("builtins.input", return_value=""), patch(
            "sys.stdout", new_callable=io.StringIO
        ) as output:
            self.menu.text_report()

        self.assertIn("PORTFOLIO REPORT", output.getvalue())

    def test_export_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.txt"

            with patch.object(
                self.menu, "choose", return_value=self.portfolio
            ), patch("builtins.input", return_value=str(path)), patch(
                "sys.stdout", new_callable=io.StringIO
            ):
                self.menu.text_report()

            self.assertTrue(path.exists())
            self.assertIn("PORTFOLIO REPORT", path.read_text())

    def test_invalid_export(self):
        with patch.object(
            self.menu, "choose", return_value=self.portfolio
        ), patch("builtins.input", return_value="report.csv"), patch(
            "sys.stdout", new_callable=io.StringIO
        ) as output:
            self.menu.text_report()

        self.assertIn("Report file must end in .txt.", output.getvalue())
