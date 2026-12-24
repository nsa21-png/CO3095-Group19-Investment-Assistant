"""Black-box tests: category partition.

Tool: unittest. The specification is create_portfolio.txt, written in TSL
(Test Specification Language) with five categories. The 23 test frames in
create_portfolio.tsl follow the TSL rules: each [error] choice gets one
frame of its own, and the other choices are combined, using the [property]
and [if] selectors to keep a JISA with children and other accounts with
adults. I made the frames with a short script, not the TSLgenerator tool.

Representative values: name "Main", account from the frame, currency from
the frame, age 35 (adult) or 10 (JISA child), and no other portfolios.
Frames 1 to 11 are errors. Frames 12 to 23 each create a portfolio.
"""

import unittest

from investment_assistant.portfolio import Portfolio, create_portfolio


def existing(count):
    """Return count portfolios, named P0, P1 and so on."""
    return {
        "P" + str(i): Portfolio("P" + str(i), "GIA", "GBP")
        for i in range(count)
    }


# Frame, (name, account, currency, age), existing portfolios, error code.
ERROR_FRAMES = [
    (1, (123, "GIA", "GBP", 35), 0, "NAME_NOT_TEXT"),
    (2, ("   ", "GIA", "GBP", 35), 0, "NAME_EMPTY"),
    (3, ("x" * 31, "GIA", "GBP", 35), 0, "NAME_TOO_LONG"),
    (4, ("Main", "XYZ", "GBP", 35), 0, "ACCOUNT_TYPE_INVALID"),
    (5, ("Main", "GIA", "JPY", 35), 0, "CURRENCY_UNSUPPORTED"),
    (6, ("Main", "GIA", "GBP", 35.5), 0, "AGE_INVALID"),
    (7, ("Main", "GIA", "GBP", 121), 0, "AGE_INVALID"),
    (8, ("Main", "GIA", "GBP", 10), 0, "UNDER_18"),
    (9, ("Main", "JISA", "GBP", 35), 0, "JISA_ADULT"),
    (10, ("Main", "GIA", "GBP", 35), 10, "PORTFOLIO_LIMIT"),
    (11, ("P0", "GIA", "GBP", 35), 3, "DUPLICATE_NAME"),
]

# Frame, (account, currency, age). Name is "Main" and there is room.
VALID_FRAMES = [
    (12, ("GIA", "GBP", 35)),
    (13, ("GIA", "USD", 35)),
    (14, ("GIA", "EUR", 35)),
    (15, ("ISA", "GBP", 35)),
    (16, ("ISA", "USD", 35)),
    (17, ("ISA", "EUR", 35)),
    (18, ("SIPP", "GBP", 35)),
    (19, ("SIPP", "USD", 35)),
    (20, ("SIPP", "EUR", 35)),
    (21, ("JISA", "GBP", 10)),
    (22, ("JISA", "USD", 10)),
    (23, ("JISA", "EUR", 10)),
]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the frames."""

    def test_error_frames(self):
        """Frames 1 to 11: the error code in the table, no portfolio."""
        for frame, inputs, count, code in ERROR_FRAMES:
            with self.subTest(frame=frame):
                portfolios = existing(count)
                result = create_portfolio(portfolios, *inputs)
                self.assertEqual((code, None), result)
                self.assertEqual(count, len(portfolios))

    def test_valid_frames(self):
        """Frames 12 to 23: OK and a portfolio with the chosen values."""
        for frame, (account, currency, age) in VALID_FRAMES:
            with self.subTest(frame=frame):
                portfolios = existing(2)
                code, portfolio = create_portfolio(
                    portfolios, "Main", account, currency, age)
                self.assertEqual("OK", code)
                self.assertEqual(
                    ("Main", account, currency),
                    (portfolio.name, portfolio.account_type,
                     portfolio.base_currency))
                self.assertIs(portfolios["Main"], portfolio)
                self.assertEqual(3, len(portfolios))


if __name__ == "__main__":
    unittest.main()
