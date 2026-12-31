"""White-box tests: condition testing (user story #16).

Tool: unittest. Every single condition in parse_date, parse_tax_year,
record_dated_transaction and tax_year_report is made true and false,
including each part of the combined decisions. A part after "and" or "or"
is only reached when the part before it lets the function go on. The check
was run with a script that instruments the source and records every
outcome of every condition (the "if" and "elif" lines).

parse_date
  C1  the text is not text               C2  the text is not YYYY-MM-DD
  C3  the year is below 2000             C4  the year is above 2100
parse_tax_year
  C5  the value is a bool                C6  the value is text
  C7  the text is not a year             C8  a second year is written
  C9  the second year is not the next    C10 the value is a whole number
  C11 the year is below 2000             C12 the year is above 2100
record_dated_transaction
  C13 portfolio is None                  C14 the transaction is not a dict
  C15 the type is text                   C16 the type is not sell or dividend
  C17 the date is not valid              C18 the type is sell
  C19 the price is not a finite number   C20 the price is 0 or less
  C21 the symbol is not found            C22 apply_transaction refuses
  C23 the type is sell (the record)
tax_year_report
  C24 portfolio is None                  C25 the tax year is not valid
  C26 the record is before the start     C27 the record is after the end
  C28 the record is a sale               C29 the gain is above 0
  C30 the gain is below 0                C31 the record is a dividend
  C32 there is no sale                   C33 there is no dividend
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, parse_date, parse_tax_year,
    record_dated_transaction, tax_year_report)


def held():
    """Return a portfolio that holds 10 VUSA at 8.00."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 8.0)
    return portfolio


def sale(**changes):
    """Return a valid sale of 4 VUSA at 12.00, with changes."""
    return dict({"type": "sell", "date": "2026-05-01", "symbol": "VUSA",
                 "quantity": 4, "price": 12.0}, **changes)


def dividend(**changes):
    """Return a valid dividend of 12.50 on VUSA, with changes."""
    return dict({"type": "dividend", "date": "2027-01-15",
                 "symbol": "VUSA", "amount": 12.5}, **changes)


def code(transaction):
    """Return the code of record_dated_transaction on a new portfolio."""
    return record_dated_transaction(held(), transaction)[0]


def report(*transactions, year=2026):
    """Return the result of tax_year_report after the transactions."""
    portfolio = held()
    for transaction in transactions:
        record_dated_transaction(portfolio, transaction)
    return tax_year_report(portfolio, year)


class TestParseDate(unittest.TestCase):
    def test_c1_true(self):
        self.assertEqual("DATE_INVALID", parse_date(None)[0])

    def test_c1_false_c2_true(self):
        self.assertEqual("DATE_INVALID", parse_date("May 1")[0])

    def test_c2_false_c3_true(self):
        self.assertEqual("DATE_INVALID", parse_date("1999-05-01")[0])

    def test_c3_false_c4_true(self):
        self.assertEqual("DATE_INVALID", parse_date("2101-05-01")[0])

    def test_c4_false(self):
        self.assertEqual("OK", parse_date("2026-05-01")[0])


class TestParseTaxYear(unittest.TestCase):
    def test_c5_true(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year(True)[0])

    def test_c5_false_c6_true_c7_true(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("tax")[0])

    def test_c7_false_c8_false(self):
        self.assertEqual("OK", parse_tax_year("2026")[0])

    def test_c8_true_c9_true(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("2026/28")[0])

    def test_c9_false(self):
        self.assertEqual("OK", parse_tax_year("2026/27")[0])

    def test_c6_false_c10_true(self):
        self.assertEqual("OK", parse_tax_year(2026)[0])

    def test_c10_false(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year(2026.0)[0])

    def test_c11_true(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year(1999)[0])

    def test_c11_false_c12_true(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year(2101)[0])

    def test_c12_false(self):
        self.assertEqual("OK", parse_tax_year(2100)[0])


class TestRecordDatedTransaction(unittest.TestCase):
    def test_c13_true(self):
        self.assertEqual(
            "NO_PORTFOLIO", record_dated_transaction(None, sale())[0])

    def test_c13_false_c14_true(self):
        self.assertEqual("TRANSACTION_INVALID", code("sell"))

    def test_c14_false_c15_false(self):
        self.assertEqual("TYPE_NOT_DATED", code(sale(type=3)))

    def test_c15_true_c16_true(self):
        self.assertEqual("TYPE_NOT_DATED", code(sale(type="buy")))

    def test_c16_false_c17_true(self):
        self.assertEqual("DATE_INVALID", code(sale(date="never")))

    def test_c17_false_c18_true_c19_true(self):
        self.assertEqual("PRICE_INVALID", code(sale(price="12")))

    def test_c19_false_c20_true(self):
        self.assertEqual("PRICE_INVALID", code(sale(price=0)))

    def test_c20_false_c21_false(self):
        self.assertEqual("OK", code(sale()))

    def test_c18_false_dividend_has_no_price_check(self):
        self.assertEqual("OK", code(dividend()))

    def test_c21_true(self):
        self.assertEqual("NOT_HELD", code(sale(symbol="AAPL")))

    def test_c22_true(self):
        self.assertEqual("INSUFFICIENT_QUANTITY", code(sale(quantity=11)))

    def test_c22_false_c23_true(self):
        portfolio = held()
        record_dated_transaction(portfolio, sale())
        self.assertEqual("sell", portfolio.transactions[0]["type"])

    def test_c23_false(self):
        portfolio = held()
        record_dated_transaction(portfolio, dividend())
        self.assertEqual("dividend", portfolio.transactions[0]["type"])


class TestTaxYearReport(unittest.TestCase):
    def test_c24_true(self):
        self.assertEqual("NO_PORTFOLIO", tax_year_report(None, 2026)[0])

    def test_c24_false_c25_true(self):
        self.assertEqual("TAX_YEAR_INVALID", report(year="x")[0])

    def test_c26_true(self):
        self.assertEqual(
            "NO_ACTIVITY", report(sale(date="2026-04-05"))[0])

    def test_c26_false_c27_true(self):
        self.assertEqual(
            "NO_ACTIVITY", report(sale(date="2027-04-06"))[0])

    def test_c27_false_c28_true_c29_true(self):
        self.assertEqual(16.0, report(sale())[1]["gains"])

    def test_c29_false_c30_true(self):
        self.assertEqual(8.0, report(sale(price=6.0))[1]["losses"])

    def test_c30_false(self):
        self.assertEqual(
            (0.0, 0.0), (report(sale(price=8.0))[1]["gains"],
                         report(sale(price=8.0))[1]["losses"]))

    def test_c28_false_c31_true(self):
        self.assertEqual(12.5, report(dividend())[1]["dividend_total"])

    def test_c31_false_c32_true_c33_true(self):
        portfolio = held()
        portfolio.transactions.append(
            {"date": "2026-06-01", "type": "gift", "symbol": "VUSA"})
        self.assertEqual("NO_ACTIVITY", tax_year_report(portfolio, 2026)[0])

    def test_c32_false(self):
        self.assertEqual("OK", report(sale())[0])

    def test_c32_true_c33_false(self):
        self.assertEqual("OK", report(dividend())[0])


if __name__ == "__main__":
    unittest.main()
