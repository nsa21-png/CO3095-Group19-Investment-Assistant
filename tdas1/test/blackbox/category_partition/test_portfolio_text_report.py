# Testing technique: Category partition. Tools: TSLgenerator and unittest.

import tempfile
import unittest
from itertools import product
from pathlib import Path

from investment_assistant.portfolio import Holding
from investment_assistant.products import portfolio_text_report
from tdas1.test.report_fixtures import make_portfolio, small_position


class TestPortfolioTextReport(unittest.TestCase):
    def test_generated_frames(self):
        source = Path(__file__).with_name("portfolio_text_report.tsl")
        frames = source.read_text(encoding="utf-8").split("Test Case ")[1:]
        mixed = make_portfolio()
        mixed.holdings["B"] = Holding("B", "bond", 2, 100)
        portfolios = {
            "Invalid": (None, None),
            "Empty": (make_portfolio(0), "No holdings yet."),
            "Priced": (make_portfolio(), "Total value: 250.00"),
            "Unpriced": (make_portfolio(priced=False), "valued at cost"),
            "Zero value": (small_position(), "stock: 0.00%"),
            "Mixed holdings": (mixed, "bond: 44.44%"),
            "Two priced holdings": (make_portfolio(2), "Total value: 500.00"),
        }
        seen = set()
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            existing = base / "old.txt"
            existing.write_text("Original", encoding="utf-8")
            destinations = {
                "No export": (None, None),
                "Valid text file": (str(base / "new.txt"), None),
                "Non-string path": (42, "must be text"),
                "Blank path": ("", "cannot be empty"),
                "Invalid extension": (str(base / "bad.csv"), "must end in"),
                "Existing file": (str(existing), "already exists"),
                "Missing directory": (str(base / "x" / "a.txt"), "could not"),
            }
            for number, frame in enumerate(frames, 1):
                fields = dict(line.split(":", 1) for line in frame.splitlines()
                              if ":" in line)
                fields = {k.strip(): v.strip() for k, v in fields.items()}
                state = fields["Portfolio state"]
                destination = fields["Export destination"]
                portfolio, marker = portfolios[state]
                path, error = destinations[destination]
                with self.subTest(frame=number, state=state, dest=destination):
                    self.assertNotIn((state, destination), seen)
                    seen.add((state, destination))
                    if portfolio is None:
                        error = "valid portfolio"
                    if error:
                        with self.assertRaisesRegex(ValueError, error):
                            portfolio_text_report(portfolio, path)
                    else:
                        report = portfolio_text_report(portfolio, path)
                        self.assertIn(marker, report)
                        if path:
                            saved = Path(path).read_text(encoding="utf-8")
                            self.assertEqual(saved, report)
                            Path(path).unlink()
                    self.assertEqual(existing.read_text(encoding="utf-8"),
                                     "Original")
                    self.assertEqual(list(base.iterdir()), [existing])
        self.assertEqual(seen, set(product(portfolios, destinations)))
