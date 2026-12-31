"""Black-box tests: random testing (user story #16).

Tool: unittest with Python's random module. Dates, tax years, sales and
dividends are generated from a fixed seed, so every run is the same. The
tests check properties that must hold for every input: nothing raises, a
refused record changes nothing, a kept record is found in exactly the tax
year that holds its date, the totals add up, and the report does not
depend on the order in which the records were made.
"""

import datetime
import random
import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, parse_date, parse_tax_year,
    record_dated_transaction, tax_year_report)

SEED = 3591
RUNS = 400
JUNK = [None, "", "x", 0, -3, 2026.5, True, [], {}, float("nan"),
        float("inf"), "2026-02-30", "26-04-06", " ", "2026/27/28"]
SYMBOLS = ["VUSA", "AAPL", "GILT", "TSLA"]


def tax_year_of(day):
    """Return the year in which the tax year of a date starts."""
    return day.year if day >= datetime.date(day.year, 4, 6) else day.year - 1


class TestRandom(unittest.TestCase):
    def setUp(self):
        self.random = random.Random(SEED)

    def random_day(self):
        """Return a date in 2023 to 2028."""
        return datetime.date(2023, 1, 1) + datetime.timedelta(
            days=self.random.randint(0, 6 * 365))

    def portfolio(self):
        """Return a portfolio with a lot of every symbol."""
        portfolio = Portfolio("Main", self.random.choice(
            ["GIA", "ISA", "SIPP", "JISA"]), "GBP")
        for symbol in SYMBOLS:
            portfolio.holdings[symbol] = Holding(
                symbol, "stock", 100000, round(
                    self.random.uniform(0.5, 400), 4))
        return portfolio

    def random_event(self):
        """Return a sale or dividend that the portfolio can take."""
        base = {"date": self.random_day().isoformat(),
                "symbol": self.random.choice(SYMBOLS)}
        if self.random.random() < 0.6:
            return dict(base, type="sell", price=round(
                self.random.uniform(0.01, 500), 4), quantity=round(
                    self.random.uniform(0.01, 50), 4))
        return dict(base, type="dividend", amount=round(
            self.random.uniform(0.01, 300), 4))

    def test_parse_date_agrees_with_the_datetime_module(self):
        for _ in range(RUNS):
            year = self.random.randint(1990, 2110)
            text = "%04d-%02d-%02d" % (
                year, self.random.randint(0, 13), self.random.randint(0, 32))
            try:
                datetime.date.fromisoformat(text)
                real = 2000 <= year <= 2100
            except ValueError:
                real = False
            expected = ("OK", text) if real else ("DATE_INVALID", None)
            self.assertEqual(expected, parse_date(text), text)

    def test_parse_date_never_raises(self):
        for _ in range(RUNS):
            value = self.random.choice(JUNK + [
                "".join(self.random.choice("0123456789-/ ")
                        for _ in range(self.random.randint(0, 14)))])
            code, date = parse_date(value)
            self.assertIn(code, ("OK", "DATE_INVALID"))
            self.assertEqual(code == "OK", date is not None)

    def test_parse_tax_year_gives_6_april_to_5_april(self):
        for _ in range(RUNS):
            year = self.random.randint(1990, 2110)
            written = self.random.choice([
                year, str(year),
                "%d/%02d" % (year, (year + 1) % 100),
                "%d-%02d" % (year, (year + 1) % 100)])
            code, span = parse_tax_year(written)
            if 2000 <= year <= 2100:
                self.assertEqual(
                    ("OK", ("%d/%02d" % (year, (year + 1) % 100),
                            "%d-04-06" % year, "%d-04-05" % (year + 1))),
                    (code, span), written)
            else:
                self.assertEqual(("TAX_YEAR_INVALID", None), (code, span))

    def test_parse_tax_year_refuses_a_wrong_second_year(self):
        for _ in range(RUNS):
            year = self.random.randint(2000, 2100)
            second = self.random.choice(
                [n for n in range(100) if n != (year + 1) % 100])
            self.assertEqual(
                ("TAX_YEAR_INVALID", None),
                parse_tax_year("%d/%02d" % (year, second)))

    def test_parse_tax_year_never_raises(self):
        for _ in range(RUNS):
            value = self.random.choice(JUNK + [
                "".join(self.random.choice("0123456789-/ ")
                        for _ in range(self.random.randint(0, 9)))])
            code, span = parse_tax_year(value)
            self.assertIn(code, ("OK", "TAX_YEAR_INVALID"))
            self.assertEqual(code == "OK", span is not None)

    def test_a_refused_record_changes_nothing(self):
        for _ in range(RUNS):
            portfolio = self.portfolio()
            event = self.random_event()
            field = self.random.choice(sorted(event))
            event[field] = self.random.choice(JUNK)
            before = {k: (h.quantity, h.average_cost)
                      for k, h in portfolio.holdings.items()}
            code, holding = record_dated_transaction(portfolio, event)
            if code == "OK":
                continue
            self.assertIsNone(holding)
            self.assertEqual([], portfolio.transactions)
            self.assertEqual(before, {
                k: (h.quantity, h.average_cost)
                for k, h in portfolio.holdings.items()})

    def test_every_kept_record_is_in_exactly_one_tax_year(self):
        for _ in range(RUNS // 4):
            portfolio = self.portfolio()
            kept = []
            for _ in range(self.random.randint(1, 12)):
                event = self.random_event()
                if record_dated_transaction(portfolio, event)[0] == "OK":
                    kept.append(event)
            self.assertEqual(len(kept), len(portfolio.transactions))
            seen = 0
            for year in range(2022, 2029):
                code, report = tax_year_report(portfolio, year)
                if code == "OK":
                    seen += len(report["sales"]) + len(report["dividends"])
            self.assertEqual(len(kept), seen)

    def test_the_dates_in_a_report_are_inside_its_tax_year(self):
        for _ in range(RUNS // 4):
            portfolio = self.portfolio()
            for _ in range(self.random.randint(1, 12)):
                record_dated_transaction(portfolio, self.random_event())
            year = self.random.randint(2022, 2028)
            code, report = tax_year_report(portfolio, year)
            if code != "OK":
                continue
            for row in report["sales"] + report["dividends"]:
                self.assertEqual(year, tax_year_of(
                    datetime.date.fromisoformat(row["date"])))

    def test_the_totals_add_up(self):
        for _ in range(RUNS // 4):
            portfolio = self.portfolio()
            for _ in range(self.random.randint(1, 15)):
                record_dated_transaction(portfolio, self.random_event())
            for year in range(2023, 2029):
                code, report = tax_year_report(portfolio, year)
                if code != "OK":
                    continue
                gains = [row["gain"] for row in report["sales"]]
                self.assertAlmostEqual(
                    sum(g for g in gains if g > 0), report["gains"], 6)
                self.assertAlmostEqual(
                    -sum(g for g in gains if g < 0), report["losses"], 6)
                self.assertAlmostEqual(
                    report["gains"] - report["losses"],
                    report["net_gain"], 2)
                self.assertAlmostEqual(
                    sum(row["amount"] for row in report["dividends"]),
                    report["dividend_total"], 2)
                for row in report["sales"]:
                    self.assertAlmostEqual(
                        row["proceeds"] - row["cost"], row["gain"], 2)
                self.assertGreaterEqual(report["gains"], 0)
                self.assertGreaterEqual(report["losses"], 0)

    def test_rows_are_in_date_and_symbol_order(self):
        for _ in range(RUNS // 4):
            portfolio = self.portfolio()
            for _ in range(self.random.randint(1, 15)):
                record_dated_transaction(portfolio, self.random_event())
            for year in range(2023, 2029):
                report = tax_year_report(portfolio, year)[1]
                if report is None:
                    continue
                for rows in (report["sales"], report["dividends"]):
                    keys = [(row["date"], row["symbol"]) for row in rows]
                    self.assertEqual(sorted(keys), keys)

    def test_the_order_of_the_records_does_not_change_the_report(self):
        for _ in range(RUNS // 4):
            portfolio = self.portfolio()
            for _ in range(self.random.randint(2, 12)):
                record_dated_transaction(portfolio, self.random_event())
            shuffled = Portfolio("Main", portfolio.account_type, "GBP")
            shuffled.transactions = list(portfolio.transactions)
            self.random.shuffle(shuffled.transactions)
            for year in range(2023, 2029):
                self.assertEqual(tax_year_report(portfolio, year),
                                 tax_year_report(shuffled, year))

    def test_the_report_does_not_change_the_portfolio(self):
        for _ in range(RUNS // 4):
            portfolio = self.portfolio()
            for _ in range(self.random.randint(1, 10)):
                record_dated_transaction(portfolio, self.random_event())
            before = (list(map(dict, portfolio.transactions)),
                      {k: (h.quantity, h.average_cost)
                       for k, h in portfolio.holdings.items()})
            tax_year_report(portfolio, self.random.randint(2022, 2028))
            self.assertEqual(before, (
                list(map(dict, portfolio.transactions)),
                {k: (h.quantity, h.average_cost)
                 for k, h in portfolio.holdings.items()}))

    def test_wrapper_accounts_are_not_taxable(self):
        for _ in range(RUNS // 4):
            portfolio = self.portfolio()
            record_dated_transaction(portfolio, dict(
                self.random_event(), date="2026-06-01"))
            report = tax_year_report(portfolio, 2026)[1]
            if report is not None:
                self.assertEqual(portfolio.account_type == "GIA",
                                 report["taxable"])


if __name__ == "__main__":
    unittest.main()
