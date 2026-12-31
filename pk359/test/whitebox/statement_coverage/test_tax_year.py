"""White-box testing, technique: statement coverage (user story #16).

Tool: unittest, with coverage.py to measure. Functions under test:
parse_date, parse_tax_year, record_dated_transaction and tax_year_report.
There is one test for each path that reaches a statement the other tests do
not (each return, the leap-day check, the second-year check, the sale and
dividend records, the gain, the loss and the dividend rows), so every
statement of the four functions runs at least once.
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, parse_date, parse_tax_year,
    record_dated_transaction, tax_year_report)


def held(account="GIA"):
    """Return a portfolio that holds 10 VUSA at 8.00."""
    portfolio = Portfolio("Main", account, "GBP")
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


class ParseDateStatements(unittest.TestCase):
    def test_not_text(self):
        self.assertEqual(("DATE_INVALID", None), parse_date(None))

    def test_wrong_shape(self):
        self.assertEqual(("DATE_INVALID", None), parse_date("1 May 2026"))

    def test_year_out_of_range(self):
        self.assertEqual(("DATE_INVALID", None), parse_date("1999-05-01"))

    def test_day_not_in_the_month(self):
        self.assertEqual(("DATE_INVALID", None), parse_date("2026-02-30"))

    def test_real_date(self):
        self.assertEqual(("OK", "2026-05-01"), parse_date(" 2026-05-01"))


class ParseTaxYearStatements(unittest.TestCase):
    def test_bool(self):
        self.assertEqual(("TAX_YEAR_INVALID", None), parse_tax_year(True))

    def test_text_that_is_not_a_year(self):
        self.assertEqual(("TAX_YEAR_INVALID", None), parse_tax_year("last"))

    def test_second_year_that_is_wrong(self):
        self.assertEqual(("TAX_YEAR_INVALID", None),
                         parse_tax_year("2026/30"))

    def test_text_with_a_second_year(self):
        self.assertEqual(
            ("OK", ("2026/27", "2026-04-06", "2027-04-05")),
            parse_tax_year("2026-27"))

    def test_whole_number(self):
        self.assertEqual(
            ("OK", ("2026/27", "2026-04-06", "2027-04-05")),
            parse_tax_year(2026))

    def test_other_type(self):
        self.assertEqual(("TAX_YEAR_INVALID", None), parse_tax_year(None))

    def test_year_out_of_range(self):
        self.assertEqual(("TAX_YEAR_INVALID", None), parse_tax_year(1999))


class RecordStatements(unittest.TestCase):
    def test_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None),
                         record_dated_transaction(None, sale()))

    def test_transaction_not_a_dict(self):
        self.assertEqual(("TRANSACTION_INVALID", None),
                         record_dated_transaction(held(), "sell"))

    def test_type_that_is_not_text(self):
        self.assertEqual(("TYPE_NOT_DATED", None),
                         record_dated_transaction(held(), sale(type=1)))

    def test_type_that_is_not_dated(self):
        self.assertEqual(("TYPE_NOT_DATED", None),
                         record_dated_transaction(held(), sale(type="buy")))

    def test_date_that_is_not_valid(self):
        self.assertEqual(
            ("DATE_INVALID", None),
            record_dated_transaction(held(), sale(date="soon")))

    def test_price_that_is_not_valid(self):
        self.assertEqual(
            ("PRICE_INVALID", None),
            record_dated_transaction(held(), sale(price=0)))

    def test_symbol_not_held(self):
        self.assertEqual(
            ("NOT_HELD", None),
            record_dated_transaction(held(), sale(symbol="AAPL")))

    def test_transaction_that_cannot_be_applied(self):
        self.assertEqual(
            ("INSUFFICIENT_QUANTITY", None),
            record_dated_transaction(held(), sale(quantity=99)))

    def test_sale_is_kept(self):
        portfolio = held()
        self.assertEqual("OK", record_dated_transaction(portfolio, sale())[0])
        self.assertEqual(
            [{"date": "2026-05-01", "type": "sell", "symbol": "VUSA",
              "quantity": 4, "price": 12.0, "cost": 8.0}],
            portfolio.transactions)

    def test_dividend_is_kept(self):
        portfolio = held()
        self.assertEqual(
            "OK", record_dated_transaction(portfolio, dividend())[0])
        self.assertEqual(
            [{"date": "2027-01-15", "type": "dividend", "symbol": "VUSA",
              "amount": 12.5}], portfolio.transactions)


class TaxYearReportStatements(unittest.TestCase):
    def test_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None),
                         tax_year_report(None, 2026))

    def test_tax_year_that_is_not_valid(self):
        self.assertEqual(("TAX_YEAR_INVALID", None),
                         tax_year_report(held(), "next"))

    def test_nothing_in_the_year(self):
        self.assertEqual(("NO_ACTIVITY", None),
                         tax_year_report(held(), 2026))

    def test_a_record_outside_the_year_is_skipped(self):
        portfolio = held()
        record_dated_transaction(portfolio, sale(date="2026-04-05"))
        self.assertEqual(("NO_ACTIVITY", None),
                         tax_year_report(portfolio, 2026))

    def test_a_sale_with_a_gain(self):
        portfolio = held()
        record_dated_transaction(portfolio, sale())
        report = tax_year_report(portfolio, 2026)[1]
        self.assertEqual((16.0, 0.0, 16.0), (
            report["gains"], report["losses"], report["net_gain"]))

    def test_a_sale_with_a_loss(self):
        portfolio = held()
        record_dated_transaction(portfolio, sale(price=6.0))
        report = tax_year_report(portfolio, 2026)[1]
        self.assertEqual((0.0, 8.0, -8.0), (
            report["gains"], report["losses"], report["net_gain"]))

    def test_a_sale_with_no_gain_or_loss(self):
        portfolio = held()
        record_dated_transaction(portfolio, sale(price=8.0))
        report = tax_year_report(portfolio, 2026)[1]
        self.assertEqual((0.0, 0.0, 0.0), (
            report["gains"], report["losses"], report["net_gain"]))

    def test_a_dividend(self):
        portfolio = held()
        record_dated_transaction(portfolio, dividend())
        report = tax_year_report(portfolio, 2026)[1]
        self.assertEqual((12.5, [], True), (
            report["dividend_total"], report["sales"], report["taxable"]))

    def test_a_record_of_another_type_is_ignored(self):
        portfolio = held("ISA")
        portfolio.transactions.append(
            {"date": "2026-06-01", "type": "gift", "symbol": "VUSA"})
        record_dated_transaction(portfolio, dividend())
        report = tax_year_report(portfolio, 2026)[1]
        self.assertEqual((1, False), (
            len(report["dividends"]), report["taxable"]))


if __name__ == "__main__":
    unittest.main()
