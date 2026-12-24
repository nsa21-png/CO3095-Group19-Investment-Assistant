"""White-box testing, technique: statement coverage.

Tool: unittest, with coverage.py to measure. Function under test:
create_portfolio (user story #10). There is one test for each return
statement, so every statement in the function runs at least once.
"""

import unittest

from investment_assistant.portfolio import create_portfolio


class CreatePortfolioStatements(unittest.TestCase):
    def test_name_not_text(self):
        self.assertEqual(
            create_portfolio({}, 42, "GIA", "GBP", 30), ("NAME_NOT_TEXT", None)
        )

    def test_name_empty(self):
        self.assertEqual(
            create_portfolio({}, "  ", "GIA", "GBP", 30), ("NAME_EMPTY", None)
        )

    def test_name_too_long(self):
        self.assertEqual(
            create_portfolio({}, "N" * 31, "GIA", "GBP", 30),
            ("NAME_TOO_LONG", None),
        )

    def test_account_type_invalid(self):
        self.assertEqual(
            create_portfolio({}, "Main", "XYZ", "GBP", 30),
            ("ACCOUNT_TYPE_INVALID", None),
        )

    def test_currency_unsupported(self):
        self.assertEqual(
            create_portfolio({}, "Main", "GIA", "JPY", 30),
            ("CURRENCY_UNSUPPORTED", None),
        )

    def test_age_invalid(self):
        self.assertEqual(
            create_portfolio({}, "Main", "GIA", "GBP", "thirty"),
            ("AGE_INVALID", None),
        )

    def test_junior_account_for_an_adult(self):
        self.assertEqual(
            create_portfolio({}, "Kids", "JISA", "GBP", 25),
            ("JISA_ADULT", None),
        )

    def test_adult_account_for_a_child(self):
        self.assertEqual(
            create_portfolio({}, "Main", "ISA", "GBP", 10), ("UNDER_18", None)
        )

    def test_portfolio_limit(self):
        full = {"P" + str(i): None for i in range(10)}
        self.assertEqual(
            create_portfolio(full, "Main", "GIA", "GBP", 30),
            ("PORTFOLIO_LIMIT", None),
        )

    def test_duplicate_name_ignoring_case(self):
        portfolios = {}
        create_portfolio(portfolios, "Main", "GIA", "GBP", 30)
        self.assertEqual(
            create_portfolio(portfolios, "MAIN", "ISA", "GBP", 30),
            ("DUPLICATE_NAME", None),
        )

    def test_success_adds_the_portfolio(self):
        portfolios = {}
        code, portfolio = create_portfolio(
            portfolios, " Main ", "ISA", "GBP", 30
        )
        self.assertEqual(code, "OK")
        self.assertIs(portfolios["Main"], portfolio)
        self.assertEqual(
            (portfolio.name, portfolio.account_type, portfolio.base_currency),
            ("Main", "ISA", "GBP"),
        )
        self.assertEqual(portfolio.holdings, {})

    def test_junior_account_for_a_child_succeeds(self):
        self.assertEqual(
            create_portfolio({}, "Kids", "JISA", "GBP", 10)[0], "OK"
        )


if __name__ == "__main__":
    unittest.main()
