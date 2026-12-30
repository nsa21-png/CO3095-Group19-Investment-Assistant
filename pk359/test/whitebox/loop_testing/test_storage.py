"""White-box tests: loop testing.

Tool: unittest. Four loops in the story #12 functions are tested:

  L1  portfolio_to_dict      one entry for each holding (limit 50, set when
                             holdings are added with add_holding)
  L2  portfolio_from_dict    one pass for each stored holding (limit 50)
  L3  parse_portfolio_json   one pass for each stored portfolio (limit 10)
  L4  save_portfolios        one pass for each portfolio (limit 10)

For each loop the tests use the standard counts: skip the loop (0 passes),
one pass, two passes, a typical number, one below the limit, the limit, and
one above the limit (which is refused before the loop starts, where the
function has a check). They also stop the loop early with an error on the
first, a middle and the last pass, and check that nothing after the error
ran. Loops L2 and L3 are nested when a file is parsed, so the largest case,
10 portfolios of 50 holdings each (500 holdings), is also run.

portfolio_to_dict does not refuse more than 50 holdings itself. The limit
belongs to add_holding, so there is no "limit plus one" test for L1.
"""

import json
import os
import tempfile
import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, load_portfolios, parse_portfolio_json,
    portfolio_from_dict, portfolio_to_dict, save_portfolios)

PASSES = [0, 1, 2, 5, 9]


def raw_holding(i=0, **changes):
    """Return a valid stored holding whose symbol is S<i>."""
    raw = {"symbol": "S" + str(i), "asset_type": "etf", "quantity": 2,
           "average_cost": 3.5}
    raw.update(changes)
    return raw


def raw_entry(name="Main", count=1, **changes):
    """Return a valid stored portfolio with count holdings."""
    raw = {"name": name, "account_type": "ISA", "base_currency": "GBP",
           "holdings": [raw_holding(i) for i in range(count)]}
    raw.update(changes)
    return raw


def raw_text(entries):
    """Return the text of a saved file holding these entries."""
    return json.dumps({"version": 1, "portfolios": entries})


def make_portfolio(name="Main", count=1):
    """Return a GBP portfolio with count holdings named S0, S1, ..."""
    portfolio = Portfolio(name, "ISA", "GBP")
    for i in range(count):
        symbol = "S" + str(i)
        portfolio.holdings[symbol] = Holding(symbol, "stock", 1, 2.0)
    return portfolio


class TestLoopInPortfolioToDict(unittest.TestCase):
    """L1: the list of holdings."""

    def test_pass_counts(self):
        """0, 1, 2, 5, 49 and 50 holdings give a list of that length."""
        for count in PASSES + [49, 50]:
            with self.subTest(count=count):
                result = portfolio_to_dict(make_portfolio(count=count))
                self.assertEqual(
                    ["S" + str(i) for i in range(count)],
                    [h["symbol"] for h in result["holdings"]])

    def test_each_pass_copies_all_four_fields(self):
        """The last pass is as complete as the first."""
        portfolio = make_portfolio(count=3)
        portfolio.holdings["S2"] = Holding("S2", "bond", 7, 9.5)
        last = portfolio_to_dict(portfolio)["holdings"][-1]
        self.assertEqual(
            {"symbol": "S2", "asset_type": "bond", "quantity": 7,
             "average_cost": 9.5}, last)


class TestLoopInPortfolioFromDict(unittest.TestCase):
    """L2: the stored holdings."""

    def test_pass_counts(self):
        """0, 1, 2, 5, 9, 49 and 50 holdings are all built."""
        for count in PASSES + [49, 50]:
            with self.subTest(count=count):
                code, portfolio = portfolio_from_dict(
                    raw_entry(count=count))
                self.assertEqual("OK", code)
                self.assertEqual(
                    ["S" + str(i) for i in range(count)],
                    list(portfolio.holdings))

    def test_one_above_the_limit_is_refused_before_the_loop(self):
        """51 holdings give HOLDING_LIMIT and nothing is built."""
        self.assertEqual(
            ("HOLDING_LIMIT", None),
            portfolio_from_dict(raw_entry(count=51)))

    def test_bad_holding_on_the_first_middle_and_last_pass(self):
        """The loop stops at the bad holding and gives its code."""
        for bad in (0, 25, 49):
            holdings = [raw_holding(i) for i in range(50)]
            holdings[bad] = raw_holding(bad, quantity=0)
            with self.subTest(bad=bad):
                self.assertEqual(
                    ("QUANTITY_INVALID", None),
                    portfolio_from_dict(raw_entry(holdings=holdings)))

    def test_first_bad_holding_wins(self):
        """With two bad holdings the code is the first one's."""
        holdings = [raw_holding(0), raw_holding(1, quantity=0),
                    raw_holding(2, average_cost=0)]
        self.assertEqual(
            ("QUANTITY_INVALID", None),
            portfolio_from_dict(raw_entry(holdings=holdings)))

    def test_repeat_on_the_second_and_the_last_pass(self):
        """A repeated symbol is found whenever it comes."""
        for repeat in (1, 49):
            holdings = [raw_holding(i) for i in range(50)]
            holdings[repeat] = raw_holding(0)
            with self.subTest(repeat=repeat):
                self.assertEqual(
                    ("DUPLICATE_SYMBOL", None),
                    portfolio_from_dict(raw_entry(holdings=holdings)))


class TestLoopInParse(unittest.TestCase):
    """L3: the stored portfolios."""

    def entries(self, count):
        """Return count valid entries named P0, P1, ..."""
        return [raw_entry("P" + str(i)) for i in range(count)]

    def test_pass_counts(self):
        """0, 1, 2, 5, 9 and 10 entries are all built, in order."""
        for count in PASSES + [10]:
            with self.subTest(count=count):
                code, portfolios = parse_portfolio_json(
                    raw_text(self.entries(count)))
                self.assertEqual("OK", code)
                self.assertEqual(
                    ["P" + str(i) for i in range(count)],
                    list(portfolios))

    def test_one_above_the_limit_is_refused_before_the_loop(self):
        """11 entries give TOO_MANY_PORTFOLIOS and nothing is built."""
        self.assertEqual(
            ("TOO_MANY_PORTFOLIOS", {}),
            parse_portfolio_json(raw_text(self.entries(11))))

    def test_bad_entry_on_the_first_middle_and_last_pass(self):
        """The loop stops at the bad entry and its number is in the code."""
        for bad in (0, 4, 9):
            entries = self.entries(10)
            entries[bad]["base_currency"] = "JPY"
            with self.subTest(bad=bad):
                self.assertEqual(
                    ("CURRENCY_UNSUPPORTED:" + str(bad), {}),
                    parse_portfolio_json(raw_text(entries)))

    def test_repeated_name_on_the_second_and_last_pass(self):
        """A repeated name (in other letters) is found whenever it comes."""
        for repeat in (1, 9):
            entries = self.entries(10)
            entries[repeat]["name"] = "p0"
            with self.subTest(repeat=repeat):
                self.assertEqual(
                    ("DUPLICATE_NAME:" + str(repeat), {}),
                    parse_portfolio_json(raw_text(entries)))

    def test_nested_loops_at_their_limits(self):
        """10 portfolios with 50 holdings each: 500 holdings in all."""
        entries = [raw_entry("P" + str(i), count=50) for i in range(10)]
        code, portfolios = parse_portfolio_json(raw_text(entries))
        self.assertEqual("OK", code)
        self.assertEqual(
            [50] * 10, [len(p.holdings) for p in portfolios.values()])

    def test_nested_loops_stop_on_the_last_holding_of_the_last_entry(self):
        """A bad holding at the very end is still found."""
        entries = [raw_entry("P" + str(i), count=50) for i in range(10)]
        entries[9]["holdings"][49]["quantity"] = -1
        self.assertEqual(
            ("QUANTITY_INVALID:9", {}),
            parse_portfolio_json(raw_text(entries)))


class TestLoopInSave(unittest.TestCase):
    """L4: the portfolios being saved."""

    def setUp(self):
        """Make a new empty folder for each test."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "saved.json")

    def portfolios(self, count, holdings=1):
        """Return count portfolios named P0, P1, ..."""
        return {"P" + str(i): make_portfolio("P" + str(i), holdings)
                for i in range(count)}

    def test_pass_counts(self):
        """0, 1, 2, 5, 9 and 10 portfolios are all written, in order."""
        for count in PASSES + [10]:
            with self.subTest(count=count):
                self.assertEqual(
                    "OK", save_portfolios(self.portfolios(count), self.path))
                with open(self.path, encoding="utf-8") as handle:
                    saved = json.load(handle)["portfolios"]
                self.assertEqual(
                    ["P" + str(i) for i in range(count)],
                    [p["name"] for p in saved])

    def test_one_above_the_limit_is_refused_before_the_loop(self):
        """11 portfolios give TOO_MANY_PORTFOLIOS and no file."""
        self.assertEqual(
            "TOO_MANY_PORTFOLIOS",
            save_portfolios(self.portfolios(11), self.path))
        self.assertFalse(os.path.exists(self.path))

    def test_bad_value_on_the_first_middle_and_last_pass(self):
        """The loop stops at the bad value and no file is written."""
        for bad in (0, 5, 9):
            portfolios = self.portfolios(10)
            portfolios["P" + str(bad)] = "not a portfolio"
            with self.subTest(bad=bad):
                self.assertEqual(
                    "PORTFOLIO_INVALID",
                    save_portfolios(portfolios, self.path))
                self.assertFalse(os.path.exists(self.path))

    def test_wrong_key_on_the_first_middle_and_last_pass(self):
        """A key that is not the name is found whenever it comes."""
        for bad in (0, 5, 9):
            portfolios = self.portfolios(10)
            portfolios["P" + str(bad)] = make_portfolio("Other")
            with self.subTest(bad=bad):
                self.assertEqual(
                    "NAME_MISMATCH", save_portfolios(portfolios, self.path))
                self.assertFalse(os.path.exists(self.path))

    def test_nested_loops_at_their_limits_survive_a_round_trip(self):
        """10 portfolios of 50 holdings are saved and loaded back."""
        portfolios = self.portfolios(10, holdings=50)
        self.assertEqual("OK", save_portfolios(portfolios, self.path))
        self.assertEqual(("OK", portfolios), load_portfolios(self.path))


if __name__ == "__main__":
    unittest.main()
