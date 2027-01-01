"""Black-box tests: random testing (user story #17).

Tool: unittest, with random from the standard library and a fixed seed
(3591), so that every run makes the same inputs and a failure can be
repeated. The inputs are random portfolios, random targets and random
gaps. The expected result of each one comes from a small oracle in this
file, which works from the specification:
  the value of a type   the sum of quantity x price of its holdings (an
                        unpriced holding is worth quantity x 1.0, cash is
                        worth its quantity)
  the weight            the value divided by the total, in percent, to
                        2 decimal places
  the difference        the weight minus the target, to 2 decimal places
  the status            over, under or ok against the allowed gap
Random text is made from random targets and must be read back unchanged.
Random bad inputs must each give the code that the specification names.
"""

import random
import unittest

from investment_assistant.portfolio import (
    ASSET_TYPES, Holding, Portfolio, check_targets, detect_imbalance,
    parse_targets_text)

SEED = 3591
RUNS = 300
GAPS = (0, 0.5, 1, 2.5, 5, 7.25, 10, 25, 50)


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


def expected_rows(values, targets, gap):
    """The oracle: {type: (weight, target, difference, status)}."""
    total = sum(values.values())
    out = {}
    for name in set(values) | set(targets):
        weight = round(values.get(name, 0) / total * 100, 2)
        target = float(targets.get(name, 0))
        difference = round(weight - target, 2)
        if difference > gap:
            status = "over"
        elif difference < -gap:
            status = "under"
        else:
            status = "ok"
        out[name] = (weight, target, difference, status)
    return out


class RandomDetectImbalance(unittest.TestCase):
    """detect_imbalance on random portfolios and targets."""

    def test_the_rows_match_the_oracle(self):
        rng = random.Random(SEED)
        for run in range(RUNS):
            portfolio, values = random_portfolio(rng)
            targets = random_targets(rng)
            gap = rng.choice(GAPS)
            with self.subTest(run=run, targets=targets, gap=gap):
                code, report = detect_imbalance(portfolio, targets, gap)
                self.assertEqual("OK", code)
                got = {row["asset_type"]: (row["weight"], row["target"],
                                           row["difference"], row["status"])
                       for row in report["rows"]}
                self.assertEqual(expected_rows(values, targets, gap), got)

    def test_the_summary_matches_the_rows(self):
        rng = random.Random(SEED + 1)
        for run in range(RUNS):
            portfolio, values = random_portfolio(rng)
            targets = random_targets(rng)
            gap = rng.choice(GAPS)
            with self.subTest(run=run):
                code, report = detect_imbalance(portfolio, targets, gap)
                expected = expected_rows(values, targets, gap)
                off = sorted(name for name, row in expected.items()
                             if row[3] != "ok")
                self.assertEqual(off, report["off_target"])
                self.assertEqual(bool(off), report["imbalanced"])
                self.assertEqual(float(sum(values.values())),
                                 report["value"])
                widest = max(abs(row[2]) for row in expected.values())
                self.assertEqual(widest, report["largest_gap"])
                self.assertEqual(widest, abs(report["rows"][0]["difference"]))
                self.assertEqual(gap, report["tolerance"])

    def test_the_rows_are_sorted_by_the_size_of_the_gap(self):
        rng = random.Random(SEED + 2)
        for run in range(RUNS):
            portfolio, values = random_portfolio(rng)
            targets = random_targets(rng)
            with self.subTest(run=run):
                report = detect_imbalance(portfolio, targets)[1]
                keys = [(-abs(row["difference"]), row["asset_type"])
                        for row in report["rows"]]
                self.assertEqual(sorted(keys), keys)

    def test_the_weights_add_up_to_about_100(self):
        rng = random.Random(SEED + 3)
        for run in range(RUNS):
            portfolio, values = random_portfolio(rng)
            targets = random_targets(rng)
            with self.subTest(run=run):
                report = detect_imbalance(portfolio, targets)[1]
                total = sum(row["weight"] for row in report["rows"])
                self.assertAlmostEqual(100.0, total, delta=0.01 * 8)

    def test_a_gap_of_50_is_never_imbalanced_by_more_than_50(self):
        rng = random.Random(SEED + 4)
        for run in range(RUNS):
            portfolio, values = random_portfolio(rng)
            targets = random_targets(rng)
            with self.subTest(run=run):
                report = detect_imbalance(portfolio, targets, 50)[1]
                for row in report["rows"]:
                    self.assertEqual(
                        abs(row["difference"]) > 50,
                        row["status"] != "ok")

    def test_targets_equal_to_the_weights_are_in_balance(self):
        rng = random.Random(SEED + 5)
        done = 0
        for run in range(RUNS * 3):
            portfolio, values = random_portfolio(rng)
            total = sum(values.values())
            targets = {name: value / total * 100
                       for name, value in values.items()}
            if check_targets(targets)[0] != "OK":
                continue
            done += 1
            with self.subTest(run=run):
                report = detect_imbalance(portfolio, targets, 0.01)[1]
                self.assertFalse(report["imbalanced"])
        self.assertGreater(done, 100)


class RandomBadInputs(unittest.TestCase):
    """Random inputs that the specification refuses."""

    def test_random_bad_targets_give_the_right_code(self):
        rng = random.Random(SEED + 6)
        portfolio, values = random_portfolio(rng)
        for run in range(RUNS):
            name = rng.choice(ASSET_TYPES)
            kind = rng.choice(["type", "value", "sum", "dup", "none"])
            if kind == "type":
                targets = {"".join(rng.choices("xyz", k=rng.randint(1, 5))):
                           100}
                code = "TARGET_TYPE_INVALID"
            elif kind == "value":
                targets = {name: rng.choice(
                    [-1, 100.5, 1000, "100", None, True, [100]])}
                code = "TARGET_VALUE_INVALID"
            elif kind == "sum":
                targets = {name: rng.choice([0, 1, 20, 49.9, 99.5, 99.9])}
                code = "TARGETS_SUM_INVALID"
            elif kind == "dup":
                targets = {name: 50, name.upper(): 50}
                code = "TARGETS_DUPLICATE"
            else:
                targets = rng.choice([None, {}, [], "stock=100", 5])
                code = "TARGETS_INVALID"
            with self.subTest(run=run, targets=targets):
                self.assertEqual((code, None), check_targets(targets))
                self.assertEqual(
                    (code, None), detect_imbalance(portfolio, targets))

    def test_random_bad_gaps_give_tolerance_invalid(self):
        rng = random.Random(SEED + 7)
        portfolio, values = random_portfolio(rng)
        for run in range(RUNS):
            gap = rng.choice([
                -rng.uniform(0.001, 100), 50 + rng.uniform(0.001, 100),
                str(rng.randint(0, 50)), None, True, False, [5]])
            with self.subTest(run=run, gap=gap):
                self.assertEqual(
                    ("TOLERANCE_INVALID", None),
                    detect_imbalance(portfolio, {"stock": 100}, gap))


class RandomText(unittest.TestCase):
    """parse_targets_text on random text."""

    def test_random_targets_written_out_are_read_back(self):
        rng = random.Random(SEED + 8)
        for run in range(RUNS):
            targets = random_targets(rng)
            pieces = []
            for name, value in targets.items():
                name = rng.choice([name, name.upper(), name.title()])
                sep = rng.choice(["=", ":", " = ", " : "])
                pct = rng.choice(["", "%", " %"])
                pieces.append(f"{name}{sep}{value}{pct}")
            text = rng.choice([", ", ",", " , "]).join(pieces)
            text = rng.choice(["", " ", "  "]) + text
            with self.subTest(run=run, text=text):
                code, read = parse_targets_text(text)
                self.assertEqual("OK", code)
                self.assertEqual(
                    {name: float(value) for name, value in targets.items()},
                    read)
                self.assertEqual("OK", check_targets(read)[0])

    def test_random_junk_is_refused(self):
        rng = random.Random(SEED + 9)
        for run in range(RUNS):
            junk = "".join(rng.choices("abc 12.%-+,", k=rng.randint(1, 12)))
            with self.subTest(run=run, junk=junk):
                code, read = parse_targets_text(junk)
                if code == "OK":
                    # Whatever was read must be a dict of types and floats.
                    self.assertTrue(read)
                    for name, value in read.items():
                        self.assertTrue(name.isalpha())
                        self.assertIsInstance(value, float)
                else:
                    self.assertIn(code, ("TARGETS_TEXT_INVALID",
                                         "TARGETS_DUPLICATE"))
                    self.assertIsNone(read)


if __name__ == "__main__":
    unittest.main()
