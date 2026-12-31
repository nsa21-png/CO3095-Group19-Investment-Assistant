"""Replay DAVID-09 execution witnesses."""

import json
import tempfile
from pathlib import Path

from tdas1.path_checks import _traced
from investment_assistant.portfolio import Portfolio, Holding
from investment_assistant.products import portfolio_text_report


def load_rows():
    root = Path(__file__).parent / "test" / "whitebox"
    path = root / "symbolic_execution" / "portfolio_text_report.json"
    return json.loads(path.read_text(encoding="utf-8"))


def execute(kind, destination, instrument=True):
    portfolio = Portfolio("Test", "GIA", "GBP")

    if kind == "invalid":
        portfolio = None
    elif kind != "empty":
        quantity = 0.0001 if kind == "zero" else 2
        cost = 0.0001 if kind == "zero" else 100
        portfolio.holdings["A"] = Holding("A", "stock", quantity, cost)

        if kind in ("priced", "mixed", "two"):
            portfolio.prices["A"] = 125

        if kind == "mixed":
            portfolio.holdings["B"] = Holding("B", "bond", 2, 100)

        if kind == "two":
            portfolio.holdings["B"] = Holding("B", "stock", 2, 100)
            portfolio.prices["B"] = 125

    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)

        paths = {
            "none": None,
            "valid": str(base / "report.txt"),
            "number": 42,
            "blank": "",
            "extension": str(base / "report.csv"),
            "existing": str(base / "existing.txt"),
            "missing": str(base / "missing" / "report.txt"),
        }

        existing = base / "existing.txt"
        existing.write_text("Original")

        events = []

        if instrument:
            function = _traced(portfolio_text_report, events)
        else:
            function = portfolio_text_report

        try:
            result = function(portfolio, paths[destination])
            outcome = ["success", result]

            if destination == "valid":
                assert (base / "report.txt").read_text() == result

        except ValueError as error:
            outcome = ["ValueError", str(error)]

        assert existing.read_text() == "Original"

        return events, outcome
