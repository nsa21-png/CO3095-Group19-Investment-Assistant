"""White-box tests: condition testing.

Tool: unittest. Every single condition in create_portfolio is made true
and false, including each part of the one combined decision (age). In the
tests the other conditions are held at values that let the function reach
the one being tested.

Condition                         True case   False case
C1  name is not text              T1          T3
C2  name is blank                 T2          T3
C3  name is over 30 characters    T4          T3
C4  account type is not known     T5          T3
C5  currency is not supported     T6          T3
C6  age is not a whole number     T7          T3
C7  age is below 0                T8          T3
C8  age is above 120              T9          T3
C9  account is a JISA             T10         T3
C10 JISA and age is 18 or over    T11         T10
C11 other account, age under 18   T12         T3
C12 10 portfolios already exist   T13         T3
C13 name already used             T14         T3
"""

import unittest

from investment_assistant.portfolio import Portfolio, create_portfolio


def existing(count):
    """Return count portfolios, named P0, P1 and so on."""
    return {
        "P" + str(i): Portfolio("P" + str(i), "GIA", "GBP")
        for i in range(count)
    }


class TestConditions(unittest.TestCase):
    """Each test makes the conditions listed true or false."""

    def code(self, portfolios, *inputs):
        """Return only the code from create_portfolio."""
        return create_portfolio(portfolios, *inputs)[0]

    def test_t1_name_not_text(self):
        """C1 true."""
        self.assertEqual(
            "NAME_NOT_TEXT", self.code({}, None, "GIA", "GBP", 30))

    def test_t2_name_blank(self):
        """C1 false, C2 true."""
        self.assertEqual("NAME_EMPTY", self.code({}, "", "GIA", "GBP", 30))

    def test_t3_everything_false(self):
        """C1 to C9 and C11 to C13 false: the portfolio is created."""
        self.assertEqual("OK", self.code({}, "Main", "GIA", "GBP", 30))

    def test_t4_name_too_long(self):
        """C3 true."""
        self.assertEqual(
            "NAME_TOO_LONG", self.code({}, "n" * 31, "GIA", "GBP", 30))

    def test_t5_account_type_unknown(self):
        """C4 true."""
        self.assertEqual(
            "ACCOUNT_TYPE_INVALID", self.code({}, "Main", "ABC", "GBP", 30))

    def test_t6_currency_unsupported(self):
        """C5 true."""
        self.assertEqual(
            "CURRENCY_UNSUPPORTED", self.code({}, "Main", "GIA", "CHF", 30))

    def test_t7_age_not_whole(self):
        """C6 true: the other two age conditions are not reached."""
        self.assertEqual(
            "AGE_INVALID", self.code({}, "Main", "GIA", "GBP", "30"))

    def test_t8_age_below_zero(self):
        """C6 false, C7 true."""
        self.assertEqual(
            "AGE_INVALID", self.code({}, "Main", "GIA", "GBP", -1))

    def test_t9_age_above_120(self):
        """C6 false, C7 false, C8 true."""
        self.assertEqual(
            "AGE_INVALID", self.code({}, "Main", "GIA", "GBP", 121))

    def test_t10_jisa_for_a_child(self):
        """C9 true, C10 false."""
        self.assertEqual("OK", self.code({}, "Kids", "JISA", "GBP", 17))

    def test_t11_jisa_for_an_adult(self):
        """C9 true, C10 true."""
        self.assertEqual(
            "JISA_ADULT", self.code({}, "Kids", "JISA", "GBP", 18))

    def test_t12_adult_account_for_a_child(self):
        """C9 false, C11 true."""
        self.assertEqual("UNDER_18", self.code({}, "Main", "SIPP", "GBP", 0))

    def test_t13_portfolio_limit(self):
        """C12 true."""
        self.assertEqual(
            "PORTFOLIO_LIMIT",
            self.code(existing(10), "Main", "GIA", "GBP", 30))

    def test_t14_name_already_used(self):
        """C13 true."""
        self.assertEqual(
            "DUPLICATE_NAME",
            self.code(existing(1), "p0", "GIA", "GBP", 30))


if __name__ == "__main__":
    unittest.main()
