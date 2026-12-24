"""Black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated from a
fixed seed, so every run is the same. The tests check properties that must
hold for every input, not single expected values.
"""

import random
import string
import unittest

from investment_assistant.portfolio import Portfolio, create_portfolio

SEED = 359
RUNS = 300
CODES = {
    "OK", "NAME_NOT_TEXT", "NAME_EMPTY", "NAME_TOO_LONG",
    "ACCOUNT_TYPE_INVALID", "CURRENCY_UNSUPPORTED", "AGE_INVALID",
    "JISA_ADULT", "UNDER_18", "PORTFOLIO_LIMIT", "DUPLICATE_NAME",
}


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def random_name(self, longest=30):
        """Return a name of 1 to longest letters and digits."""
        length = self.random.randint(1, longest)
        return "".join(
            self.random.choice(string.ascii_letters + string.digits)
            for _ in range(length))

    def random_existing(self, count):
        """Return count portfolios with random distinct names."""
        names = set()
        while len(names) < count:
            names.add("P" + self.random_name(10))
        return {name: Portfolio(name, "GIA", "GBP") for name in names}

    def random_valid_inputs(self):
        """Return (portfolios, name, account, currency, age) that is valid."""
        account = self.random.choice(["GIA", "ISA", "SIPP", "JISA"])
        if account == "JISA":
            age = self.random.randint(0, 17)
        else:
            age = self.random.randint(18, 120)
        currency = self.random.choice(["GBP", "USD", "EUR"])
        portfolios = self.random_existing(self.random.randint(0, 9))
        name = "N" + self.random_name(20)
        return portfolios, name, account, currency, age

    def test_valid_inputs_always_create_a_portfolio(self):
        """Expected: OK, one more portfolio, stored under its name."""
        for _ in range(RUNS):
            portfolios, name, account, currency, age = (
                self.random_valid_inputs())
            count = len(portfolios)
            with self.subTest(name=name, account=account, age=age):
                code, portfolio = create_portfolio(
                    portfolios, name, account, currency, age)
                self.assertEqual("OK", code)
                self.assertEqual(count + 1, len(portfolios))
                self.assertIs(portfolios[name], portfolio)
                self.assertEqual(
                    (account, currency), (portfolio.account_type,
                                          portfolio.base_currency))

    def test_any_input_gives_a_known_code_and_a_consistent_result(self):
        """Expected: a known code. An error leaves portfolios unchanged."""
        names = [self.random_name(40), "   ", 5, None, 2.5, ["a"]]
        accounts = ["GIA", "ISA", "SIPP", "JISA", "XYZ", "", None, 7]
        currencies = ["GBP", "USD", "EUR", "JPY", "", None]
        ages = [-10, -1, 0, 5, 17, 18, 50, 120, 121, 300, 30.5, "30", None]
        for _ in range(RUNS):
            portfolios = self.random_existing(self.random.randint(0, 10))
            before = dict(portfolios)
            inputs = (
                self.random.choice(names), self.random.choice(accounts),
                self.random.choice(currencies), self.random.choice(ages))
            with self.subTest(inputs=inputs):
                code, portfolio = create_portfolio(portfolios, *inputs)
                self.assertIn(code, CODES)
                if code == "OK":
                    self.assertIn(portfolio, portfolios.values())
                    self.assertEqual(len(before) + 1, len(portfolios))
                else:
                    self.assertIsNone(portfolio)
                    self.assertEqual(before, portfolios)

    def test_names_over_30_characters_are_rejected(self):
        """Expected: NAME_TOO_LONG, whatever the other inputs are."""
        for _ in range(RUNS):
            name = "".join(
                self.random.choice(string.ascii_letters)
                for _ in range(self.random.randint(31, 200)))
            with self.subTest(length=len(name)):
                code, _ = create_portfolio({}, name, "GIA", "GBP", 30)
                self.assertEqual("NAME_TOO_LONG", code)

    def test_a_used_name_is_rejected_in_any_letter_case(self):
        """Expected: DUPLICATE_NAME for any mix of upper and lower case."""
        for _ in range(RUNS):
            name = "N" + self.random_name(20)
            portfolios = {name: Portfolio(name, "GIA", "GBP")}
            changed = "".join(
                self.random.choice([letter.upper(), letter.lower()])
                for letter in name)
            with self.subTest(changed=changed):
                code, _ = create_portfolio(
                    portfolios, changed, "GIA", "GBP", 30)
                self.assertEqual("DUPLICATE_NAME", code)
                self.assertEqual(1, len(portfolios))

    def test_ages_outside_0_to_120_are_rejected(self):
        """Expected: AGE_INVALID for any whole number outside the range."""
        for _ in range(RUNS):
            age = self.random.choice([
                self.random.randint(-1000, -1),
                self.random.randint(121, 1000)])
            account = self.random.choice(["GIA", "ISA", "SIPP", "JISA"])
            with self.subTest(age=age, account=account):
                code, _ = create_portfolio({}, "Main", account, "GBP", age)
                self.assertEqual("AGE_INVALID", code)

    def test_account_type_must_match_the_age(self):
        """Expected: a JISA only under 18, any other account only 18+."""
        for _ in range(RUNS):
            age = self.random.randint(0, 120)
            account = self.random.choice(["GIA", "ISA", "SIPP", "JISA"])
            with self.subTest(age=age, account=account):
                code, _ = create_portfolio({}, "Main", account, "GBP", age)
                if account == "JISA":
                    expected = "OK" if age < 18 else "JISA_ADULT"
                else:
                    expected = "OK" if age >= 18 else "UNDER_18"
                self.assertEqual(expected, code)


if __name__ == "__main__":
    unittest.main()
