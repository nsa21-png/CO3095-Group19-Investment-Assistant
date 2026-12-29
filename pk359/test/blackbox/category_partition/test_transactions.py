"""Black-box tests: category partition.

Tool: unittest. The specification is apply_transaction.txt, written in TSL
(Test Specification Language) with three categories: Portfolio,
Transaction and Detail. The test frames in apply_transaction.tsl follow
the TSL rules: each [error] choice gets one frame of its own, and the
other choices are combined, with [property] and [if] selectors so that
every Detail choice is paired only with its own transaction type. The
frames were made with a short script. Replace apply_transaction.tsl with
the output of the TSLgenerator tool if the course tool is available; the
specification is written to be valid input for it.

Each frame is built by one entry of SETUPS: a function that returns the
portfolio and the transaction for a Detail choice, and the expected
result. The helper functions find_holding, change_cash and sell_holding
are reached through apply_transaction, and have their own tests in the
other test files.
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, apply_transaction)


def portfolio(**held):
    """Return a GBP portfolio. Values are (asset type, quantity)."""
    result = Portfolio("Main", "GIA", "GBP")
    for symbol, (asset_type, quantity) in held.items():
        cost = 1.0 if asset_type == "cash" else 10.0
        result.holdings[symbol] = Holding(symbol, asset_type, quantity, cost)
    return result


def full_portfolio():
    """Return a portfolio with 50 stocks and no cash."""
    result = Portfolio("Main", "GIA", "GBP")
    for index in range(50):
        result.holdings["S" + str(index)] = Holding(
            "S" + str(index), "stock", 1, 1.0)
    return result


def P(**held):
    """Return a function that makes a new portfolio each time it is called."""
    return lambda: portfolio(**held)


BUY = {"type": "buy", "symbol": "VUSA", "asset_type": "stock",
       "quantity": 4, "price": 12.5}

# Detail choice: (function that makes the portfolio, transaction,
# expected code, symbol that is
# returned, its expected quantity, its expected average cost).
SETUPS = {
    "buy, new stock": (P(), BUY, "OK", "VUSA", 4, 12.5),
    "buy, more of a held stock": (
        P(VUSA=("stock", 4)), BUY, "OK", "VUSA", 8, 11.25),
    "buy, cash asset": (P(), dict(
        BUY, symbol="CASH", asset_type="cash"), "USE_DEPOSIT", None, 0, 0),
    "buy, refused by add_holding": (
        P(), dict(BUY, price=0), "PRICE_INVALID", None, 0, 0),
    "sell, part of a holding": (
        P(VUSA=("etf", 10)),
        {"type": "sell", "symbol": "VUSA", "quantity": 4},
        "OK", "VUSA", 6, 10.0),
    "sell, all of a holding": (
        P(VUSA=("etf", 10)),
        {"type": "sell", "symbol": "VUSA", "quantity": 10},
        "OK", "VUSA", 0, 10.0),
    "sell, symbol not text": (
        P(VUSA=("etf", 10)),
        {"type": "sell", "symbol": 7, "quantity": 4},
        "SYMBOL_NOT_TEXT", None, 0, 0),
    "sell, symbol not held": (
        P(VUSA=("etf", 10)),
        {"type": "sell", "symbol": "AAPL", "quantity": 4},
        "NOT_HELD", None, 0, 0),
    "sell, quantity not valid": (
        P(VUSA=("etf", 10)),
        {"type": "sell", "symbol": "VUSA", "quantity": 0},
        "QUANTITY_INVALID", None, 0, 0),
    "sell, cash": (
        P(CASH=("cash", 10)),
        {"type": "sell", "symbol": "CASH", "quantity": 4},
        "USE_WITHDRAWAL", None, 0, 0),
    "sell, part of a bond": (
        P(GILT=("bond", 10)),
        {"type": "sell", "symbol": "GILT", "quantity": 2.5},
        "BOND_WHOLE_UNITS", None, 0, 0),
    "sell, more than held": (
        P(VUSA=("etf", 10)),
        {"type": "sell", "symbol": "VUSA", "quantity": 11},
        "INSUFFICIENT_QUANTITY", None, 0, 0),
    "dividend, held symbol": (
        P(VUSA=("etf", 10)),
        {"type": "dividend", "symbol": "VUSA", "amount": 6.5},
        "OK", "CASH", 6.5, 1.0),
    "dividend, symbol not held": (
        P(),
        {"type": "dividend", "symbol": "VUSA", "amount": 6.5},
        "NOT_HELD", None, 0, 0),
    "dividend, cash": (
        P(CASH=("cash", 10)),
        {"type": "dividend", "symbol": "CASH", "amount": 6.5},
        "DIVIDEND_ON_CASH", None, 0, 0),
    "dividend, amount not valid": (
        P(VUSA=("etf", 10)),
        {"type": "dividend", "symbol": "VUSA", "amount": -6.5},
        "AMOUNT_INVALID", None, 0, 0),
    "deposit, no cash held": (
        P(), {"type": "deposit", "amount": 100},
        "OK", "CASH", 100, 1.0),
    "deposit, cash held": (
        P(CASH=("cash", 50)), {"type": "deposit", "amount": 100},
        "OK", "CASH", 150, 1.0),
    "deposit, CASH held as a stock": (
        P(CASH=("stock", 50)), {"type": "deposit", "amount": 100},
        "ASSET_TYPE_CONFLICT", None, 0, 0),
    "deposit, portfolio full": (
        full_portfolio, {"type": "deposit", "amount": 100},
        "HOLDING_LIMIT", None, 0, 0),
    "deposit, amount not valid": (
        P(), {"type": "deposit", "amount": "100"},
        "AMOUNT_INVALID", None, 0, 0),
    "withdrawal, part of the cash": (
        P(CASH=("cash", 100)), {"type": "withdrawal", "amount": 40},
        "OK", "CASH", 60, 1.0),
    "withdrawal, all of the cash": (
        P(CASH=("cash", 100)), {"type": "withdrawal", "amount": 100},
        "OK", "CASH", 0, 1.0),
    "withdrawal, more than the cash": (
        P(CASH=("cash", 100)), {"type": "withdrawal", "amount": 101},
        "INSUFFICIENT_CASH", None, 0, 0),
    "withdrawal, no cash held": (
        P(), {"type": "withdrawal", "amount": 1},
        "INSUFFICIENT_CASH", None, 0, 0),
    "withdrawal, amount not valid": (
        P(CASH=("cash", 100)), {"type": "withdrawal", "amount": 0},
        "AMOUNT_INVALID", None, 0, 0),
}

# Valid frames take the first transaction of a type from these. The detail
# choice decides the rest.
TYPE_OF = {name: name.split(",")[0] for name in SETUPS}

# APPLY_TRANSACTION-BEGIN
APPLY_TRANSACTION_FRAMES = [
    (1, True, {"Portfolio": "missing"}),
    (2, True, {"Transaction": "not a dict"}),
    (3, True, {"Transaction": "type missing"}),
    (4, True, {"Transaction": "type unknown"}),
    (5, True, {"Detail": "buy, cash asset"}),
    (6, True, {"Detail": "buy, refused by add_holding"}),
    (7, True, {"Detail": "sell, symbol not text"}),
    (8, True, {"Detail": "sell, symbol not held"}),
    (9, True, {"Detail": "sell, quantity not valid"}),
    (10, True, {"Detail": "sell, cash"}),
    (11, True, {"Detail": "sell, part of a bond"}),
    (12, True, {"Detail": "sell, more than held"}),
    (13, True, {"Detail": "dividend, symbol not held"}),
    (14, True, {"Detail": "dividend, cash"}),
    (15, True, {"Detail": "dividend, amount not valid"}),
    (16, True, {"Detail": "deposit, CASH held as a stock"}),
    (17, True, {"Detail": "deposit, portfolio full"}),
    (18, True, {"Detail": "deposit, amount not valid"}),
    (19, True, {"Detail": "withdrawal, more than the cash"}),
    (20, True, {"Detail": "withdrawal, no cash held"}),
    (21, True, {"Detail": "withdrawal, amount not valid"}),
    (22, False,
     {"Portfolio": "present", "Transaction": "buy",
      "Detail": "buy, new stock"}),
    (23, False,
     {"Portfolio": "present", "Transaction": "buy",
      "Detail": "buy, more of a held stock"}),
    (24, False,
     {"Portfolio": "present", "Transaction": "sell",
      "Detail": "sell, part of a holding"}),
    (25, False,
     {"Portfolio": "present", "Transaction": "sell",
      "Detail": "sell, all of a holding"}),
    (26, False,
     {"Portfolio": "present", "Transaction": "dividend",
      "Detail": "dividend, held symbol"}),
    (27, False,
     {"Portfolio": "present", "Transaction": "deposit",
      "Detail": "deposit, no cash held"}),
    (28, False,
     {"Portfolio": "present", "Transaction": "deposit",
      "Detail": "deposit, cash held"}),
    (29, False,
     {"Portfolio": "present", "Transaction": "withdrawal",
      "Detail": "withdrawal, part of the cash"}),
    (30, False,
     {"Portfolio": "present", "Transaction": "withdrawal",
      "Detail": "withdrawal, all of the cash"}),
]
# APPLY_TRANSACTION-END


def snapshot(target):
    """Return the holdings as plain tuples, to compare before and after."""
    return {
        symbol: (h.asset_type, h.quantity, h.average_cost)
        for symbol, h in target.holdings.items()}


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the frames."""

    def run_detail(self, detail, kind):
        """Run the setup for a Detail choice and check the result."""
        make, transaction, code, symbol, quantity, cost = SETUPS[detail]
        target = make()
        self.assertEqual(kind, TYPE_OF[detail])
        before = snapshot(target)
        result_code, holding = apply_transaction(target, transaction)
        self.assertEqual(code, result_code)
        if code == "OK":
            self.assertEqual(symbol, holding.symbol)
            self.assertAlmostEqual(quantity, holding.quantity)
            self.assertAlmostEqual(cost, holding.average_cost)
        else:
            self.assertIsNone(holding)
            self.assertEqual(before, snapshot(target))

    def test_frames(self):
        """Every frame of the .tsl file, one sub-test each."""
        for number, error, choices in APPLY_TRANSACTION_FRAMES:
            with self.subTest(frame=number):
                if choices.get("Portfolio") == "missing":
                    self.assertEqual(
                        ("NO_PORTFOLIO", None),
                        apply_transaction(None, dict(BUY)))
                elif choices.get("Transaction") == "not a dict":
                    self.assertEqual(
                        ("TRANSACTION_INVALID", None),
                        apply_transaction(portfolio(), "buy"))
                elif choices.get("Transaction") == "type missing":
                    self.assertEqual(
                        ("TYPE_INVALID", None),
                        apply_transaction(portfolio(), {"amount": 5}))
                elif choices.get("Transaction") == "type unknown":
                    self.assertEqual(
                        ("TYPE_INVALID", None),
                        apply_transaction(portfolio(), {"type": "gift"}))
                else:
                    detail = choices["Detail"]
                    self.run_detail(detail, choices.get(
                        "Transaction", TYPE_OF[detail]))

    def test_every_detail_choice_has_a_frame(self):
        """The frames cover every Detail choice of the specification."""
        used = {c["Detail"] for _, _, c in APPLY_TRANSACTION_FRAMES
                if "Detail" in c}
        self.assertEqual(set(SETUPS), used)

    def test_frame_counts(self):
        """21 error frames and 9 valid frames, 30 in all."""
        errors = [n for n, e, _ in APPLY_TRANSACTION_FRAMES if e]
        self.assertEqual(21, len(errors))
        self.assertEqual(30, len(APPLY_TRANSACTION_FRAMES))


if __name__ == "__main__":
    unittest.main()
