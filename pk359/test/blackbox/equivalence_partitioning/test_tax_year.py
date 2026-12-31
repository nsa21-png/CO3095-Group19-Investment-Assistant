"""Black-box testing, technique: equivalence partitioning.

Tool: unittest. Functions under test: parse_date, parse_tax_year,
record_dated_transaction and tax_year_report (user story #16). One test for
each class.

Input            Class                           Valid?   Expected
date             not text                        invalid  DATE_INVALID
date             text not shaped YYYY-MM-DD      invalid  DATE_INVALID
date             year before 2000 or after 2100  invalid  DATE_INVALID
date             day not in the month            invalid  DATE_INVALID
date             real date, spaces around it     valid    OK, trimmed
tax year         bool, None, float, list         invalid  TAX_YEAR_INVALID
tax year         text that is not a year         invalid  TAX_YEAR_INVALID
tax year         second year not the next year   invalid  TAX_YEAR_INVALID
tax year         year before 2000 or after 2100  invalid  TAX_YEAR_INVALID
tax year         2026, "2026/27", "2026-27"      valid    6 Apr to 5 Apr
portfolio        None                            invalid  NO_PORTFOLIO
transaction      not a dict                      invalid  TRANSACTION_INVALID
type             anything but sell and dividend  invalid  TYPE_NOT_DATED
sale price       not a number, 0 or less         invalid  PRICE_INVALID
symbol           not held                        invalid  NOT_HELD
sale quantity    more than the units held        invalid  INSUFFICIENT_QUANTITY
dividend         on the cash holding             invalid  DIVIDEND_ON_CASH
dividend amount  0 or less                       invalid  AMOUNT_INVALID
sale             valid                           valid    OK, kept
dividend         valid                           valid    OK, kept
report records   none, or none in the tax year   valid    NO_ACTIVITY
report sale      gain, loss, no gain or loss     valid    row, totals
report dividend  in the tax year                 valid    row, total
account          ISA, SIPP, JISA (wrappers)      valid    taxable False
account          GIA                             valid    taxable True
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, parse_date, parse_tax_year,
    record_dated_transaction, tax_year_report)


def held(account="GIA", cash=False):
    """Return a portfolio that holds 10 VUSA at 8.00 (and 20 of cash)."""
    portfolio = Portfolio("Growth", account, "GBP")
    portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 8.0)
    if cash:
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 20, 1.0)
    return portfolio


def sale(**changes):
    """Return a valid dated sale, with the changes made to it."""
    return dict({"type": "sell", "date": "2026-05-01", "symbol": "VUSA",
                 "quantity": 4, "price": 12.0}, **changes)


def dividend(**changes):
    """Return a valid dated dividend, with the changes made to it."""
    return dict({"type": "dividend", "date": "2027-01-15",
                 "symbol": "VUSA", "amount": 12.5}, **changes)


class ParseDateClasses(unittest.TestCase):
    def test_not_text(self):
        for value in (None, 20260406, 2026.0, ["2026-04-06"], True):
            with self.subTest(value=value):
                self.assertEqual(("DATE_INVALID", None), parse_date(value))

    def test_text_that_is_not_shaped_year_month_day(self):
        for value in ("", "6 April 2026", "2026/04/06", "26-04-06",
                      "2026-4-6", "2026-04-06T10:00"):
            with self.subTest(value=value):
                self.assertEqual(("DATE_INVALID", None), parse_date(value))

    def test_year_outside_2000_to_2100(self):
        self.assertEqual(("DATE_INVALID", None), parse_date("1999-06-01"))
        self.assertEqual(("DATE_INVALID", None), parse_date("2101-06-01"))

    def test_day_not_in_the_month(self):
        for value in ("2026-02-30", "2026-04-31", "2026-13-01",
                      "2026-00-10", "2026-04-00", "2027-02-29"):
            with self.subTest(value=value):
                self.assertEqual(("DATE_INVALID", None), parse_date(value))

    def test_real_date_with_spaces_is_trimmed(self):
        self.assertEqual(("OK", "2026-04-06"), parse_date("  2026-04-06 "))


class ParseTaxYearClasses(unittest.TestCase):
    def test_values_that_are_not_text_or_a_whole_number(self):
        for value in (True, False, None, 2026.0, [2026], {}):
            with self.subTest(value=value):
                self.assertEqual(("TAX_YEAR_INVALID", None),
                                 parse_tax_year(value))

    def test_text_that_is_not_a_year(self):
        for value in ("", "year", "26", "2026/2027", "2026/7", "2026 27",
                      "20267", "2026/27/28"):
            with self.subTest(value=value):
                self.assertEqual(("TAX_YEAR_INVALID", None),
                                 parse_tax_year(value))

    def test_second_year_that_is_not_the_next_year(self):
        for value in ("2026/26", "2026/28", "2026-25", "2026/00"):
            with self.subTest(value=value):
                self.assertEqual(("TAX_YEAR_INVALID", None),
                                 parse_tax_year(value))

    def test_year_outside_2000_to_2100(self):
        for value in (1999, 2101, "1999", "2101/02", "1999-00"):
            with self.subTest(value=value):
                self.assertEqual(("TAX_YEAR_INVALID", None),
                                 parse_tax_year(value))

    def test_the_ways_to_write_a_tax_year(self):
        expected = ("OK", ("2026/27", "2026-04-06", "2027-04-05"))
        for value in (2026, "2026", " 2026 ", "2026/27", "2026-27"):
            with self.subTest(value=value):
                self.assertEqual(expected, parse_tax_year(value))

    def test_a_tax_year_that_spans_a_century(self):
        self.assertEqual(
            ("OK", ("2099/00", "2099-04-06", "2100-04-05")),
            parse_tax_year("2099/00"))


class RecordDatedTransactionClasses(unittest.TestCase):
    def test_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None),
                         record_dated_transaction(None, sale()))

    def test_transaction_that_is_not_a_dict(self):
        portfolio = held()
        for value in (None, "sell", [sale()], 5):
            with self.subTest(value=value):
                self.assertEqual(
                    ("TRANSACTION_INVALID", None),
                    record_dated_transaction(portfolio, value))

    def test_types_that_are_not_given_a_date(self):
        portfolio = held()
        for kind in ("buy", "deposit", "withdrawal", "gift", "", None, 5):
            with self.subTest(kind=kind):
                self.assertEqual(
                    ("TYPE_NOT_DATED", None),
                    record_dated_transaction(portfolio, sale(type=kind)))
        self.assertEqual(
            ("TYPE_NOT_DATED", None),
            record_dated_transaction(portfolio, {"amount": 5}))

    def test_a_date_that_is_not_valid(self):
        portfolio = held()
        for date in (None, "", "yesterday", "2026-02-30", "1999-01-01"):
            with self.subTest(date=date):
                self.assertEqual(
                    ("DATE_INVALID", None),
                    record_dated_transaction(portfolio, sale(date=date)))

    def test_a_sale_price_that_is_not_usable(self):
        portfolio = held()
        for price in (None, "12", True, 0, -1, float("nan"), float("inf")):
            with self.subTest(price=price):
                self.assertEqual(
                    ("PRICE_INVALID", None),
                    record_dated_transaction(portfolio, sale(price=price)))

    def test_symbol_not_held(self):
        self.assertEqual(
            ("NOT_HELD", None),
            record_dated_transaction(held(), sale(symbol="AAPL")))
        self.assertEqual(
            ("NOT_HELD", None),
            record_dated_transaction(held(), dividend(symbol="AAPL")))

    def test_sale_of_more_than_is_held(self):
        portfolio = held()
        self.assertEqual(
            ("INSUFFICIENT_QUANTITY", None),
            record_dated_transaction(portfolio, sale(quantity=10.5)))
        self.assertEqual([], portfolio.transactions)

    def test_dividend_on_cash(self):
        self.assertEqual(
            ("DIVIDEND_ON_CASH", None),
            record_dated_transaction(held(cash=True),
                                     dividend(symbol="cash")))

    def test_dividend_amount_that_is_not_usable(self):
        portfolio = held()
        for amount in (None, "5", 0, -3):
            with self.subTest(amount=amount):
                self.assertEqual(
                    ("AMOUNT_INVALID", None),
                    record_dated_transaction(
                        portfolio, dividend(amount=amount)))
        self.assertEqual([], portfolio.transactions)

    def test_a_valid_sale_is_applied_and_kept(self):
        portfolio = held()
        code, holding = record_dated_transaction(portfolio, sale())
        self.assertEqual(("OK", 6), (code, holding.quantity))
        self.assertEqual(
            [{"date": "2026-05-01", "type": "sell", "symbol": "VUSA",
              "quantity": 4, "price": 12.0, "cost": 8.0}],
            portfolio.transactions)

    def test_a_valid_dividend_is_applied_and_kept(self):
        portfolio = held()
        code, holding = record_dated_transaction(portfolio, dividend())
        self.assertEqual(("OK", "CASH", 12.5),
                         (code, holding.symbol, holding.quantity))
        self.assertEqual(
            [{"date": "2027-01-15", "type": "dividend", "symbol": "VUSA",
              "amount": 12.5}], portfolio.transactions)

    def test_letter_case_and_spaces_do_not_matter(self):
        portfolio = held()
        code, _ = record_dated_transaction(
            portfolio, sale(type=" SELL ", symbol=" vusa ",
                            date=" 2026-05-01 "))
        self.assertEqual("OK", code)
        self.assertEqual(
            ("sell", "VUSA", "2026-05-01"),
            tuple(portfolio.transactions[0][k]
                  for k in ("type", "symbol", "date")))


class TaxYearReportClasses(unittest.TestCase):
    def logged(self, account="GIA"):
        """Return a portfolio with a gain, a loss and a dividend."""
        portfolio = held(account)
        portfolio.holdings["AAPL"] = Holding("AAPL", "stock", 5, 100.0)
        for change in (sale(), sale(date="2026-11-01", symbol="AAPL",
                                    quantity=5, price=90.0), dividend()):
            self.assertEqual(
                "OK", record_dated_transaction(portfolio, change)[0])
        return portfolio

    def test_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None),
                         tax_year_report(None, "2026/27"))

    def test_tax_year_that_is_not_valid(self):
        for value in (None, "2026/99", "next year", 1800, True):
            with self.subTest(value=value):
                self.assertEqual(("TAX_YEAR_INVALID", None),
                                 tax_year_report(held(), value))

    def test_nothing_recorded(self):
        self.assertEqual(("NO_ACTIVITY", None),
                         tax_year_report(held(), 2026))

    def test_records_only_in_other_tax_years(self):
        portfolio = self.logged()
        self.assertEqual(("NO_ACTIVITY", None),
                         tax_year_report(portfolio, 2025))
        self.assertEqual(("NO_ACTIVITY", None),
                         tax_year_report(portfolio, "2027/28"))

    def test_gain_loss_and_dividend_in_the_year(self):
        code, report = tax_year_report(self.logged(), "2026/27")
        self.assertEqual("OK", code)
        self.assertEqual(
            [("2026-05-01", "VUSA", 4, 48.0, 32.0, 16.0),
             ("2026-11-01", "AAPL", 5, 450.0, 500.0, -50.0)],
            [(r["date"], r["symbol"], r["quantity"], r["proceeds"],
              r["cost"], r["gain"]) for r in report["sales"]])
        self.assertEqual(
            (16.0, 50.0, -34.0, 12.5),
            (report["gains"], report["losses"], report["net_gain"],
             report["dividend_total"]))
        self.assertEqual([("2027-01-15", "VUSA", 12.5)], [
            (r["date"], r["symbol"], r["amount"])
            for r in report["dividends"]])

    def test_a_sale_with_no_gain_or_loss(self):
        portfolio = held()
        record_dated_transaction(portfolio, sale(price=8.0))
        code, report = tax_year_report(portfolio, 2026)
        self.assertEqual(("OK", 0.0, 0.0, 0.0), (
            code, report["gains"], report["losses"], report["net_gain"]))

    def test_a_dividend_alone(self):
        portfolio = held()
        record_dated_transaction(portfolio, dividend())
        code, report = tax_year_report(portfolio, "2026-27")
        self.assertEqual(("OK", [], 12.5), (
            code, report["sales"], report["dividend_total"]))

    def test_gia_is_taxable(self):
        report = tax_year_report(self.logged("GIA"), 2026)[1]
        self.assertEqual(("GIA", "GBP", True), (
            report["account_type"], report["currency"], report["taxable"]))

    def test_wrappers_are_not_taxable(self):
        for account in ("ISA", "SIPP", "JISA"):
            with self.subTest(account=account):
                report = tax_year_report(self.logged(account), 2026)[1]
                self.assertFalse(report["taxable"])


if __name__ == "__main__":
    unittest.main()
