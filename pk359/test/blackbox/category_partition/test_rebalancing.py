"""Black-box tests: category partition (user story #18).

Tool: unittest. The specification is suggest_rebalancing.txt, written in
TSL (Test Specification Language). The test frames in suggest_rebalancing.tsl
follow the TSL rules: each [error] choice gets one frame of its own, and
the other choices are combined. The frames were made with a short script.
Replace the .tsl file with the output of the TSLgenerator tool if the
course tool is available; the specification is written to be valid input
for it.

Each test runs every frame as a sub-test. The expected results come from a
small oracle in this file, written from the specification and not from the
code (it uses whole-number arithmetic):
  suggest_rebalancing  42 frames: 10 errors and 32 valid
"""

import unittest

from investment_assistant.portfolio import (
    MAX_AMOUNT, Holding, Portfolio, suggest_rebalancing)


# SUGGEST_REBALANCING-BEGIN
SUGGEST_REBALANCING_FRAMES = [
    (1, True, {"Portfolio": "missing"}),
    (2, True, {"Portfolio": "no holdings"}),
    (3, True, {"Portfolio": "worth nothing"}),
    (4, True, {"Targets": "not valid"}),
    (5, True, {"Allowed gap": "not a number"}),
    (6, True, {"Allowed gap": "below 0"}),
    (7, True, {"Allowed gap": "above 50"}),
    (8, True, {"Smallest trade": "not a number"}),
    (9, True, {"Smallest trade": "below 0"}),
    (10, True, {"Smallest trade": "above the limit"}),
    (11, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "0", "Weights against targets": "equal"}),
    (12, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "0",
      "Weights against targets": "one over and one under"}),
    (13, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "0",
      "Weights against targets": "a held type has no target"}),
    (14, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "0",
      "Weights against targets": "a target for a type not held"}),
    (15, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "100", "Weights against targets": "equal"}),
    (16, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "100",
      "Weights against targets": "one over and one under"}),
    (17, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "100",
      "Weights against targets": "a held type has no target"}),
    (18, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "100",
      "Weights against targets": "a target for a type not held"}),
    (19, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "0", "Weights against targets": "equal"}),
    (20, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "0",
      "Weights against targets": "one over and one under"}),
    (21, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "0",
      "Weights against targets": "a held type has no target"}),
    (22, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "0",
      "Weights against targets": "a target for a type not held"}),
    (23, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "100", "Weights against targets": "equal"}),
    (24, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "100",
      "Weights against targets": "one over and one under"}),
    (25, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "100",
      "Weights against targets": "a held type has no target"}),
    (26, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "100",
      "Weights against targets": "a target for a type not held"}),
    (27, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "0", "Weights against targets": "equal"}),
    (28, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "0",
      "Weights against targets": "one over and one under"}),
    (29, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "0",
      "Weights against targets": "a held type has no target"}),
    (30, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "0",
      "Weights against targets": "a target for a type not held"}),
    (31, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "100", "Weights against targets": "equal"}),
    (32, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "100",
      "Weights against targets": "one over and one under"}),
    (33, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "100",
      "Weights against targets": "a held type has no target"}),
    (34, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Smallest trade": "100",
      "Weights against targets": "a target for a type not held"}),
    (35, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "0", "Weights against targets": "equal"}),
    (36, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "0",
      "Weights against targets": "one over and one under"}),
    (37, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "0",
      "Weights against targets": "a held type has no target"}),
    (38, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "0",
      "Weights against targets": "a target for a type not held"}),
    (39, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "100", "Weights against targets": "equal"}),
    (40, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "100",
      "Weights against targets": "one over and one under"}),
    (41, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "100",
      "Weights against targets": "a held type has no target"}),
    (42, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Smallest trade": "100",
      "Weights against targets": "a target for a type not held"}),
]
# SUGGEST_REBALANCING-END

HELD = {
    "one type held": [("E", "etf", 10, 100)],
    "three types held": [("E", "etf", 5, 100), ("B", "bond", 3, 100),
                         ("C", "cash", 200, 1)],
}
TARGETS = {
    ("one type held", "equal"): {"etf": 100},
    ("one type held", "one over and one under"): {"etf": 70, "cash": 30},
    ("one type held", "a held type has no target"): {"cash": 100},
    ("one type held", "a target for a type not held"):
        {"etf": 60, "bond": 40},
    ("three types held", "equal"): {"etf": 50, "bond": 30, "cash": 20},
    ("three types held", "one over and one under"):
        {"etf": 40, "bond": 30, "cash": 30},
    ("three types held", "a held type has no target"):
        {"etf": 70, "bond": 30},
    ("three types held", "a target for a type not held"):
        {"etf": 40, "bond": 30, "cash": 20, "stock": 10},
}
GAPS = {"0": 0, "5": 5}
SMALLEST = {"0": 0, "100": 100}
BAD_GAPS = {"not a number": "5", "below 0": -1, "above 50": 51}
BAD_SMALLEST = {"not a number": "5", "below 0": -1,
                "above the limit": MAX_AMOUNT + 1}


def portfolio_from(rows):
    """Return a portfolio with the rows (symbol, type, quantity, price)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, asset_type, quantity, price in rows:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        portfolio.prices[symbol] = price
    return portfolio


def oracle_trades(rows, targets, gap, smallest):
    """Return the expected trades as [(action, type, amount)]."""
    values = {}
    for _, asset_type, quantity, price in rows:
        values[asset_type] = values.get(asset_type, 0) + quantity * price
    total = sum(values.values())
    trades = []
    for name in sorted(set(values) | set(targets)):
        value = values.get(name, 0)
        target = targets.get(name, 0)
        weight = round(value / total * 100, 2)
        if abs(round(weight - target, 2)) <= gap:
            continue
        amount = (total * target - 100 * value) / 100
        if amount == 0 or abs(amount) < smallest:
            continue
        trades.append(("buy" if amount > 0 else "sell", name, abs(amount)))
    sells = sorted((t for t in trades if t[0] == "sell"),
                   key=lambda t: (-t[2], t[1]))
    buys = sorted((t for t in trades if t[0] == "buy"),
                  key=lambda t: (-t[2], t[1]))
    return sells + buys


def frame_call(choices):
    """Return (arguments, expected code, expected trades) for a frame."""
    three = portfolio_from(HELD["three types held"])
    on_target = {"etf": 50, "bond": 30, "cash": 20}
    if choices.get("Portfolio") == "missing":
        return (None, on_target, 0, 0), "NO_PORTFOLIO", None
    if choices.get("Portfolio") == "no holdings":
        return (portfolio_from([]), on_target, 0, 0), "EMPTY_PORTFOLIO", None
    if choices.get("Portfolio") == "worth nothing":
        empty = portfolio_from([("A", "etf", 0, 10)])
        return (empty, {"etf": 100}, 0, 0), "ZERO_VALUE", None
    if "Portfolio" not in choices and choices.get("Targets") == "not valid":
        return (three, "etf=100", 0, 0), "TARGETS_INVALID", None
    if "Allowed gap" in choices and "Portfolio" not in choices:
        return ((three, on_target, BAD_GAPS[choices["Allowed gap"]], 0),
                "TOLERANCE_INVALID", None)
    if "Smallest trade" in choices and "Portfolio" not in choices:
        return ((three, on_target, 0,
                 BAD_SMALLEST[choices["Smallest trade"]]),
                "MIN_TRADE_INVALID", None)
    kind = choices["Portfolio"]
    rows = HELD[kind]
    targets = TARGETS[(kind, choices["Weights against targets"])]
    gap = GAPS[choices["Allowed gap"]]
    smallest = SMALLEST[choices["Smallest trade"]]
    return ((portfolio_from(rows), targets, gap, smallest), "OK",
            oracle_trades(rows, targets, gap, smallest))


class TestCategoryPartition(unittest.TestCase):
    """Runs every frame of the specification."""

    def test_suggest_rebalancing_frames(self):
        for number, error, choices in SUGGEST_REBALANCING_FRAMES:
            with self.subTest(frame=number):
                arguments, code, trades = frame_call(choices)
                got_code, report = suggest_rebalancing(*arguments)
                self.assertEqual(code, got_code)
                if code != "OK":
                    self.assertIsNone(report)
                else:
                    got = [(t["action"], t["asset_type"], t["amount"])
                           for t in report["trades"]]
                    self.assertEqual(trades, got)
                    self.assertEqual(not trades, report["balanced"])
                self.assertEqual(
                    error, "Weights against targets" not in choices)

    def test_every_frame_is_run_once(self):
        self.assertEqual(42, len(SUGGEST_REBALANCING_FRAMES))
        self.assertEqual(
            list(range(1, 43)),
            [number for number, _, _ in SUGGEST_REBALANCING_FRAMES])
        self.assertEqual(
            10, sum(1 for _, error, _ in SUGGEST_REBALANCING_FRAMES
                    if error))

    def test_the_frames_reach_every_kind_of_result(self):
        kinds = set()
        for _, _, choices in SUGGEST_REBALANCING_FRAMES:
            _, code, trades = frame_call(choices)
            if code == "OK":
                kinds.add("trades" if trades else "balanced")
            else:
                kinds.add(code)
        self.assertEqual(
            {"NO_PORTFOLIO", "EMPTY_PORTFOLIO", "ZERO_VALUE",
             "TARGETS_INVALID", "TOLERANCE_INVALID", "MIN_TRADE_INVALID",
             "trades", "balanced"}, kinds)


if __name__ == "__main__":
    unittest.main()
