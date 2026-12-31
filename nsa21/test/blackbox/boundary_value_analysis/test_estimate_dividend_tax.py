"""NED-06 black-box tests: boundary value analysis.

Tool: unittest. Each range is tested at its ends and just above and below
them, as taught in Lecture 7.

Input or output                  Boundary  Below     At       Above
number of dividends              1         0         1        2
number of dividends              50        49        50       51
a dividend                       0         -0.01     0        0.01
other income                     0         -0.01     0        0.01
other income, full allowance     12570     12569     12570    12571
taxable dividends, allowance     500       400       500      600
total income, basic rate band    50270     50170     50270    50370
total income, allowance falls    100000    99998     100000   100002
total income, additional rate    125140    125040    125140   125240
"""

import unittest

from investment_assistant.calculators import estimate_dividend_tax


class TestBoundaryValueAnalysis(unittest.TestCase):
    """Tests on, just below and just above every limit."""

    def assert_rejected(self, dividends, income):
        """Check that the inputs raise ValueError."""
        with self.assertRaises(ValueError):
            estimate_dividend_tax(dividends, income)

    def assert_values(self, key, cases):
        """Check one result for each (dividend, income, expected) case."""
        for dividend, income, expected in cases:
            with self.subTest(dividend=dividend, income=income):
                result = estimate_dividend_tax([dividend], income)
                self.assertEqual(expected, result[key])

    def test_number_of_dividends(self):
        """Expected: ValueError for 0 and 51, accepted from 1 to 50."""
        for number in (0, 51):
            with self.subTest(number=number):
                self.assert_rejected([10] * number, 0)
        for number in (1, 2, 49, 50):
            with self.subTest(number=number):
                result = estimate_dividend_tax([10] * number, 0)
                self.assertEqual(10 * number, result["total"])

    def test_values_near_zero(self):
        """Expected: ValueError below 0, accepted from 0."""
        self.assert_rejected([-0.01], 0)
        self.assert_rejected([100], -0.01)
        self.assert_values("total", [(0, 0, 0), (0.01, 0, 0.01)])
        self.assert_values("covered", [(100, 0, 100), (100, 0.01, 100)])

    def test_personal_allowance_is_used_up(self):
        """Expected: 1 of the dividend covered, then none."""
        self.assert_values("covered", [
            (100, 12569, 1), (100, 12570, 0), (100, 12571, 0)])

    def test_dividend_allowance_limit(self):
        """Expected: no tax up to 500, then 100 x 10.75% = 10.75."""
        self.assert_values("tax", [
            (400, 20000, 0), (500, 20000, 0), (600, 20000, 10.75)])

    def test_basic_rate_limit(self):
        """Expected: 4400 and 4500 x 10.75%, then 100 more at 35.75%."""
        self.assert_values("tax", [
            (4900, 45270, 473), (5000, 45270, 483.75),
            (5100, 45270, 519.5)])

    def test_allowance_starts_to_fall(self):
        """Expected: the full 12570 up to 100000, then 1 less for 2 more."""
        self.assert_values("personal_allowance", [
            (4998, 95000, 12570), (5000, 95000, 12570),
            (5002, 95000, 12569)])

    def test_additional_rate_limit(self):
        """Expected: 4400 and 4500 x 35.75%, then 100 more at 39.35%.

        The Personal Allowance is 50 at 125040 and 0 from 125140.
        """
        cases = [(4900, 120140), (5000, 120140), (5100, 120140)]
        self.assert_values("personal_allowance", [
            case + (allowance,) for case, allowance in zip(cases, (50, 0, 0))])
        self.assert_values("tax", [
            case + (tax,)
            for case, tax in zip(cases, (1573, 1608.75, 1648.1))])


if __name__ == "__main__":
    unittest.main()
