"""Black-box tests: random testing (user story #18).

Tool: unittest, with random from the standard library and a fixed seed
(3591), so that every run makes the same inputs and a failure can be
repeated. The inputs are random portfolios, random targets (whole numbers
that add up to 100), random gaps and random smallest trades. The expected
trades of each one come from a small oracle in this file. It works from
the specification and uses whole-number arithmetic:
  the value of a type   the sum of quantity x price of its holdings (an
                        unpriced holding is worth quantity x 1.0, cash is
                        worth its quantity)
  the gap of a type     weight minus target, in percent, to 2 decimal
                        places; a type is traded when the gap is more
                        than the allowed gap
  the amount            (total x target - 100 x value) / 100, to 2 places;
                        plus is a buy and minus is a sell
The properties checked on every run: the trades match the oracle, the
sells come before the buys, a full rebalance (gap 0, no smallest trade)
sells as much as it buys, and doing the trades puts every type on its
target. Random bad inputs must each give the code that the specification
names.
"""

import random
import unittest

from investment_assistant.portfolio import (
    ASSET_TYPES, Holding, Portfolio, suggest_rebalancing)

SEED = 3591
RUNS = 300
GAPS = (0, 0, 0.5, 1, 2.5, 5, 7.25, 10, 25, 50)
SMALLEST = (0, 0, 0, 1, 10, 100, 1000)


def random_portfolio(rng):
    """Return (portfolio, {type: value}) made from random holdings."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    values = {}
    for number in range(rng.randint(1, 8)):
        asset_type = rng.choice(ASSET_TYPES)
        symbol = f"S{number}"
        quantity = rng.randint(1, 500)
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        if asset_type == "cash" or rng.random() < 0.25:
            price = 1
        else:
            price = rng.randint(1, 300)
            portfolio.prices[symbol] = price
        values[asset_type] = values.get(asset_type, 0) + quantity * price
    return portfolio, values


def random_targets(rng):
    """Return a dict of 1 to 6 types whose whole numbers add up to 100."""
    names = rng.sample(ASSET_TYPES, rng.randint(1, len(ASSET_TYPES)))
    cuts = sorted(rng.randint(0, 100) for _ in range(len(names) - 1))
    parts = [b - a for a, b in zip([0] + cuts, cuts + [100])]
    return dict(zip(names, parts))


def expected_trades(values, targets, gap, smallest):
    """The oracle: {type: (action, amount)} for the types that trade."""
    total = sum(values.values())
    wanted = {}
    for asset_type in set(values) | set(targets):
        value = values.get(asset_type, 0)
        target = targets.get(asset_type, 0)
        weight = round(value / total * 100, 2)
        if abs(round(weight - target, 2)) <= gap:
            continue
        amount = round((total * target - 100 * value) / 100, 2)
        if amount == 0 or abs(amount) < smallest:
            continue
        wanted[asset_type] = ("buy" if amount > 0 else "sell", abs(amount))
    return wanted


class RandomRebalancing(unittest.TestCase):
    """Random portfolios, targets, gaps and smallest trades."""

    def setUp(self):
        self.rng = random.Random(SEED)

    def runs(self):
        """Yield (portfolio, values, targets, gap, smallest) many times."""
        for _ in range(RUNS):
            portfolio, values = random_portfolio(self.rng)
            yield (portfolio, values, random_targets(self.rng),
                   self.rng.choice(GAPS), self.rng.choice(SMALLEST))

    def test_the_trades_match_the_oracle(self):
        for portfolio, values, targets, gap, smallest in self.runs():
            with self.subTest(values=values, targets=targets, gap=gap,
                              smallest=smallest):
                code, report = suggest_rebalancing(
                    portfolio, targets, gap, smallest)
                self.assertEqual("OK", code)
                got = {t["asset_type"]: (t["action"], t["amount"])
                       for t in report["trades"]}
                self.assertEqual(
                    expected_trades(values, targets, gap, smallest), got)
                self.assertEqual(len(got), len(report["trades"]))

    def test_the_sells_come_before_the_buys(self):
        for portfolio, _, targets, gap, smallest in self.runs():
            with self.subTest(targets=targets, gap=gap):
                _, report = suggest_rebalancing(
                    portfolio, targets, gap, smallest)
                actions = [t["action"] for t in report["trades"]]
                self.assertEqual(sorted(actions, reverse=True), actions)
                for action in ("sell", "buy"):
                    amounts = [t["amount"] for t in report["trades"]
                               if t["action"] == action]
                    self.assertEqual(sorted(amounts, reverse=True), amounts)

    def test_a_full_rebalance_sells_as_much_as_it_buys(self):
        for portfolio, _, targets, _, _ in self.runs():
            with self.subTest(targets=targets):
                _, report = suggest_rebalancing(portfolio, targets)
                self.assertAlmostEqual(
                    report["sell_total"], report["buy_total"], delta=0.05)
                self.assertAlmostEqual(0, report["net_cash"], delta=0.05)

    def test_doing_the_trades_puts_every_type_on_its_target(self):
        for portfolio, values, targets, _, _ in self.runs():
            with self.subTest(values=values, targets=targets):
                _, report = suggest_rebalancing(portfolio, targets)
                total = sum(values.values())
                after = dict(values)
                for trade in report["trades"]:
                    sign = 1 if trade["action"] == "buy" else -1
                    after[trade["asset_type"]] = (
                        after.get(trade["asset_type"], 0)
                        + sign * trade["amount"])
                for asset_type, target in targets.items():
                    self.assertAlmostEqual(
                        total * target / 100, after.get(asset_type, 0),
                        delta=0.01)
                for asset_type in set(after) - set(targets):
                    self.assertAlmostEqual(0, after[asset_type], delta=0.01)

    def test_the_report_repeats_the_inputs_and_the_total(self):
        for portfolio, values, targets, gap, smallest in self.runs():
            with self.subTest(gap=gap, smallest=smallest):
                _, report = suggest_rebalancing(
                    portfolio, targets, gap, smallest)
                self.assertEqual(float(gap), report["tolerance"])
                self.assertEqual(float(smallest), report["min_trade"])
                self.assertEqual(float(sum(values.values())),
                                 report["value"])
                self.assertEqual(not report["trades"], report["balanced"])

    def test_the_same_inputs_give_the_same_report_twice(self):
        for portfolio, _, targets, gap, smallest in self.runs():
            with self.subTest(targets=targets):
                first = suggest_rebalancing(
                    portfolio, targets, gap, smallest)
                second = suggest_rebalancing(
                    portfolio, targets, gap, smallest)
                self.assertEqual(first, second)


class RandomBadInputs(unittest.TestCase):
    """Random bad inputs give the code that the specification names."""

    def setUp(self):
        self.rng = random.Random(SEED)

    def test_a_random_bad_gap(self):
        for _ in range(RUNS):
            portfolio, _ = random_portfolio(self.rng)
            targets = random_targets(self.rng)
            gap = self.rng.choice([
                -self.rng.uniform(0.001, 1000),
                50 + self.rng.uniform(0.001, 1000),
                str(self.rng.randint(0, 50)), None, True, False, [1]])
            with self.subTest(gap=gap):
                self.assertEqual(
                    ("TOLERANCE_INVALID", None),
                    suggest_rebalancing(portfolio, targets, gap))

    def test_a_random_bad_smallest_trade(self):
        for _ in range(RUNS):
            portfolio, _ = random_portfolio(self.rng)
            targets = random_targets(self.rng)
            smallest = self.rng.choice([
                -self.rng.uniform(0.001, 1000), 10 ** 12 + 1,
                str(self.rng.randint(0, 50)), None, True, False, [1]])
            with self.subTest(smallest=smallest):
                self.assertEqual(
                    ("MIN_TRADE_INVALID", None),
                    suggest_rebalancing(portfolio, targets, 0, smallest))

    def test_random_targets_that_do_not_add_up(self):
        for _ in range(RUNS):
            portfolio, _ = random_portfolio(self.rng)
            targets = random_targets(self.rng)
            name = self.rng.choice(sorted(targets))
            targets[name] += self.rng.choice([-1, 1, 5, 20]) + 0.5
            if not 0 <= targets[name] <= 100:
                continue
            with self.subTest(targets=targets):
                self.assertEqual(
                    ("TARGETS_SUM_INVALID", None),
                    suggest_rebalancing(portfolio, targets))


if __name__ == "__main__":
    unittest.main()
