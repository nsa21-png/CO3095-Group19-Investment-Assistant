"""White-box tests: loop testing.

Tool: unittest. update_prices loops over the prices it is given, and
parse_prices_csv loops over the rows of the file. load_prices_csv has no
loop of its own. The standard simple-loop set is applied to each loop: 0, 1,
2, m, n - 1, n and n + 1 passes.

Loop 1 (update_prices): one pass for each price. A portfolio holds at most 50
        symbols, so n = 50 and m = 25. The 51st price can only be for a
        symbol that is not held.
Loop 2 (parse_prices_csv): one pass for each row after the header. At most
        1,000 rows are read, so n = 1000 and m = 500. Row 1001 is refused.
Blank lines are a loop pass too, and a bad row can be the first, a middle or
the last pass. Those are tested as well.
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, parse_prices_csv, update_prices)


def holder(count):
    """Return a portfolio that holds `count` stocks, S0, S1 and so on."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for index in range(count):
        portfolio.holdings["S" + str(index)] = Holding(
            "S" + str(index), "stock", 1, 1.0)
    return portfolio


def table(passes):
    """Return prices for the first `passes` symbols."""
    return {"S" + str(index): index + 1.5 for index in range(passes)}


def rows(passes):
    """Return the text of a CSV file with `passes` rows."""
    return "symbol,price\n" + "".join(
        "S%d,%d\n" % (index, index + 1) for index in range(passes))


class UpdatePricesLoop(unittest.TestCase):
    def test_1_2_25_49_and_50_prices_are_set(self):
        for passes in (1, 2, 25, 49, 50):
            with self.subTest(passes=passes):
                portfolio = holder(50)
                self.assertEqual(
                    ("OK", passes), update_prices(portfolio, table(passes)))
                self.assertEqual(table(passes), portfolio.prices)

    def test_0_passes_is_refused(self):
        portfolio = holder(50)
        self.assertEqual(
            ("PRICES_INVALID", 0), update_prices(portfolio, {}))
        self.assertEqual({}, portfolio.prices)

    def test_the_51st_price_is_for_a_symbol_that_is_not_held(self):
        portfolio = holder(50)
        prices = table(51)
        self.assertEqual(
            ("NOT_HELD", 0), update_prices(portfolio, prices))
        self.assertEqual({}, portfolio.prices)

    def test_the_51st_price_is_skipped_when_skipping_is_on(self):
        portfolio = holder(50)
        self.assertEqual(
            ("OK", 50), update_prices(portfolio, table(51), True))
        self.assertEqual(table(50), portfolio.prices)

    def test_a_bad_price_in_the_first_middle_or_last_pass(self):
        for position in (0, 24, 49):
            with self.subTest(position=position):
                portfolio = holder(50)
                prices = table(50)
                prices["S" + str(position)] = 0
                self.assertEqual(
                    ("PRICE_INVALID", 0), update_prices(portfolio, prices))
                self.assertEqual({}, portfolio.prices)


class ParseRowsLoop(unittest.TestCase):
    def test_1_2_500_999_and_1000_rows_are_read(self):
        for passes in (1, 2, 500, 999, 1000):
            with self.subTest(passes=passes):
                code, prices = parse_prices_csv(rows(passes))
                self.assertEqual(("OK", passes), (code, len(prices)))
                self.assertEqual(
                    float(passes), prices["S" + str(passes - 1)])

    def test_0_rows(self):
        self.assertEqual(("CSV_NO_PRICES", {}), parse_prices_csv(rows(0)))

    def test_row_1001_is_refused(self):
        self.assertEqual(("TOO_MANY_ROWS", {}), parse_prices_csv(rows(1001)))

    def test_blank_lines_do_not_count_as_rows(self):
        text = rows(1000) + "\n" * 50
        code, prices = parse_prices_csv(text)
        self.assertEqual(("OK", 1000), (code, len(prices)))

    def test_a_bad_row_in_the_first_middle_or_last_pass(self):
        for position in (1, 500, 1000):
            with self.subTest(position=position):
                lines = rows(1000).splitlines()
                lines[position] = "S%d,bad" % (position - 1)
                self.assertEqual(
                    ("PRICE_INVALID:%d" % (position + 1), {}),
                    parse_prices_csv("\n".join(lines)))

    def test_the_error_names_the_line_after_blank_lines(self):
        text = "\n\nsymbol,price\n\nA,1\n\nB,x\n"
        self.assertEqual(("PRICE_INVALID:7", {}), parse_prices_csv(text))


if __name__ == "__main__":
    unittest.main()
