# Testing technique: Menu integration testing

import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from investment_assistant.portfolio import Portfolio
from investment_assistant.portfolio_menu import PortfolioMenu


class TestPortfolioReportMenu(unittest.TestCase):

    def setUp(self):
        self.menu = PortfolioMenu()
        self.portfolio = Portfolio("Test", "GIA", "GBP")

    def test_menu_option_registered(self):
        with patch("investment_assistant.portfolio_menu.menu.run_menu") as run:
            self.menu.open()

        options = run.call_args.args[1]

        self.assertIn(
            ("Portfolio text report", self.menu.text_report), options
        )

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
