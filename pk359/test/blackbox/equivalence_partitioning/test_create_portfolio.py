"""Black-box tests: equivalence partitioning.

Tool: unittest. Function under test: create_portfolio (user story #10).
Each input is split into classes that the specification treats the same
way. There is one test for each class, using one representative value.

Input       Valid classes                    Invalid classes
name        1 to 30 characters of text       not text; blank; over 30
account     GIA, ISA or SIPP; JISA           not a known account type
currency    GBP, USD or EUR                  not a supported currency
age         18 to 120 (adult accounts);      not a whole number; below 0;
            0 to 17 (JISA)                   above 120; under 18 with an
                                             adult account; 18 or over
                                             with a JISA
portfolios  fewer than 10 and name unused    10 already; name used (any
                                             letter case)
"""

import unittest

from investment_assistant.portfolio import Portfolio, create_portfolio


def existing(count):
    """Return count portfolios, named P0, P1 and so on."""
    return {
        "P" + str(i): Portfolio("P" + str(i), "GIA", "GBP")
        for i in range(count)
    }


class InvalidClasses(unittest.TestCase):
    """One representative for each invalid class. Nothing is created."""

    def check_error(self, code, portfolios, *arguments):
        """Expect the error code, no portfolio and no change."""
        before = dict(portfolios)
        result = create_portfolio(portfolios, *arguments)
        self.assertEqual((code, None), result)
        self.assertEqual(before, portfolios)

    def test_name_not_text(self):
        self.check_error("NAME_NOT_TEXT", {}, 123, "GIA", "GBP", 30)

    def test_name_blank(self):
        self.check_error("NAME_EMPTY", {}, "   ", "GIA", "GBP", 30)

    def test_name_over_30_characters(self):
        self.check_error("NAME_TOO_LONG", {}, "x" * 40, "GIA", "GBP", 30)

    def test_unknown_account_type(self):
        self.check_error("ACCOUNT_TYPE_INVALID", {}, "Main", "XYZ", "GBP", 30)

    def test_unsupported_currency(self):
        self.check_error(
            "CURRENCY_UNSUPPORTED", {}, "Main", "GIA", "JPY", 30)

    def test_age_not_a_whole_number(self):
        self.check_error("AGE_INVALID", {}, "Main", "GIA", "GBP", 30.5)

    def test_age_below_zero(self):
        self.check_error("AGE_INVALID", {}, "Main", "GIA", "GBP", -5)

    def test_age_above_120(self):
        self.check_error("AGE_INVALID", {}, "Main", "GIA", "GBP", 200)

    def test_adult_account_for_a_child(self):
        self.check_error("UNDER_18", {}, "Main", "ISA", "GBP", 10)

    def test_jisa_for_an_adult(self):
        self.check_error("JISA_ADULT", {}, "Main", "JISA", "GBP", 40)

    def test_portfolio_limit_reached(self):
        self.check_error(
            "PORTFOLIO_LIMIT", existing(10), "Main", "GIA", "GBP", 30)

    def test_name_already_used_in_another_letter_case(self):
        self.check_error(
            "DUPLICATE_NAME", {"Main": Portfolio("Main", "GIA", "GBP")},
            "MAIN", "GIA", "GBP", 30)


class ValidClasses(unittest.TestCase):
    """One representative for each valid class. A portfolio is created."""

    def check_created(self, stored_name, *arguments):
        """Expect OK and a portfolio stored under stored_name."""
        portfolios = existing(3)
        code, portfolio = create_portfolio(portfolios, *arguments)
        self.assertEqual("OK", code)
        self.assertIs(portfolios[stored_name], portfolio)
        self.assertEqual(4, len(portfolios))
        self.assertEqual(stored_name, portfolio.name)
        self.assertEqual(arguments[1], portfolio.account_type)
        self.assertEqual(arguments[2], portfolio.base_currency)
        self.assertEqual({}, portfolio.holdings)

    def test_adult_general_account(self):
        self.check_created("Main", "Main", "GIA", "GBP", 30)

    def test_adult_isa(self):
        self.check_created("Savings", "Savings", "ISA", "USD", 45)

    def test_adult_sipp(self):
        self.check_created("Pension", "Pension", "SIPP", "EUR", 60)

    def test_junior_isa_for_a_child(self):
        self.check_created("Kids", "Kids", "JISA", "GBP", 10)

    def test_name_is_trimmed(self):
        self.check_created("Main", "  Main  ", "GIA", "GBP", 30)


if __name__ == "__main__":
    unittest.main()
