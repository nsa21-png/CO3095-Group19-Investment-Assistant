"""Branch coverage. Tool: unittest.

Take both exits of the row checks, the zero skip and the totals guard.
"""

import unittest

from investment_assistant.products import diversification_score as run


class TestScoreBranches(unittest.TestCase):
    def test_rejections_and_early_exit_after_a_valid_row(self):
        good = dict(symbol="OK", value=2)
        for data in (None, [], [42], [good, dict(symbol=2, value=1)],
                     [dict(symbol="", value=10)], [dict(symbol="X", value=-1)],
                     [dict(symbol="X", value=0)]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                run(data)

    def test_skip_and_add_to_previous_position(self):
        result = run([dict(symbol="B", value=0.02),
                      dict(symbol="C", value=0),
                      dict(symbol="A", value=0.01),
                      dict(symbol=" a ", value=0.05)])
        self.assertEqual(result, {
            "score": 37.5, "symbols": 2, "largest_symbol": "A",
            "largest_pct": 75, "concentrated": True,
        })

    def test_first_of_two_leaders(self):
        result = run((dict(symbol="Y", value=1), dict(symbol="X", value=1)))
        self.assertEqual(result["largest_symbol"], "Y")
        self.assertEqual(result["score"], 50)
        self.assertFalse(result["concentrated"])
