"""White-box tests: branch coverage.

Tool: unittest, with coverage.py (--branch) to measure. Function under
test: create_portfolio (user story #10). Every decision is made true and
false at least once, so every branch is taken.

Decision                                    True   False
D1  name is not text                        B1     B2
D2  name is blank after trimming            B2     B3
D3  name is over 30 characters              B3     B4
D4  account type is not known               B4     B5
D5  currency is not supported               B5     B6
D6  age is not a whole number, or below 0,
    or above 120                            B6     B7
D7  account is a JISA                       B7     B9
D8  (JISA) age is 18 or over                B8     B7
D9  (other account) age is under 18         B9     B10
D10 10 portfolios already exist             B10    B11
D11 name already used, ignoring letter case B11    B12
"""

import unittest

from investment_assistant.portfolio import Portfolio, create_portfolio


def existing(count):
    """Return count portfolios, named P0, P1 and so on."""
    return {
        "P" + str(i): Portfolio("P" + str(i), "GIA", "GBP")
        for i in range(count)
    }


class TestBranches(unittest.TestCase):
    """One test for each numbered case."""

    def test_b1_name_not_text(self):
        """D1 true."""
        self.assertEqual(
            ("NAME_NOT_TEXT", None),
            create_portfolio({}, 5, "GIA", "GBP", 30))

    def test_b2_name_blank(self):
        """D1 false, D2 true."""
        self.assertEqual(
            ("NAME_EMPTY", None),
            create_portfolio({}, "  ", "GIA", "GBP", 30))

    def test_b3_name_too_long(self):
        """D2 false, D3 true."""
        self.assertEqual(
            ("NAME_TOO_LONG", None),
            create_portfolio({}, "n" * 31, "GIA", "GBP", 30))

    def test_b4_account_type_unknown(self):
        """D3 false, D4 true."""
        self.assertEqual(
            ("ACCOUNT_TYPE_INVALID", None),
            create_portfolio({}, "Main", "XYZ", "GBP", 30))

    def test_b5_currency_unsupported(self):
        """D4 false, D5 true."""
        self.assertEqual(
            ("CURRENCY_UNSUPPORTED", None),
            create_portfolio({}, "Main", "GIA", "JPY", 30))

    def test_b6_age_invalid(self):
        """D5 false, D6 true."""
        self.assertEqual(
            ("AGE_INVALID", None),
            create_portfolio({}, "Main", "GIA", "GBP", -1))

    def test_b7_jisa_branch(self):
        """D6 false, D7 true, D8 false: a JISA for a child goes on."""
        code, _ = create_portfolio({}, "Kids", "JISA", "GBP", 10)
        self.assertEqual("OK", code)

    def test_b8_jisa_for_an_adult(self):
        """D7 true, D8 true."""
        self.assertEqual(
            ("JISA_ADULT", None),
            create_portfolio({}, "Kids", "JISA", "GBP", 18))

    def test_b9_adult_account_for_a_child(self):
        """D7 false, D9 true."""
        self.assertEqual(
            ("UNDER_18", None),
            create_portfolio({}, "Main", "ISA", "GBP", 17))

    def test_b10_portfolio_limit(self):
        """D9 false (adult account goes on), D10 true."""
        self.assertEqual(
            ("PORTFOLIO_LIMIT", None),
            create_portfolio(existing(10), "Main", "ISA", "GBP", 18))

    def test_b11_duplicate_name(self):
        """D10 false, D11 true."""
        portfolios = {"Main": Portfolio("Main", "GIA", "GBP")}
        self.assertEqual(
            ("DUPLICATE_NAME", None),
            create_portfolio(portfolios, "main", "GIA", "GBP", 30))

    def test_b12_portfolio_created(self):
        """D11 false: the portfolio is created and stored."""
        portfolios = existing(9)
        code, portfolio = create_portfolio(
            portfolios, "Main", "SIPP", "EUR", 60)
        self.assertEqual("OK", code)
        self.assertIs(portfolios["Main"], portfolio)


if __name__ == "__main__":
    unittest.main()
