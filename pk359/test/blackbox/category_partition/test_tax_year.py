"""Black-box tests: category partition (user story #16).

Tool: unittest. The specifications are parse_date.txt, parse_tax_year.txt,
record_dated_transaction.txt and tax_year_report.txt, written in TSL (Test
Specification Language). The test frames in the .tsl files follow the TSL
rules: each [error] choice gets one frame of its own, and the other choices
are combined, with [property] and [if] selectors (for example, a price is
only chosen for a sale, a second year only for a pair of years, and the
sales choices only when there are records in the year). The frames were
made with a short script. Replace the .tsl files with the output of the
TSLgenerator tool if the course tool is available; the specifications are
written to be valid input for it.

Each test runs every frame of its function as a sub-test. The expected
results come from a small oracle in this file, written from the
specification and not from the code:
  parse_date                 14 frames: 2 errors and 12 valid
  parse_tax_year             35 frames: 2 errors and 33 valid
  record_dated_transaction   39 frames: 3 errors and 36 valid
  tax_year_report            34 frames: 2 errors and 32 valid
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, parse_date, parse_tax_year,
    record_dated_transaction, tax_year_report)


# PARSE_DATE-BEGIN
PARSE_DATE_FRAMES = [
    (1, True, {"Text": "not text"}),
    (2, True, {"Text": "wrong shape"}),
    (3, False,
     {"Text": "year month day", "Spaces": "none", "Year": "too early",
      "Day": "a real day"}),
    (4, False,
     {"Text": "year month day", "Spaces": "none", "Year": "too early",
      "Day": "not in the month"}),
    (5, False,
     {"Text": "year month day", "Spaces": "none", "Year": "in range",
      "Day": "a real day"}),
    (6, False,
     {"Text": "year month day", "Spaces": "none", "Year": "in range",
      "Day": "not in the month"}),
    (7, False,
     {"Text": "year month day", "Spaces": "none", "Year": "too late",
      "Day": "a real day"}),
    (8, False,
     {"Text": "year month day", "Spaces": "none", "Year": "too late",
      "Day": "not in the month"}),
    (9, False,
     {"Text": "year month day", "Spaces": "around it", "Year": "too early",
      "Day": "a real day"}),
    (10, False,
     {"Text": "year month day", "Spaces": "around it", "Year": "too early",
      "Day": "not in the month"}),
    (11, False,
     {"Text": "year month day", "Spaces": "around it", "Year": "in range",
      "Day": "a real day"}),
    (12, False,
     {"Text": "year month day", "Spaces": "around it", "Year": "in range",
      "Day": "not in the month"}),
    (13, False,
     {"Text": "year month day", "Spaces": "around it", "Year": "too late",
      "Day": "a real day"}),
    (14, False,
     {"Text": "year month day", "Spaces": "around it", "Year": "too late",
      "Day": "not in the month"}),
]
# PARSE_DATE-END

# PARSE_TAX_YEAR-BEGIN
PARSE_TAX_YEAR_FRAMES = [
    (1, True, {"Value": "not text or a number"}),
    (2, True, {"Value": "true or false"}),
    (3, False, {"Value": "whole number", "Start year": "too early"}),
    (4, False, {"Value": "whole number", "Start year": "in range"}),
    (5, False, {"Value": "whole number", "Start year": "too late"}),
    (6, False,
     {"Value": "year as text", "Spaces": "none", "Start year": "too early"}),
    (7, False,
     {"Value": "year as text", "Spaces": "none", "Start year": "in range"}),
    (8, False,
     {"Value": "year as text", "Spaces": "none", "Start year": "too late"}),
    (9, False,
     {"Value": "year as text", "Spaces": "around it",
      "Start year": "too early"}),
    (10, False,
     {"Value": "year as text", "Spaces": "around it",
      "Start year": "in range"}),
    (11, False,
     {"Value": "year as text", "Spaces": "around it",
      "Start year": "too late"}),
    (12, False,
     {"Value": "pair with slash", "Spaces": "none",
      "Second year": "the next year", "Start year": "too early"}),
    (13, False,
     {"Value": "pair with slash", "Spaces": "none",
      "Second year": "the next year", "Start year": "in range"}),
    (14, False,
     {"Value": "pair with slash", "Spaces": "none",
      "Second year": "the next year", "Start year": "too late"}),
    (15, False,
     {"Value": "pair with slash", "Spaces": "none",
      "Second year": "another year", "Start year": "too early"}),
    (16, False,
     {"Value": "pair with slash", "Spaces": "none",
      "Second year": "another year", "Start year": "in range"}),
    (17, False,
     {"Value": "pair with slash", "Spaces": "none",
      "Second year": "another year", "Start year": "too late"}),
    (18, False,
     {"Value": "pair with slash", "Spaces": "around it",
      "Second year": "the next year", "Start year": "too early"}),
    (19, False,
     {"Value": "pair with slash", "Spaces": "around it",
      "Second year": "the next year", "Start year": "in range"}),
    (20, False,
     {"Value": "pair with slash", "Spaces": "around it",
      "Second year": "the next year", "Start year": "too late"}),
    (21, False,
     {"Value": "pair with slash", "Spaces": "around it",
      "Second year": "another year", "Start year": "too early"}),
    (22, False,
     {"Value": "pair with slash", "Spaces": "around it",
      "Second year": "another year", "Start year": "in range"}),
    (23, False,
     {"Value": "pair with slash", "Spaces": "around it",
      "Second year": "another year", "Start year": "too late"}),
    (24, False,
     {"Value": "pair with dash", "Spaces": "none",
      "Second year": "the next year", "Start year": "too early"}),
    (25, False,
     {"Value": "pair with dash", "Spaces": "none",
      "Second year": "the next year", "Start year": "in range"}),
    (26, False,
     {"Value": "pair with dash", "Spaces": "none",
      "Second year": "the next year", "Start year": "too late"}),
    (27, False,
     {"Value": "pair with dash", "Spaces": "none",
      "Second year": "another year", "Start year": "too early"}),
    (28, False,
     {"Value": "pair with dash", "Spaces": "none",
      "Second year": "another year", "Start year": "in range"}),
    (29, False,
     {"Value": "pair with dash", "Spaces": "none",
      "Second year": "another year", "Start year": "too late"}),
    (30, False,
     {"Value": "pair with dash", "Spaces": "around it",
      "Second year": "the next year", "Start year": "too early"}),
    (31, False,
     {"Value": "pair with dash", "Spaces": "around it",
      "Second year": "the next year", "Start year": "in range"}),
    (32, False,
     {"Value": "pair with dash", "Spaces": "around it",
      "Second year": "the next year", "Start year": "too late"}),
    (33, False,
     {"Value": "pair with dash", "Spaces": "around it",
      "Second year": "another year", "Start year": "too early"}),
    (34, False,
     {"Value": "pair with dash", "Spaces": "around it",
      "Second year": "another year", "Start year": "in range"}),
    (35, False,
     {"Value": "pair with dash", "Spaces": "around it",
      "Second year": "another year", "Start year": "too late"}),
]
# PARSE_TAX_YEAR-END

# RECORD_DATED_TRANSACTION-BEGIN
RECORD_DATED_TRANSACTION_FRAMES = [
    (1, True, {"Portfolio": "missing"}),
    (2, True, {"Transaction": "not a dict"}),
    (3, True, {"Type": "another type"}),
    (4, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "above 0", "Symbol": "held",
      "Quantity": "within the units held"}),
    (5, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "above 0", "Symbol": "held",
      "Quantity": "more than the units held"}),
    (6, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "above 0", "Symbol": "not held",
      "Quantity": "within the units held"}),
    (7, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "above 0", "Symbol": "not held",
      "Quantity": "more than the units held"}),
    (8, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "0 or less", "Symbol": "held",
      "Quantity": "within the units held"}),
    (9, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "0 or less", "Symbol": "held",
      "Quantity": "more than the units held"}),
    (10, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "0 or less", "Symbol": "not held",
      "Quantity": "within the units held"}),
    (11, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "0 or less", "Symbol": "not held",
      "Quantity": "more than the units held"}),
    (12, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "not a number", "Symbol": "held",
      "Quantity": "within the units held"}),
    (13, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "not a number", "Symbol": "held",
      "Quantity": "more than the units held"}),
    (14, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "not a number", "Symbol": "not held",
      "Quantity": "within the units held"}),
    (15, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "a real date", "Price": "not a number", "Symbol": "not held",
      "Quantity": "more than the units held"}),
    (16, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "above 0", "Symbol": "held",
      "Quantity": "within the units held"}),
    (17, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "above 0", "Symbol": "held",
      "Quantity": "more than the units held"}),
    (18, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "above 0", "Symbol": "not held",
      "Quantity": "within the units held"}),
    (19, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "above 0", "Symbol": "not held",
      "Quantity": "more than the units held"}),
    (20, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "0 or less", "Symbol": "held",
      "Quantity": "within the units held"}),
    (21, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "0 or less", "Symbol": "held",
      "Quantity": "more than the units held"}),
    (22, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "0 or less", "Symbol": "not held",
      "Quantity": "within the units held"}),
    (23, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "0 or less", "Symbol": "not held",
      "Quantity": "more than the units held"}),
    (24, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "not a number", "Symbol": "held",
      "Quantity": "within the units held"}),
    (25, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "not a number", "Symbol": "held",
      "Quantity": "more than the units held"}),
    (26, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "not a number", "Symbol": "not held",
      "Quantity": "within the units held"}),
    (27, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "sell",
      "Date": "not a real date", "Price": "not a number", "Symbol": "not held",
      "Quantity": "more than the units held"}),
    (28, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "a real date", "Symbol": "held", "Amount": "above 0"}),
    (29, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "a real date", "Symbol": "held", "Amount": "0"}),
    (30, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "a real date", "Symbol": "not held", "Amount": "above 0"}),
    (31, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "a real date", "Symbol": "not held", "Amount": "0"}),
    (32, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "a real date", "Symbol": "the cash holding",
      "Amount": "above 0"}),
    (33, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "a real date", "Symbol": "the cash holding", "Amount": "0"}),
    (34, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "not a real date", "Symbol": "held", "Amount": "above 0"}),
    (35, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "not a real date", "Symbol": "held", "Amount": "0"}),
    (36, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "not a real date", "Symbol": "not held", "Amount": "above 0"}),
    (37, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "not a real date", "Symbol": "not held", "Amount": "0"}),
    (38, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "not a real date", "Symbol": "the cash holding",
      "Amount": "above 0"}),
    (39, False,
     {"Portfolio": "present", "Transaction": "a dict", "Type": "dividend",
      "Date": "not a real date", "Symbol": "the cash holding", "Amount": "0"}),
]
# RECORD_DATED_TRANSACTION-END

# TAX_YEAR_REPORT-BEGIN
TAX_YEAR_REPORT_FRAMES = [
    (1, True, {"Portfolio": "missing"}),
    (2, True, {"Tax year": "not valid"}),
    (3, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "none kept"}),
    (4, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "outside the year only"}),
    (5, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "none", "Dividends": "one"}),
    (6, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "none", "Dividends": "several"}),
    (7, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "a gain", "Dividends": "none"}),
    (8, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "a gain", "Dividends": "one"}),
    (9, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "a gain",
      "Dividends": "several"}),
    (10, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "a loss", "Dividends": "none"}),
    (11, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "a loss", "Dividends": "one"}),
    (12, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "a loss",
      "Dividends": "several"}),
    (13, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "no gain or loss",
      "Dividends": "none"}),
    (14, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "no gain or loss",
      "Dividends": "one"}),
    (15, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "no gain or loss",
      "Dividends": "several"}),
    (16, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "a gain and a loss",
      "Dividends": "none"}),
    (17, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "a gain and a loss",
      "Dividends": "one"}),
    (18, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "GIA",
      "Records": "some in the year", "Sales": "a gain and a loss",
      "Dividends": "several"}),
    (19, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "none kept"}),
    (20, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "outside the year only"}),
    (21, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "none", "Dividends": "one"}),
    (22, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "none", "Dividends": "several"}),
    (23, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "a gain", "Dividends": "none"}),
    (24, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "a gain", "Dividends": "one"}),
    (25, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "a gain",
      "Dividends": "several"}),
    (26, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "a loss", "Dividends": "none"}),
    (27, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "a loss", "Dividends": "one"}),
    (28, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "a loss",
      "Dividends": "several"}),
    (29, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "no gain or loss",
      "Dividends": "none"}),
    (30, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "no gain or loss",
      "Dividends": "one"}),
    (31, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "no gain or loss",
      "Dividends": "several"}),
    (32, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "a gain and a loss",
      "Dividends": "none"}),
    (33, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "a gain and a loss",
      "Dividends": "one"}),
    (34, False,
     {"Portfolio": "present", "Tax year": "valid", "Account": "ISA",
      "Records": "some in the year", "Sales": "a gain and a loss",
      "Dividends": "several"}),
]
# TAX_YEAR_REPORT-END


def date_text(choices):
    """Return the text that a valid frame of parse_date describes."""
    year = {"too early": "1999", "in range": "2026",
            "too late": "2101"}[choices["Year"]]
    day = {"a real day": "-04-06", "not in the month": "-02-30"}[
        choices["Day"]]
    text = year + day
    return "  " + text + " " if choices["Spaces"] == "around it" else text


def year_value(choices):
    """Return the value that a valid frame of parse_tax_year describes."""
    year = {"too early": 1999, "in range": 2026,
            "too late": 2101}[choices["Start year"]]
    kind = choices["Value"]
    if kind == "whole number":
        return year
    text = str(year)
    if kind != "year as text":
        second = (year + 1) % 100 if choices["Second year"] == (
            "the next year") else (year + 2) % 100
        text += ("/" if kind == "pair with slash" else "-") + "%02d" % second
    return " " + text + "  " if choices["Spaces"] == "around it" else text


def held_portfolio(with_cash):
    """Return a GBP portfolio that holds 10 VUSA at 8.00 (and 20 cash)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 8.0)
    if with_cash:
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 20, 1.0)
    return portfolio


def dated_expectation(choices):
    """Work out the code of a valid frame from the order of the checks:
    date, price (a sale), symbol, then quantity, cash and amount."""
    if choices["Date"] == "not a real date":
        return "DATE_INVALID"
    sell = choices["Type"] == "sell"
    if sell and choices["Price"] != "above 0":
        return "PRICE_INVALID"
    if choices["Symbol"] == "not held":
        return "NOT_HELD"
    if sell:
        return ("INSUFFICIENT_QUANTITY"
                if choices["Quantity"] == "more than the units held"
                else "OK")
    if choices["Symbol"] == "the cash holding":
        return "DIVIDEND_ON_CASH"
    return "OK" if choices["Amount"] == "above 0" else "AMOUNT_INVALID"


# Records for the "tax_year_report" frames: date, type, symbol, then
# quantity, price and average cost (a sale) or the amount (a dividend).
GAIN = ("2026-05-01", "sell", "VUSA", 4, 12.0, 8.0)
LOSS = ("2026-06-10", "sell", "AAPL", 2, 90.0, 100.0)
EVEN = ("2026-07-01", "sell", "GILT", 1, 5.0, 5.0)
SALES = {"none": [], "a gain": [GAIN], "a loss": [LOSS],
         "no gain or loss": [EVEN], "a gain and a loss": [LOSS, GAIN]}
DIVIDENDS = {
    "none": [], "one": [("2027-01-15", "dividend", "VUSA", 12.5)],
    "several": [("2027-01-15", "dividend", "VUSA", 12.5),
                ("2026-09-01", "dividend", "AAPL", 3.25)]}
OUTSIDE = [("2026-04-05", "sell", "VUSA", 1, 20.0, 8.0),
           ("2027-04-06", "dividend", "VUSA", 9.0)]


def record_of(event):
    """Return a record as record_dated_transaction keeps it."""
    if event[1] == "sell":
        return {"date": event[0], "type": "sell", "symbol": event[2],
                "quantity": event[3], "price": event[4], "cost": event[5]}
    return {"date": event[0], "type": "dividend", "symbol": event[2],
            "amount": event[3]}


def report_portfolio(choices):
    """Return a portfolio with the records that a valid frame describes."""
    portfolio = Portfolio("Main", choices["Account"], "GBP")
    if choices["Records"] == "outside the year only":
        events = OUTSIDE
    elif choices["Records"] == "some in the year":
        events = SALES[choices["Sales"]] + DIVIDENDS[choices["Dividends"]]
    else:
        events = []
    portfolio.transactions = [record_of(event) for event in events]
    return portfolio, events


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the frames."""

    def test_parse_date_frames(self):
        for number, error, choices in PARSE_DATE_FRAMES:
            with self.subTest(frame=number):
                if error:
                    text = 20260406 if "Text" in choices and (
                        choices["Text"] == "not text") else "6 April 2026"
                    self.assertEqual(("DATE_INVALID", None),
                                     parse_date(text))
                    continue
                valid = (choices["Year"] == "in range"
                         and choices["Day"] == "a real day")
                text = date_text(choices)
                expected = ("OK", text.strip()) if valid else (
                    "DATE_INVALID", None)
                self.assertEqual(expected, parse_date(text))

    def test_parse_tax_year_frames(self):
        for number, error, choices in PARSE_TAX_YEAR_FRAMES:
            with self.subTest(frame=number):
                if error:
                    value = None if choices["Value"] == (
                        "not text or a number") else True
                    self.assertEqual(("TAX_YEAR_INVALID", None),
                                     parse_tax_year(value))
                    continue
                valid = (choices["Start year"] == "in range"
                         and choices.get("Second year") != "another year")
                expected = ("OK", ("2026/27", "2026-04-06", "2027-04-05")
                            ) if valid else ("TAX_YEAR_INVALID", None)
                self.assertEqual(expected,
                                 parse_tax_year(year_value(choices)))

    def test_record_dated_transaction_frames(self):
        for number, error, choices in RECORD_DATED_TRANSACTION_FRAMES:
            with self.subTest(frame=number):
                if error:
                    self.check_dated_error(choices)
                    continue
                self.check_dated_frame(choices)

    def check_dated_error(self, choices):
        """The frames with one [error] choice."""
        sale = {"type": "sell", "date": "2026-05-01", "symbol": "VUSA",
                "quantity": 4, "price": 12.0}
        if "Portfolio" in choices:
            self.assertEqual(("NO_PORTFOLIO", None),
                             record_dated_transaction(None, sale))
            return
        portfolio = held_portfolio(False)
        if "Transaction" in choices:
            self.assertEqual(("TRANSACTION_INVALID", None),
                             record_dated_transaction(portfolio, "sell"))
        else:
            self.assertEqual(
                ("TYPE_NOT_DATED", None),
                record_dated_transaction(portfolio, dict(sale, type="buy")))
        self.assertEqual([], portfolio.transactions)

    def check_dated_frame(self, choices):
        """The frames made of valid choices."""
        sell = choices["Type"] == "sell"
        portfolio = held_portfolio(
            choices["Symbol"] == "the cash holding")
        symbol = {"held": "VUSA", "not held": "NOPE",
                  "the cash holding": "CASH"}[choices["Symbol"]]
        transaction = {
            "type": choices["Type"], "symbol": symbol,
            "date": "2026-05-01" if choices["Date"] == "a real date"
            else "2026-02-30"}
        if sell:
            transaction["price"] = {"above 0": 12.0, "0 or less": 0,
                                    "not a number": "12"}[choices["Price"]]
            transaction["quantity"] = (
                4 if choices["Quantity"] == "within the units held" else 11)
        else:
            transaction["amount"] = 5.0 if choices["Amount"] == (
                "above 0") else 0
        before = {k: (h.quantity, h.average_cost)
                  for k, h in portfolio.holdings.items()}
        code, holding = record_dated_transaction(portfolio, transaction)
        self.assertEqual(dated_expectation(choices), code)
        if code != "OK":
            self.assertIsNone(holding)
            self.assertEqual([], portfolio.transactions)
            self.assertEqual(before, {
                k: (h.quantity, h.average_cost)
                for k, h in portfolio.holdings.items()})
        elif sell:
            self.assertEqual(6, holding.quantity)
            self.assertEqual([{
                "date": "2026-05-01", "type": "sell", "symbol": "VUSA",
                "quantity": 4, "price": 12.0, "cost": 8.0}],
                portfolio.transactions)
        else:
            self.assertEqual("CASH", holding.symbol)
            self.assertEqual([{
                "date": "2026-05-01", "type": "dividend", "symbol": "VUSA",
                "amount": 5.0}], portfolio.transactions)

    def test_tax_year_report_frames(self):
        for number, error, choices in TAX_YEAR_REPORT_FRAMES:
            with self.subTest(frame=number):
                if error:
                    if "Portfolio" in choices:
                        self.assertEqual(("NO_PORTFOLIO", None),
                                         tax_year_report(None, "2026/27"))
                    else:
                        self.assertEqual(
                            ("TAX_YEAR_INVALID", None),
                            tax_year_report(
                                Portfolio("Main", "GIA", "GBP"), "2026/99"))
                    continue
                portfolio, events = report_portfolio(choices)
                code, report = tax_year_report(portfolio, "2026/27")
                if choices["Records"] != "some in the year":
                    self.assertEqual(("NO_ACTIVITY", None), (code, report))
                    continue
                self.assertEqual("OK", code)
                self.check_report(choices, events, report)

    def check_report(self, choices, events, report):
        """Compare a report with the amounts worked out from the events."""
        sales = sorted((e for e in events if e[1] == "sell"),
                       key=lambda e: (e[0], e[2]))
        dividends = sorted((e for e in events if e[1] == "dividend"),
                           key=lambda e: (e[0], e[2]))
        gains = [(e[4] - e[5]) * e[3] for e in sales]
        self.assertEqual(
            ("2026/27", "2026-04-06", "2027-04-05", "GBP"),
            (report["tax_year"], report["start"], report["end"],
             report["currency"]))
        self.assertEqual(choices["Account"], report["account_type"])
        self.assertEqual(choices["Account"] == "GIA", report["taxable"])
        self.assertEqual([s[2] for s in sales],
                         [row["symbol"] for row in report["sales"]])
        self.assertEqual(gains, [row["gain"] for row in report["sales"]])
        self.assertEqual(sum(g for g in gains if g > 0), report["gains"])
        self.assertEqual(-sum(g for g in gains if g < 0), report["losses"])
        self.assertEqual(sum(gains), report["net_gain"])
        self.assertEqual([d[2] for d in dividends],
                         [row["symbol"] for row in report["dividends"]])
        self.assertEqual(sum(d[3] for d in dividends),
                         report["dividend_total"])


if __name__ == "__main__":
    unittest.main()
