"""Black-box tests: category partition (user story #17).

Tool: unittest. The specifications are parse_targets_text.txt,
check_targets.txt and detect_imbalance.txt, written in TSL (Test
Specification Language). The test frames in the .tsl files follow the TSL
rules: each [error] choice gets one frame of its own, and the other choices
are combined, with [property] and [if] selectors (for example, a type can
only be written twice when there are several pieces, and the total of the
targets is only chosen when every value is good). The frames were made
with a short script. Replace the .tsl files with the output of the
TSLgenerator tool if the course tool is available; the specifications are
written to be valid input for it.

Each test runs every frame of its function as a sub-test. The expected
results come from a small oracle in this file, written from the
specification and not from the code:
  parse_targets_text   42 frames: 2 errors and 40 valid
  check_targets        32 frames: 2 errors and 30 valid
  detect_imbalance     31 frames: 7 errors and 24 valid
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, check_targets, detect_imbalance,
    parse_targets_text)


# PARSE_TARGETS_TEXT-BEGIN
PARSE_TARGETS_TEXT_FRAMES = [
    (1, True, {"Text": "not text"}),
    (2, True, {"Text": "blank"}),
    (3, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "equals",
      "Percent sign": "none", "Case": "lower case", "Problem": "none"}),
    (4, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "equals",
      "Percent sign": "none", "Case": "lower case",
      "Problem": "a piece with no number"}),
    (5, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "equals",
      "Percent sign": "none", "Case": "mixed case", "Problem": "none"}),
    (6, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "equals",
      "Percent sign": "none", "Case": "mixed case",
      "Problem": "a piece with no number"}),
    (7, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "equals",
      "Percent sign": "after each number", "Case": "lower case",
      "Problem": "none"}),
    (8, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "equals",
      "Percent sign": "after each number", "Case": "lower case",
      "Problem": "a piece with no number"}),
    (9, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "equals",
      "Percent sign": "after each number", "Case": "mixed case",
      "Problem": "none"}),
    (10, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "equals",
      "Percent sign": "after each number", "Case": "mixed case",
      "Problem": "a piece with no number"}),
    (11, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "colon",
      "Percent sign": "none", "Case": "lower case", "Problem": "none"}),
    (12, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "colon",
      "Percent sign": "none", "Case": "lower case",
      "Problem": "a piece with no number"}),
    (13, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "colon",
      "Percent sign": "none", "Case": "mixed case", "Problem": "none"}),
    (14, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "colon",
      "Percent sign": "none", "Case": "mixed case",
      "Problem": "a piece with no number"}),
    (15, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "colon",
      "Percent sign": "after each number", "Case": "lower case",
      "Problem": "none"}),
    (16, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "colon",
      "Percent sign": "after each number", "Case": "lower case",
      "Problem": "a piece with no number"}),
    (17, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "colon",
      "Percent sign": "after each number", "Case": "mixed case",
      "Problem": "none"}),
    (18, False,
     {"Text": "pieces", "Pieces": "one", "Separator": "colon",
      "Percent sign": "after each number", "Case": "mixed case",
      "Problem": "a piece with no number"}),
    (19, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "none", "Case": "lower case", "Problem": "none"}),
    (20, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "none", "Case": "lower case",
      "Problem": "a piece with no number"}),
    (21, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "none", "Case": "lower case",
      "Problem": "a type twice"}),
    (22, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "none", "Case": "mixed case", "Problem": "none"}),
    (23, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "none", "Case": "mixed case",
      "Problem": "a piece with no number"}),
    (24, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "none", "Case": "mixed case",
      "Problem": "a type twice"}),
    (25, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "after each number", "Case": "lower case",
      "Problem": "none"}),
    (26, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "after each number", "Case": "lower case",
      "Problem": "a piece with no number"}),
    (27, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "after each number", "Case": "lower case",
      "Problem": "a type twice"}),
    (28, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "after each number", "Case": "mixed case",
      "Problem": "none"}),
    (29, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "after each number", "Case": "mixed case",
      "Problem": "a piece with no number"}),
    (30, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "equals",
      "Percent sign": "after each number", "Case": "mixed case",
      "Problem": "a type twice"}),
    (31, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "none", "Case": "lower case", "Problem": "none"}),
    (32, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "none", "Case": "lower case",
      "Problem": "a piece with no number"}),
    (33, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "none", "Case": "lower case",
      "Problem": "a type twice"}),
    (34, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "none", "Case": "mixed case", "Problem": "none"}),
    (35, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "none", "Case": "mixed case",
      "Problem": "a piece with no number"}),
    (36, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "none", "Case": "mixed case",
      "Problem": "a type twice"}),
    (37, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "after each number", "Case": "lower case",
      "Problem": "none"}),
    (38, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "after each number", "Case": "lower case",
      "Problem": "a piece with no number"}),
    (39, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "after each number", "Case": "lower case",
      "Problem": "a type twice"}),
    (40, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "after each number", "Case": "mixed case",
      "Problem": "none"}),
    (41, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "after each number", "Case": "mixed case",
      "Problem": "a piece with no number"}),
    (42, False,
     {"Text": "pieces", "Pieces": "three", "Separator": "colon",
      "Percent sign": "after each number", "Case": "mixed case",
      "Problem": "a type twice"}),
]
# PARSE_TARGETS_TEXT-END

# CHECK_TARGETS-BEGIN
CHECK_TARGETS_FRAMES = [
    (1, True, {"Targets": "not a dict"}),
    (2, True, {"Targets": "empty dict"}),
    (3, False,
     {"Targets": "a dict", "Keys": "asset types", "Values": "from 0 to 100",
      "Total": "100"}),
    (4, False,
     {"Targets": "a dict", "Keys": "asset types", "Values": "from 0 to 100",
      "Total": "not 100"}),
    (5, False,
     {"Targets": "a dict", "Keys": "asset types", "Values": "below 0"}),
    (6, False,
     {"Targets": "a dict", "Keys": "asset types", "Values": "above 100"}),
    (7, False,
     {"Targets": "a dict", "Keys": "asset types", "Values": "not a number"}),
    (8, False, {"Targets": "a dict", "Keys": "asset types", "Values": "true"}),
    (9, False,
     {"Targets": "a dict", "Keys": "asset types with capitals and spaces",
      "Values": "from 0 to 100", "Total": "100"}),
    (10, False,
     {"Targets": "a dict", "Keys": "asset types with capitals and spaces",
      "Values": "from 0 to 100", "Total": "not 100"}),
    (11, False,
     {"Targets": "a dict", "Keys": "asset types with capitals and spaces",
      "Values": "below 0"}),
    (12, False,
     {"Targets": "a dict", "Keys": "asset types with capitals and spaces",
      "Values": "above 100"}),
    (13, False,
     {"Targets": "a dict", "Keys": "asset types with capitals and spaces",
      "Values": "not a number"}),
    (14, False,
     {"Targets": "a dict", "Keys": "asset types with capitals and spaces",
      "Values": "true"}),
    (15, False,
     {"Targets": "a dict", "Keys": "not an asset type",
      "Values": "from 0 to 100", "Total": "100"}),
    (16, False,
     {"Targets": "a dict", "Keys": "not an asset type",
      "Values": "from 0 to 100", "Total": "not 100"}),
    (17, False,
     {"Targets": "a dict", "Keys": "not an asset type", "Values": "below 0"}),
    (18, False,
     {"Targets": "a dict", "Keys": "not an asset type",
      "Values": "above 100"}),
    (19, False,
     {"Targets": "a dict", "Keys": "not an asset type",
      "Values": "not a number"}),
    (20, False,
     {"Targets": "a dict", "Keys": "not an asset type", "Values": "true"}),
    (21, False,
     {"Targets": "a dict", "Keys": "not text", "Values": "from 0 to 100",
      "Total": "100"}),
    (22, False,
     {"Targets": "a dict", "Keys": "not text", "Values": "from 0 to 100",
      "Total": "not 100"}),
    (23, False,
     {"Targets": "a dict", "Keys": "not text", "Values": "below 0"}),
    (24, False,
     {"Targets": "a dict", "Keys": "not text", "Values": "above 100"}),
    (25, False,
     {"Targets": "a dict", "Keys": "not text", "Values": "not a number"}),
    (26, False, {"Targets": "a dict", "Keys": "not text", "Values": "true"}),
    (27, False,
     {"Targets": "a dict", "Keys": "a type in two cases",
      "Values": "from 0 to 100", "Total": "100"}),
    (28, False,
     {"Targets": "a dict", "Keys": "a type in two cases",
      "Values": "from 0 to 100", "Total": "not 100"}),
    (29, False,
     {"Targets": "a dict", "Keys": "a type in two cases",
      "Values": "below 0"}),
    (30, False,
     {"Targets": "a dict", "Keys": "a type in two cases",
      "Values": "above 100"}),
    (31, False,
     {"Targets": "a dict", "Keys": "a type in two cases",
      "Values": "not a number"}),
    (32, False,
     {"Targets": "a dict", "Keys": "a type in two cases", "Values": "true"}),
]
# CHECK_TARGETS-END

# DETECT_IMBALANCE-BEGIN
DETECT_IMBALANCE_FRAMES = [
    (1, True, {"Portfolio": "missing"}),
    (2, True, {"Portfolio": "no holdings"}),
    (3, True, {"Portfolio": "worth nothing"}),
    (4, True, {"Targets": "not valid"}),
    (5, True, {"Allowed gap": "not a number"}),
    (6, True, {"Allowed gap": "below 0"}),
    (7, True, {"Allowed gap": "above 50"}),
    (8, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Weights against targets": "equal"}),
    (9, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Weights against targets": "one over and one under"}),
    (10, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Weights against targets": "a held type has no target"}),
    (11, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "0",
      "Weights against targets": "a target for a type not held"}),
    (12, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Weights against targets": "equal"}),
    (13, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Weights against targets": "one over and one under"}),
    (14, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Weights against targets": "a held type has no target"}),
    (15, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "5",
      "Weights against targets": "a target for a type not held"}),
    (16, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "50",
      "Weights against targets": "equal"}),
    (17, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "50",
      "Weights against targets": "one over and one under"}),
    (18, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "50",
      "Weights against targets": "a held type has no target"}),
    (19, False,
     {"Portfolio": "one type held", "Targets": "valid", "Allowed gap": "50",
      "Weights against targets": "a target for a type not held"}),
    (20, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Weights against targets": "equal"}),
    (21, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Weights against targets": "one over and one under"}),
    (22, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Weights against targets": "a held type has no target"}),
    (23, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "0",
      "Weights against targets": "a target for a type not held"}),
    (24, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Weights against targets": "equal"}),
    (25, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Weights against targets": "one over and one under"}),
    (26, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Weights against targets": "a held type has no target"}),
    (27, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "5",
      "Weights against targets": "a target for a type not held"}),
    (28, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "50",
      "Weights against targets": "equal"}),
    (29, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "50",
      "Weights against targets": "one over and one under"}),
    (30, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "50",
      "Weights against targets": "a held type has no target"}),
    (31, False,
     {"Portfolio": "three types held", "Targets": "valid", "Allowed gap": "50",
      "Weights against targets": "a target for a type not held"}),
]
# DETECT_IMBALANCE-END


def text_of(choices):
    """Return (text, expected) for a frame of parse_targets_text."""
    if "Pieces" not in choices:
        text = None if choices["Text"] == "not text" else "  "
        return text, ("TARGETS_TEXT_INVALID", None)
    names = ["stock", "bond", "cash"]
    numbers = [60, 30, 10]
    if choices["Pieces"] == "one":
        names, numbers = ["cash"], [100]
    sign = "=" if choices["Separator"] == "equals" else ":"
    percent = "%" if choices["Percent sign"] == "after each number" else ""
    shown = [name.title() if choices["Case"] == "mixed case" else name
             for name in names]
    expected = ("OK", {name: float(number)
                       for name, number in zip(names, numbers)})
    problem = choices["Problem"]
    pieces = [f"{name}{sign}{number}{percent}"
              for name, number in zip(shown, numbers)]
    if problem == "a piece with no number":
        pieces[-1] = f"{shown[-1]}{sign}"
        expected = ("TARGETS_TEXT_INVALID", None)
    elif problem == "a type twice":
        pieces[1] = f"{shown[0].upper()}{sign}{numbers[1]}{percent}"
        expected = ("TARGETS_DUPLICATE", None)
    return ",".join(pieces), expected


def targets_of(choices):
    """Return (targets, expected code) for a frame of check_targets."""
    if "Keys" not in choices:
        if choices["Targets"] == "not a dict":
            return ["stock", 100], "TARGETS_INVALID"
        return {}, "TARGETS_INVALID"
    keys = ["stock", "bond", "cash"]
    kind = choices["Keys"]
    bad_key = None
    if kind == "asset types with capitals and spaces":
        keys = [" STOCK ", "Bond", "CASH"]
    elif kind == "not an asset type":
        keys[2] = "gold"
        bad_key = "TARGET_TYPE_INVALID"
    elif kind == "not text":
        keys[2] = 5
        bad_key = "TARGET_TYPE_INVALID"
    elif kind == "a type in two cases":
        keys[1] = "STOCK"
        bad_key = "TARGETS_DUPLICATE"
    values = [60, 30, 10]
    bad_value = None
    shape = choices["Values"]
    if shape == "below 0":
        values[2], bad_value = -10, "TARGET_VALUE_INVALID"
    elif shape == "above 100":
        values[2], bad_value = 110, "TARGET_VALUE_INVALID"
    elif shape == "not a number":
        values[2], bad_value = "10", "TARGET_VALUE_INVALID"
    elif shape == "true":
        values[2], bad_value = True, "TARGET_VALUE_INVALID"
    bad_total = None
    if choices.get("Total") == "not 100":
        values[0] = 50
        bad_total = "TARGETS_SUM_INVALID"
    return (dict(zip(keys, values)),
            bad_key or bad_value or bad_total or "OK")


HELD = {
    "one type held": [("A", "etf", 100, 10.0)],
    "three types held": [("A", "etf", 50, 10.0), ("B", "bond", 30, 10.0),
                         ("C", "cash", 200, 1.0)],
}
# Targets for each kind of portfolio and each weights choice.
TARGETS = {
    ("one type held", "equal"): {"etf": 100},
    ("one type held", "one over and one under"): {"etf": 90, "bond": 10},
    ("one type held", "a held type has no target"): {"cash": 100},
    ("one type held", "a target for a type not held"):
        {"etf": 90, "stock": 10},
    ("three types held", "equal"): {"etf": 50, "bond": 30, "cash": 20},
    ("three types held", "one over and one under"):
        {"etf": 40, "bond": 40, "cash": 20},
    ("three types held", "a held type has no target"):
        {"etf": 60, "bond": 40},
    ("three types held", "a target for a type not held"):
        {"etf": 40, "bond": 30, "cash": 20, "stock": 10},
}
GAPS = {"0": 0, "5": 5, "50": 50}


def portfolio_from(rows):
    """Return a portfolio with the rows (symbol, type, quantity, price)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, asset_type, quantity, price in rows:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        portfolio.prices[symbol] = price
    return portfolio


def oracle_rows(rows, targets, gap):
    """Return {type: (weight, target, difference, status)}."""
    values = {}
    for _, asset_type, quantity, price in rows:
        values[asset_type] = values.get(asset_type, 0) + quantity * price
    total = sum(values.values())
    out = {}
    for name in set(values) | set(targets):
        weight = round(values.get(name, 0) / total * 100, 2)
        target = float(targets.get(name, 0))
        difference = round(weight - target, 2)
        status = ("over" if difference > gap
                  else "under" if difference < -gap else "ok")
        out[name] = (weight, target, difference, status)
    return out


def frame_call(choices):
    """Return (arguments, expected) for a frame of detect_imbalance."""
    on_target = {"etf": 50, "bond": 30, "cash": 20}
    three = portfolio_from(HELD["three types held"])
    if choices.get("Portfolio") == "missing":
        return (None, on_target, 5), ("NO_PORTFOLIO", None)
    if choices.get("Portfolio") == "no holdings":
        return ((portfolio_from([]), on_target, 5),
                ("EMPTY_PORTFOLIO", None))
    if choices.get("Portfolio") == "worth nothing":
        empty = portfolio_from([("A", "etf", 0, 10.0)])
        return (empty, {"etf": 100}, 5), ("ZERO_VALUE", None)
    if choices.get("Targets") == "not valid" and "Portfolio" not in choices:
        return (three, "etf=100", 5), ("TARGETS_INVALID", None)
    if "Weights against targets" not in choices:
        bad = {"not a number": "5", "below 0": -1, "above 50": 51}
        return ((three, on_target, bad[choices["Allowed gap"]]),
                ("TOLERANCE_INVALID", None))
    kind = choices["Portfolio"]
    rows = HELD[kind]
    targets = TARGETS[(kind, choices["Weights against targets"])]
    gap = GAPS[choices["Allowed gap"]]
    return ((portfolio_from(rows), targets, gap),
            ("OK", oracle_rows(rows, targets, gap)))


class TestCategoryPartition(unittest.TestCase):
    """Runs every frame of every specification."""

    def test_parse_targets_text_frames(self):
        for number, error, choices in PARSE_TARGETS_TEXT_FRAMES:
            with self.subTest(frame=number):
                text, expected = text_of(choices)
                self.assertEqual(expected, parse_targets_text(text))
                self.assertEqual(error, "Pieces" not in choices)

    def test_check_targets_frames(self):
        for number, error, choices in CHECK_TARGETS_FRAMES:
            with self.subTest(frame=number):
                targets, code = targets_of(choices)
                result = check_targets(targets)
                self.assertEqual(code, result[0])
                self.assertEqual(code == "OK", result[1] is not None)
                self.assertEqual(error, "Keys" not in choices)

    def test_detect_imbalance_frames(self):
        for number, error, choices in DETECT_IMBALANCE_FRAMES:
            with self.subTest(frame=number):
                arguments, expected = frame_call(choices)
                code, report = detect_imbalance(*arguments)
                self.assertEqual(expected[0], code)
                if expected[0] != "OK":
                    self.assertIsNone(report)
                    continue
                got = {row["asset_type"]: (row["weight"], row["target"],
                                           row["difference"], row["status"])
                       for row in report["rows"]}
                self.assertEqual(expected[1], got)
                self.assertEqual(
                    any(row[3] != "ok" for row in expected[1].values()),
                    report["imbalanced"])
                self.assertEqual(error, "Weights against targets"
                                 not in choices)

    def test_every_frame_is_run_once(self):
        self.assertEqual(
            (42, 32, 31),
            (len(PARSE_TARGETS_TEXT_FRAMES), len(CHECK_TARGETS_FRAMES),
             len(DETECT_IMBALANCE_FRAMES)))
        for frames in (PARSE_TARGETS_TEXT_FRAMES, CHECK_TARGETS_FRAMES,
                       DETECT_IMBALANCE_FRAMES):
            self.assertEqual(
                list(range(1, len(frames) + 1)),
                [number for number, _, _ in frames])


if __name__ == "__main__":
    unittest.main()
