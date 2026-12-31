"""White-box tests: branch coverage (user story #16).

Tool: unittest, with coverage.py (--branch) to measure. Functions under
test: parse_date, parse_tax_year, record_dated_transaction and
tax_year_report. Every decision, including the loop and the try/except, is
made true and false at least once. Each case below is one test.

parse_date
  D1  the text is not text                    T: A1   F: A2
  D2  the text is not YYYY-MM-DD              T: A2   F: A3
  D3  the year is out of range                T: A3   F: A4
  D4  the date does not exist (except)        T: A4   F: A5
parse_tax_year
  D5  the value is a bool                     T: B1   F: B2
  D6  the value is text                       T: B2   F: B7
  D7  the text is not a year                  T: B2   F: B3
  D8  a second year is written and wrong      T: B4   F: B3
  D9  the value is a whole number             T: B7   F: B8
  D10 the year is out of range                T: B5   F: B6
record_dated_transaction
  D11 portfolio is None                       T: C1   F: C2
  D12 the transaction is not a dict           T: C2   F: C3
  D13 the type is text                        T: C4   F: C3
  D14 the type is not sell or dividend        T: C3   F: C4
  D15 the date is not valid                   T: C5   F: C6
  D16 a sale with a price that is not valid   T: C6   F: C7
  D17 the symbol is not found                 T: C7   F: C8
  D18 apply_transaction refuses               T: C8   F: C9
  D19 the transaction is a sale               T: C9   F: C10
tax_year_report
  D20 portfolio is None                       T: E1   F: E2
  D21 the tax year is not valid               T: E2   F: E3
  D22 (loop) there is another record          T: E3   F: E3
  D23 the record is outside the year          T: E4   F: E5
  D24 the record is a sale                    T: E5   F: E6
  D25 the gain is above 0                     T: E5   F: E7
  D26 the gain is below 0                     T: E7   F: E8
  D27 the record is a dividend                T: E6   F: E9
  D28 there is no sale and no dividend        T: E9   F: E10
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


class ParseDateBranches(unittest.TestCase):
    def test_a1_not_text(self):
        self.assertEqual("DATE_INVALID", parse_date(5)[0])

    def test_a2_wrong_shape(self):
        self.assertEqual("DATE_INVALID", parse_date("5 May")[0])

    def test_a3_year_out_of_range(self):
        self.assertEqual("DATE_INVALID", parse_date("2101-05-01")[0])
        self.assertEqual("DATE_INVALID", parse_date("1999-05-01")[0])

    def test_a4_date_that_does_not_exist(self):
        self.assertEqual("DATE_INVALID", parse_date("2026-06-31")[0])

    def test_a5_real_date(self):
        self.assertEqual("OK", parse_date("2026-06-30")[0])


class ParseTaxYearBranches(unittest.TestCase):
    def test_b1_bool(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year(False)[0])

    def test_b2_text_that_is_not_a_year(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("abc")[0])

    def test_b3_text_without_or_with_a_right_second_year(self):
        self.assertEqual("OK", parse_tax_year("2026")[0])
        self.assertEqual("OK", parse_tax_year("2026/27")[0])

    def test_b4_text_with_a_wrong_second_year(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("2026/29")[0])

    def test_b5_year_out_of_range(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year("2101")[0])
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year(1999)[0])

    def test_b6_year_in_range(self):
        self.assertEqual("OK", parse_tax_year(2100)[0])

    def test_b7_whole_number(self):
        self.assertEqual("OK", parse_tax_year(2026)[0])

    def test_b8_other_type(self):
        self.assertEqual("TAX_YEAR_INVALID", parse_tax_year(20.5)[0])


class RecordBranches(unittest.TestCase):
    def code(self, transaction, portfolio=None):
        return record_dated_transaction(
            portfolio or held(), transaction)[0]

    def test_c1_no_portfolio(self):
        self.assertEqual(
            "NO_PORTFOLIO", record_dated_transaction(None, sale())[0])

    def test_c2_transaction_not_a_dict(self):
        self.assertEqual("TRANSACTION_INVALID", self.code(["sell"]))

    def test_c3_type_not_dated(self):
        self.assertEqual("TYPE_NOT_DATED", self.code(sale(type="deposit")))
        self.assertEqual("TYPE_NOT_DATED", self.code(sale(type=None)))

    def test_c4_type_is_text_with_capitals_and_spaces(self):
        self.assertEqual("OK", self.code(sale(type=" Sell ")))

    def test_c5_date_not_valid(self):
        self.assertEqual("DATE_INVALID", self.code(sale(date="1 May")))

    def test_c6_sale_with_a_bad_price(self):
        self.assertEqual("PRICE_INVALID", self.code(sale(price=-2)))

    def test_c7_symbol_not_found(self):
        self.assertEqual("NOT_HELD", self.code(sale(symbol="AAPL")))

    def test_c8_refused_by_apply_transaction(self):
        self.assertEqual("INSUFFICIENT_QUANTITY",
                         self.code(sale(quantity=11)))

    def test_c9_sale_is_kept(self):
        portfolio = held()
        self.assertEqual("OK", self.code(sale(), portfolio))
        self.assertEqual(["sell"], [r["type"] for r in
                                    portfolio.transactions])

    def test_c10_dividend_is_kept(self):
        portfolio = held()
        self.assertEqual("OK", self.code(dividend(), portfolio))
        self.assertEqual(["dividend"], [r["type"] for r in
                                        portfolio.transactions])


class TaxYearReportBranches(unittest.TestCase):
    def logged(self, *transactions):
        portfolio = held()
        for transaction in transactions:
            record_dated_transaction(portfolio, transaction)
        return portfolio

    def test_e1_no_portfolio(self):
        self.assertEqual("NO_PORTFOLIO", tax_year_report(None, 2026)[0])

    def test_e2_tax_year_not_valid(self):
        self.assertEqual("TAX_YEAR_INVALID",
                         tax_year_report(held(), 2999)[0])

    def test_e3_loop_runs_0_1_and_2_times(self):
        self.assertEqual("NO_ACTIVITY", tax_year_report(held(), 2026)[0])
        one = self.logged(sale())
        self.assertEqual(1, len(tax_year_report(one, 2026)[1]["sales"]))
        two = self.logged(sale(), sale(date="2026-06-01"))
        self.assertEqual(2, len(tax_year_report(two, 2026)[1]["sales"]))

    def test_e4_record_outside_the_year(self):
        portfolio = self.logged(sale(date="2027-04-06"))
        self.assertEqual("NO_ACTIVITY", tax_year_report(portfolio, 2026)[0])

    def test_e5_sale_with_a_gain(self):
        report = tax_year_report(self.logged(sale()), 2026)[1]
        self.assertEqual(16.0, report["gains"])

    def test_e6_dividend(self):
        report = tax_year_report(self.logged(dividend()), 2026)[1]
        self.assertEqual(12.5, report["dividend_total"])

    def test_e7_sale_with_a_loss(self):
        report = tax_year_report(self.logged(sale(price=7.0)), 2026)[1]
        self.assertEqual(4.0, report["losses"])

    def test_e8_sale_with_no_gain_or_loss(self):
        report = tax_year_report(self.logged(sale(price=8.0)), 2026)[1]
        self.assertEqual((0.0, 0.0), (report["gains"], report["losses"]))

    def test_e9_record_of_another_type(self):
        portfolio = held()
        portfolio.transactions.append(
            {"date": "2026-06-01", "type": "gift", "symbol": "VUSA"})
        self.assertEqual("NO_ACTIVITY", tax_year_report(portfolio, 2026)[0])

    def test_e10_something_in_the_year(self):
        portfolio = self.logged(sale(), dividend())
        self.assertEqual("OK", tax_year_report(portfolio, 2026)[0])


if __name__ == "__main__":
    unittest.main()
