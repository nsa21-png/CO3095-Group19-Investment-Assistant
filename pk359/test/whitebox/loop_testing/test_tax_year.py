"""White-box tests: loop testing (user story #16).

Tool: unittest. tax_year_report has one loop over the records of the log,
and two loops inside the sums (the dividend total, and the sorts) that run
once for each row that was kept. They all follow the number of records, so
one set of counts covers them. parse_date, parse_tax_year and
record_dated_transaction have no loop. The standard simple-loop set is
used: 0, 1, 2, m, n - 1, n and n + 1 passes. The log has no limit of its
own, so n = 100 and m = 50 are chosen for the tests.

The loop also has two ways to go round: a record outside the tax year is
skipped, and a record that is not a sale or a dividend is ignored. Each is
tested with 1 and with many records, and the records are mixed in one test.

The number of passes is checked through the rows of the report. Record i
is a sale on its own day, bought at 1.00 and sold at 2.00, so it has a gain
of i + 1 units of money, and the rows come out in date order.
"""

import datetime
import unittest

from investment_assistant.portfolio import Portfolio, tax_year_report

FIRST_DAY = datetime.date(2026, 4, 6)


def sale(index, first=FIRST_DAY):
    """Return the record of the sale made `index` days after `first`."""
    return {"date": (first + datetime.timedelta(days=index)).isoformat(),
            "type": "sell", "symbol": "S%03d" % index,
            "quantity": index + 1, "price": 2.0, "cost": 1.0}


def payout(index):
    """Return the record of a dividend of 1.00 made `index` days in."""
    return {"date": (FIRST_DAY + datetime.timedelta(days=index)).isoformat(),
            "type": "dividend", "symbol": "S%03d" % index, "amount": 1.0}


def logged(records):
    """Return a portfolio with these records in its log."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    portfolio.transactions = list(records)
    return portfolio


class TestLoops(unittest.TestCase):
    def test_0_passes_gives_no_activity(self):
        self.assertEqual(("NO_ACTIVITY", None),
                         tax_year_report(logged([]), 2026))

    def test_1_2_50_99_100_and_101_passes(self):
        for count in (1, 2, 50, 99, 100, 101):
            with self.subTest(count=count):
                code, report = tax_year_report(
                    logged(sale(i) for i in range(count)), 2026)
                self.assertEqual("OK", code)
                self.assertEqual(count, len(report["sales"]))
                self.assertEqual(
                    ["S%03d" % i for i in range(count)],
                    [row["symbol"] for row in report["sales"]])
                self.assertEqual(count * (count + 1) / 2, report["gains"])
                self.assertEqual(0.0, report["losses"])

    def test_dividends_are_added_up_for_each_pass(self):
        for count in (1, 2, 50, 99, 100, 101):
            with self.subTest(count=count):
                report = tax_year_report(
                    logged(payout(i) for i in range(count)), 2026)[1]
                self.assertEqual(count, len(report["dividends"]))
                self.assertEqual(float(count), report["dividend_total"])

    def test_records_made_in_the_wrong_order_come_out_in_order(self):
        records = [sale(i) for i in range(100)]
        report = tax_year_report(logged(reversed(records)), 2026)[1]
        self.assertEqual([r["date"] for r in records],
                         [row["date"] for row in report["sales"]])

    def test_every_record_is_skipped(self):
        for count in (1, 2, 100):
            with self.subTest(count=count):
                records = [sale(i, datetime.date(2027, 4, 6))
                           for i in range(count)]
                self.assertEqual(("NO_ACTIVITY", None),
                                 tax_year_report(logged(records), 2026))

    def test_every_record_is_ignored(self):
        for count in (1, 2, 100):
            with self.subTest(count=count):
                records = [dict(payout(i), type="gift")
                           for i in range(count)]
                self.assertEqual(("NO_ACTIVITY", None),
                                 tax_year_report(logged(records), 2026))

    def test_skipped_and_ignored_records_between_kept_ones(self):
        records = [sale(0), sale(1, datetime.date(2025, 1, 1)),
                   dict(payout(2), type="gift"), payout(3),
                   sale(4, datetime.date(2028, 1, 1)), sale(5)]
        report = tax_year_report(logged(records), 2026)[1]
        self.assertEqual(
            (["S000", "S005"], ["S003"]),
            ([row["symbol"] for row in report["sales"]],
             [row["symbol"] for row in report["dividends"]]))
        self.assertEqual(7.0, report["gains"])


if __name__ == "__main__":
    unittest.main()
