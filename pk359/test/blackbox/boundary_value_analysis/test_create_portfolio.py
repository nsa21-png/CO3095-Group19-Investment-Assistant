"""Black-box testing, technique: boundary value analysis.

Tool: unittest. Function under test: create_portfolio (user story #10).
Each test sits on, just below or just above a boundary stated in the
specification: name length 1 to 30, age 0 to 120, adult age 18,
and at most 10 portfolios.
"""

import unittest

from investment_assistant.portfolio import create_portfolio, MAX_PORTFOLIOS


def create(
    portfolios=None,
    name="Main",
    account_type="GIA",
    base_currency="GBP",
    holder_age=30,
):
    if portfolios is None:
        portfolios = {}
    return create_portfolio(
        portfolios, name, account_type, base_currency, holder_age
    )


class NameLengthBoundaries(unittest.TestCase):
    def test_empty_name_is_rejected(self):
        # Expected NAME_EMPTY: length 0 is just below the minimum of 1.
        self.assertEqual(create(name="")[0], "NAME_EMPTY")

    def test_blank_name_is_rejected(self):
        # Expected NAME_EMPTY: spaces strip down to length 0.
        self.assertEqual(create(name="   ")[0], "NAME_EMPTY")

    def test_one_character_name_is_accepted(self):
        # Expected OK: length 1 is the minimum.
        self.assertEqual(create(name="A")[0], "OK")

    def test_thirty_character_name_is_accepted(self):
        # Expected OK: length 30 is the maximum.
        self.assertEqual(create(name="A" * 30)[0], "OK")

    def test_thirty_one_character_name_is_rejected(self):
        # Expected NAME_TOO_LONG: length 31 is just above the maximum.
        self.assertEqual(create(name="A" * 31)[0], "NAME_TOO_LONG")

    def test_spaces_around_a_thirty_character_name_are_ignored(self):
        # Expected OK: the name is trimmed to 30 before the length check.
        self.assertEqual(create(name=" " + "A" * 30 + " ")[0], "OK")


class AgeBoundaries(unittest.TestCase):
    def test_age_minus_one_is_invalid(self):
        self.assertEqual(create(holder_age=-1)[0], "AGE_INVALID")

    def test_age_zero_is_valid_but_under_18_for_adult_account(self):
        self.assertEqual(create(holder_age=0)[0], "UNDER_18")

    def test_age_17_is_under_18_for_adult_account(self):
        self.assertEqual(create(holder_age=17)[0], "UNDER_18")

    def test_age_18_is_accepted_for_adult_account(self):
        self.assertEqual(create(holder_age=18)[0], "OK")

    def test_age_120_is_accepted(self):
        self.assertEqual(create(holder_age=120)[0], "OK")

    def test_age_121_is_invalid(self):
        self.assertEqual(create(holder_age=121)[0], "AGE_INVALID")

    def test_junior_account_accepts_age_zero(self):
        self.assertEqual(create(account_type="JISA", holder_age=0)[0], "OK")

    def test_junior_account_accepts_age_17(self):
        self.assertEqual(create(account_type="JISA", holder_age=17)[0], "OK")

    def test_junior_account_rejects_age_18(self):
        self.assertEqual(
            create(account_type="JISA", holder_age=18)[0], "JISA_ADULT"
        )

    def test_fractional_age_is_invalid(self):
        self.assertEqual(create(holder_age=30.5)[0], "AGE_INVALID")


class PortfolioCountBoundaries(unittest.TestCase):
    @staticmethod
    def existing(count):
        portfolios = {}
        for index in range(count):
            create_portfolio(portfolios, "P" + str(index), "GIA", "GBP", 30)
        return portfolios

    def test_ninth_existing_portfolio_still_allows_a_tenth(self):
        # Expected OK: 9 existing portfolios is just below the limit of 10.
        self.assertEqual(create(self.existing(MAX_PORTFOLIOS - 1))[0], "OK")

    def test_tenth_existing_portfolio_blocks_an_eleventh(self):
        # Expected PORTFOLIO_LIMIT: 10 existing portfolios is the limit.
        self.assertEqual(
            create(self.existing(MAX_PORTFOLIOS))[0], "PORTFOLIO_LIMIT"
        )


if __name__ == "__main__":
    unittest.main()
