"""Black-box tests: boundary value analysis (user story #16).

Tool: unittest. Functions under test: parse_date, parse_tax_year,
record_dated_transaction and tax_year_report. Boundaries from the
specification:
  years 2000 and 2100 are allowed, 1999 and 2101 are not
  month 1 to 12 and day 1 to the last day of the month (leap years too)
  a date is exactly 10 characters, YYYY-MM-DD
  a tax year runs from 6 April to 5 April, both days included
  a second year of the tax year is the start year + 1 (2099/00 at the end
  of a century)
  a sale price above 0, and a dividend amount of at least 0.00000001
  a sale of all the units held (the holding is removed), or of a little
  more than is held (refused)
  money is rounded to 2 decimal places
  a portfolio holds at most 50 holdings (a dividend may add the 50th)
"""

import unittest

from investment_assistant.portfolio import (
    MAX_HOLDINGS, Holding, Portfolio, parse_date, parse_tax_year,
    record_dated_transaction, tax_year_report)


def held(*symbols):
    """Return a portfolio that holds 10 of each symbol at 8.00."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol in symbols or ("VUSA",):
        portfolio.holdings[symbol] = Holding(symbol, "etf", 10, 8.0)
    return portfolio


def sale(**changes):
    """Return a valid sale of 4 VUSA at 12.00, with changes."""
    return dict({"type": "sell", "date": "2026-05-01", "symbol": "VUSA",
                 "quantity": 4, "price": 12.0}, **changes)


def dividend(**changes):
    """Return a valid dividend of 5.00 on VUSA, with changes."""
    return dict({"type": "dividend", "date": "2026-05-01",
                 "symbol": "VUSA", "amount": 5.0}, **changes)


class DateBoundaries(unittest.TestCase):
    def check(self, text, valid):
        expected = ("OK", text) if valid else ("DATE_INVALID", None)
        self.assertEqual(expected, parse_date(text), text)

    def test_year_2000_and_2100_are_allowed(self):
        self.check("2000-01-01", True)
        self.check("2100-12-31", True)

    def test_year_1999_and_2101_are_not(self):
        self.check("1999-12-31", False)
        self.check("2101-01-01", False)

    def test_month_1_and_12_are_allowed_0_and_13_are_not(self):
        self.check("2026-01-15", True)
        self.check("2026-12-15", True)
        self.check("2026-00-15", False)
        self.check("2026-13-15", False)

    def test_day_1_is_allowed_and_0_is_not(self):
        self.check("2026-05-01", True)
        self.check("2026-05-00", False)

    def test_last_day_of_each_length_of_month(self):
        self.check("2026-01-31", True)
        self.check("2026-01-32", False)
        self.check("2026-04-30", True)
        self.check("2026-04-31", False)
        self.check("2026-02-28", True)
        self.check("2026-02-29", False)

    def test_29_february_in_leap_years(self):
        self.check("2024-02-29", True)
        self.check("2000-02-29", True)
        self.check("2100-02-29", False)
        self.check("2025-02-29", False)

    def test_length_must_be_exactly_10_characters(self):
        self.check("2026-5-01", False)
        self.check("02026-05-01", False)
        self.check("2026-05-011", False)
        self.check("2026-05-0", False)

    def test_spaces_are_ignored_but_other_separators_are_not(self):
        self.assertEqual(("OK", "2026-05-01"), parse_date(" 2026-05-01 "))
        self.assertEqual(("DATE_INVALID", None), parse_date("2026-05 -01"))
        self.assertEqual(("DATE_INVALID", None), parse_date("2026.05.01"))


class TaxYearBoundaries(unittest.TestCase):
    def test_start_year_2000_and_2100_are_allowed(self):
        self.assertEqual(
            ("OK", ("2000/01", "2000-04-06", "2001-04-05")),
            parse_tax_year(2000))
        self.assertEqual(
            ("OK", ("2100/01", "2100-04-06", "2101-04-05")),
            parse_tax_year(2100))

    def test_start_year_1999_and_2101_are_not(self):
        self.assertEqual(("TAX_YEAR_INVALID", None), parse_tax_year(1999))
        self.assertEqual(("TAX_YEAR_INVALID", None), parse_tax_year(2101))
        self.assertEqual(("TAX_YEAR_INVALID", None),
                         parse_tax_year("1999/00"))
        self.assertEqual(("TAX_YEAR_INVALID", None),
                         parse_tax_year("2101-02"))

    def test_second_year_must_be_exactly_one_more(self):
        self.assertEqual("OK", parse_tax_year("2026/27")[0])
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("2026/26")[0])
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("2026/28")[0])

    def test_second_year_at_the_end_of_a_century(self):
        self.assertEqual(
            ("OK", ("2099/00", "2099-04-06", "2100-04-05")),
            parse_tax_year("2099-00"))
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("2099/99")[0])
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("2099/01")[0])

    def test_second_year_has_exactly_two_digits(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("2026/2")[0])
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("2026/027")[0])
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("202/27")[0])
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("20260")[0])

    def test_a_single_digit_second_year_is_two_digits_in_the_label(self):
        self.assertEqual("2008/09", parse_tax_year(2008)[1][0])
        self.assertEqual("2008/09", parse_tax_year("2008-09")[1][0])


class RecordBoundaries(unittest.TestCase):
    def test_price_just_above_0_is_used(self):
        portfolio = held()
        code, _ = record_dated_transaction(portfolio, sale(price=5e-324))
        self.assertEqual("OK", code)
        self.assertEqual(5e-324, portfolio.transactions[0]["price"])

    def test_price_0_and_below_are_refused(self):
        for price in (0, 0.0, -5e-324, -1):
            with self.subTest(price=price):
                self.assertEqual(
                    ("PRICE_INVALID", None),
                    record_dated_transaction(held(), sale(price=price)))

    def test_price_that_is_not_finite_is_refused(self):
        for price in (float("inf"), float("nan"), 10 ** 400):
            with self.subTest(price=price):
                self.assertEqual(
                    ("PRICE_INVALID", None),
                    record_dated_transaction(held(), sale(price=price)))

    def test_selling_all_the_units_held(self):
        portfolio = held()
        code, holding = record_dated_transaction(
            portfolio, sale(quantity=10))
        self.assertEqual(("OK", 0), (code, holding.quantity))
        self.assertNotIn("VUSA", portfolio.holdings)
        self.assertEqual(10, portfolio.transactions[0]["quantity"])

    def test_selling_a_little_more_than_is_held(self):
        portfolio = held()
        self.assertEqual(
            ("INSUFFICIENT_QUANTITY", None),
            record_dated_transaction(portfolio, sale(quantity=10.00000001)))
        self.assertEqual([], portfolio.transactions)
        self.assertEqual(10, portfolio.holdings["VUSA"].quantity)

    def test_selling_one_unit_less_than_is_held(self):
        portfolio = held()
        code, holding = record_dated_transaction(
            portfolio, sale(quantity=9))
        self.assertEqual(("OK", 1), (code, holding.quantity))

    def test_smallest_dividend_is_kept(self):
        portfolio = held()
        code, _ = record_dated_transaction(
            portfolio, dividend(amount=0.00000001))
        self.assertEqual("OK", code)
        self.assertEqual(0.00000001, portfolio.transactions[0]["amount"])

    def test_a_dividend_that_rounds_to_0_is_refused(self):
        portfolio = held()
        self.assertEqual(
            ("AMOUNT_INVALID", None),
            record_dated_transaction(portfolio, dividend(amount=4e-9)))
        self.assertEqual([], portfolio.transactions)

    def test_largest_dividend_is_kept_and_a_larger_one_is_not(self):
        portfolio = held()
        self.assertEqual(
            "OK", record_dated_transaction(
                portfolio, dividend(amount=10 ** 12))[0])
        self.assertEqual(
            ("AMOUNT_INVALID", None),
            record_dated_transaction(
                portfolio, dividend(amount=10 ** 12 + 1)))

    def test_a_dividend_may_make_the_50th_holding_but_not_the_51st(self):
        symbols = ["S%02d" % index for index in range(MAX_HOLDINGS - 1)]
        portfolio = held(*symbols)
        code, holding = record_dated_transaction(
            portfolio, dividend(symbol="S00"))
        self.assertEqual(("OK", "CASH"), (code, holding.symbol))
        self.assertEqual(MAX_HOLDINGS, len(portfolio.holdings))
        full = held(*symbols + ["LAST"])
        self.assertEqual(
            ("HOLDING_LIMIT", None),
            record_dated_transaction(full, dividend(symbol="S00")))
        self.assertEqual([], full.transactions)


class ReportBoundaries(unittest.TestCase):
    def dated(self, date):
        """Return a portfolio with one dividend of 5.00 on that date."""
        portfolio = held()
        record_dated_transaction(portfolio, dividend(date=date))
        return portfolio

    def test_5_april_belongs_to_the_tax_year_that_ends_that_day(self):
        portfolio = self.dated("2027-04-05")
        self.assertEqual("OK", tax_year_report(portfolio, 2026)[0])
        self.assertEqual("NO_ACTIVITY", tax_year_report(portfolio, 2027)[0])

    def test_6_april_belongs_to_the_tax_year_that_starts_that_day(self):
        portfolio = self.dated("2027-04-06")
        self.assertEqual("NO_ACTIVITY", tax_year_report(portfolio, 2026)[0])
        self.assertEqual("OK", tax_year_report(portfolio, 2027)[0])

    def test_first_and_last_day_of_the_year_are_both_in(self):
        for date in ("2026-04-06", "2027-04-05"):
            with self.subTest(date=date):
                self.assertEqual(
                    "OK", tax_year_report(self.dated(date), 2026)[0])

    def test_day_before_and_day_after_are_both_out(self):
        for date in ("2026-04-05", "2027-04-06"):
            with self.subTest(date=date):
                self.assertEqual(
                    "NO_ACTIVITY",
                    tax_year_report(self.dated(date), 2026)[0])

    def test_money_is_rounded_to_2_decimal_places(self):
        portfolio = held()
        record_dated_transaction(portfolio, sale(quantity=1, price=8.004))
        record_dated_transaction(
            portfolio, sale(quantity=1, price=8.006, date="2026-05-02"))
        rows = tax_year_report(portfolio, 2026)[1]["sales"]
        self.assertEqual([8.0, 8.01], [row["proceeds"] for row in rows])
        self.assertEqual([0.0, 0.01], [row["gain"] for row in rows])

    def test_a_gain_of_0_is_not_a_gain_or_a_loss(self):
        portfolio = held()
        record_dated_transaction(portfolio, sale(quantity=1, price=8.004))
        report = tax_year_report(portfolio, 2026)[1]
        self.assertEqual((0.0, 0.0, 0.0), (
            report["gains"], report["losses"], report["net_gain"]))

    def test_a_loss_of_one_penny_and_a_gain_of_one_penny(self):
        portfolio = held()
        record_dated_transaction(portfolio, sale(quantity=1, price=7.99))
        record_dated_transaction(
            portfolio, sale(quantity=1, price=8.01, date="2026-05-02"))
        report = tax_year_report(portfolio, 2026)[1]
        self.assertEqual((0.01, 0.01, 0.0), (
            report["gains"], report["losses"], report["net_gain"]))


if __name__ == "__main__":
    unittest.main()
