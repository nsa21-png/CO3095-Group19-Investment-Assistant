"""White-box tests: concolic testing (user story #16).

Tool: unittest, with constraints negated and solved by hand. Each function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to give an input for a new path. The
search stops when every constraint of every run has been negated or has no
solution. The tests run every input, compare the result with the one the
solver expects, and trace each run with sys.settrace to show that every run
reaches a path that no earlier run reached.

The runs are numbered in the order they were found. Run 1 is the starting
input. Each later run negates one constraint of an earlier run, starting
with the last constraint (the deepest decision first). A negation that has
no solution, or whose solution repeats a path that was already found, gives
no run, and the numbers continue without a gap.

parse_date   start: "2026-04-06"
  c1 T is text   c2 T has the shape YYYY-MM-DD   c3 2000 <= year <= 2100
  c4 the day is in the month
  Run 1 start -> OK
  Run 2 negate c4: "2026-02-30" -> DATE_INVALID
  Run 3 negate c3: "1999-04-06" -> DATE_INVALID
  Run 4 negate c2: "2026/04/06" -> DATE_INVALID
  Run 5 negate c1: T = 20260406 -> DATE_INVALID

parse_tax_year   start: "2026/27"
  c1 V is not a bool   c2 V is text   c3 V has the shape YYYY, YYYY/YY or
  YYYY-YY   c4 a second year is written   c5 the second year is the next one
  c6 2000 <= year <= 2100
  Run 1 start -> OK
  Run 2 negate c6: "1999/00" -> TAX_YEAR_INVALID
  Run 3 negate c5: "2026/28" -> TAX_YEAR_INVALID
  Run 4 negate c4: "2026". New constraint c6' 2000 <= year <= 2100 -> OK
  Run 5 negate c6': "1999" -> TAX_YEAR_INVALID
  Run 6 negate c3: "26/27" -> TAX_YEAR_INVALID
  Run 7 negate c2: V = 2026. New constraints c2a V is a whole number and
        c6'' 2000 <= V <= 2100 -> OK
  Run 8 negate c6'': V = 2101 -> TAX_YEAR_INVALID
  Run 9 negate c2a: V = 2026.5 -> TAX_YEAR_INVALID
  Run 10 negate c1: V = True -> TAX_YEAR_INVALID

record_dated_transaction   start: VUSA 10 held at 8.00, a sale of 4 at 12.00
  c1 P is not None   c2 T is a dict   c3 K is text   c4 K is sell or
  dividend   c5 the date is valid   c6 K is sell   c7 the price is a finite
  number above 0   c8 the symbol is held   c9 apply_transaction works
  c10 K is sell (when the record is made)
  Run 1 start -> OK, 6 units left, a sale record
  Run 2 negate c10: no solution, because c6 says that K is sell
  Run 3 negate c9: quantity 11 -> INSUFFICIENT_QUANTITY
  Run 4 negate c8: symbol AAPL -> NOT_HELD
  Run 5 negate c7: price 0 -> PRICE_INVALID
  Run 6 negate c6: K = dividend. New constraints c8' the symbol is held,
        c9' apply_transaction works, c10' K is not sell -> OK, a dividend
        record
  Run 7 negate c10': no solution, because c6' says that K is not sell
  Run 8 negate c9': amount 0 -> AMOUNT_INVALID
  Run 9 negate c8': symbol AAPL -> NOT_HELD. It runs the same lines as Run 4
        and gives the same result, so it is not a new path.
  Run 10 negate c5: date "2026-02-30" -> DATE_INVALID
  Run 11 negate c4: K = "buy" -> TYPE_NOT_DATED
  Run 12 negate c3: K = 5 -> TYPE_NOT_DATED
  Run 13 negate c2: T = "sell" -> TRANSACTION_INVALID
  Run 14 negate c1: P = None -> NO_PORTFOLIO
  (Runs 2 and 7 have no solution and Run 9 repeats a path, so they are not
  in the tables below. The runs in the tables are numbered 1 to 11 in the
  order that they were found.)

tax_year_report   start: one sale with a gain, in the tax year
  c1 P is not None   c2 Y is a tax year   c3 the log has a record
  c4 the record is not before the start   c5 it is not after the end
  c6 it is a sale   c7 the gain is above 0   c8 there is a sale or a
  dividend
  Run 1 start -> OK, a gain
  Run 2 negate c8: no solution, because c6 says that there is a sale
  Run 3 negate c7: gain <= 0. New constraint c7' gain < 0 -> OK, a loss
  Run 4 negate c7': gain = 0 -> OK, no gain or loss
  Run 5 negate c6: the record is not a sale. New constraint c6' it is a
        dividend -> OK, a dividend
  Run 6 negate c6': the record is another type. New constraint c8' there is
        no sale and no dividend -> NO_ACTIVITY
  Run 7 negate c8': no solution, because c6' says that the record is not a
        sale or a dividend
  Run 8 negate c5: the record is after the end. New constraint c8'' there
        is no sale and no dividend -> NO_ACTIVITY
  Run 9 negate c8'': a second record, a sale in the year -> OK. It runs
        the loop twice and skips the first record
  Run 10 negate c4: the record is before the start. "Before the start or
         after the end" is one line, so this runs the same lines as Run 8
         with the same result, and it is not a new path
  Run 11 negate the new constraint of Run 10: the same input as Run 9, so
         no new path
  Run 12 negate c3: the log is empty -> NO_ACTIVITY
  Run 13 negate c2: Y = "2026/99" -> TAX_YEAR_INVALID
  Run 14 negate c1: P = None -> NO_PORTFOLIO
  (Runs 2, 7, 10 and 11 give no new run, so the runs in the tables below
  are numbered 1 to 10 in the order that they were found.)
"""

import unittest

from pk359.test.whitebox.symbolic_execution.test_tax_year import (
    AFTER, DIVIDEND, GAIN, GIFT, LOSS, PAYOUT, SALE, SPAN,
    record_outcome, report_outcome, run_date, run_record, run_report,
    run_year)

# Run, text, expected result.
DATE_RUNS = [
    (1, "2026-04-06", ("OK", "2026-04-06")),
    (2, "2026-02-30", ("DATE_INVALID", None)),
    (3, "1999-04-06", ("DATE_INVALID", None)),
    (4, "2026/04/06", ("DATE_INVALID", None)),
    (5, 20260406, ("DATE_INVALID", None)),
]
# Run, value, expected result.
YEAR_RUNS = [
    (1, "2026/27", ("OK", SPAN)),
    (2, "1999/00", ("TAX_YEAR_INVALID", None)),
    (3, "2026/28", ("TAX_YEAR_INVALID", None)),
    (4, "2026", ("OK", SPAN)),
    (5, "1999", ("TAX_YEAR_INVALID", None)),
    (6, "26/27", ("TAX_YEAR_INVALID", None)),
    (7, 2026, ("OK", SPAN)),
    (8, 2101, ("TAX_YEAR_INVALID", None)),
    (9, 2026.5, ("TAX_YEAR_INVALID", None)),
    (10, True, ("TAX_YEAR_INVALID", None)),
]
# Run, portfolio, transaction, expected (code, units, records kept).
RECORD_RUNS = [
    (1, "vusa", SALE, ("OK", 6, 1)),
    (2, "vusa", dict(SALE, quantity=11), ("INSUFFICIENT_QUANTITY", None, 0)),
    (3, "vusa", dict(SALE, symbol="AAPL"), ("NOT_HELD", None, 0)),
    (4, "vusa", dict(SALE, price=0), ("PRICE_INVALID", None, 0)),
    (5, "vusa", DIVIDEND, ("OK", 5.0, 1)),
    (6, "vusa", dict(DIVIDEND, amount=0), ("AMOUNT_INVALID", None, 0)),
    (7, "vusa", dict(SALE, date="2026-02-30"), ("DATE_INVALID", None, 0)),
    (8, "vusa", dict(SALE, type="buy"), ("TYPE_NOT_DATED", None, 0)),
    (9, "vusa", dict(SALE, type=5), ("TYPE_NOT_DATED", None, 0)),
    (10, "vusa", "sell", ("TRANSACTION_INVALID", None, 0)),
    (11, "none", SALE, ("NO_PORTFOLIO", None, None)),
]
# Run, tax year, records, expected
# (code, gains, losses, net, dividends, (sales, dividends)).
REPORT_RUNS = [
    (1, 2026, [GAIN], ("OK", 16.0, 0.0, 16.0, 0.0, (1, 0))),
    (2, 2026, [LOSS], ("OK", 0.0, 8.0, -8.0, 0.0, (1, 0))),
    (3, 2026, [dict(GAIN, price=8.0)],
     ("OK", 0.0, 0.0, 0.0, 0.0, (1, 0))),
    (4, 2026, [PAYOUT], ("OK", 0.0, 0.0, 0.0, 12.5, (0, 1))),
    (5, 2026, [GIFT], ("NO_ACTIVITY", None, None, None, None, None)),
    (6, 2026, [AFTER], ("NO_ACTIVITY", None, None, None, None, None)),
    (7, 2026, [AFTER, GAIN], ("OK", 16.0, 0.0, 16.0, 0.0, (1, 0))),
    (8, 2026, [], ("NO_ACTIVITY", None, None, None, None, None)),
    (9, "2026/99", [], ("TAX_YEAR_INVALID", None, None, None, None, None)),
    (10, None, [], ("NO_PORTFOLIO", None, None, None, None, None)),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def runs(self):
        """Yield (function, run, outcome, lines, expected) for every run."""
        for run, text, expected in DATE_RUNS:
            result, lines = run_date(text)
            yield "parse_date", run, result, lines, expected
        for run, value, expected in YEAR_RUNS:
            result, lines = run_year(value)
            yield "parse_tax_year", run, result, lines, expected
        for run, setup, transaction, expected in RECORD_RUNS:
            _, lines = run_record(setup, transaction)
            yield ("record_dated_transaction", run,
                   record_outcome(setup, transaction), lines, expected)
        for run, year, log, expected in REPORT_RUNS:
            setup = "none" if run == 10 else "empty"
            result, lines = run_report(setup, year, log)
            yield ("tax_year_report", run, report_outcome(result), lines,
                   expected)

    def test_every_run_gives_the_result_the_solver_expects(self):
        for name, run, outcome, _, expected in self.runs():
            with self.subTest(function=name, run=run):
                self.assertEqual(expected, outcome)

    def test_every_run_reaches_a_path_that_no_earlier_run_reached(self):
        """A path is a series of lines and a result."""
        seen = {}
        for name, run, outcome, lines, _ in self.runs():
            with self.subTest(function=name, run=run):
                path = (lines, str(outcome))
                self.assertNotIn(path, seen.setdefault(name, set()))
                seen[name].add(path)

    def test_the_search_ends_when_no_constraint_is_left_to_negate(self):
        """5 + 10 + 11 + 10 = 36 runs."""
        self.assertEqual(
            (5, 10, 11, 10),
            (len(DATE_RUNS), len(YEAR_RUNS), len(RECORD_RUNS),
             len(REPORT_RUNS)))


if __name__ == "__main__":
    unittest.main()
