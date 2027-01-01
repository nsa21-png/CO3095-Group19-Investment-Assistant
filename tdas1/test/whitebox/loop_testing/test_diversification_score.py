"""Loop testing. Tool: unittest.

Check short portfolios and longer runs up to the menu's holding limit.
"""

import unittest

from investment_assistant.portfolio import MAX_HOLDINGS
from investment_assistant.products import diversification_score


class TestScoreLoops(unittest.TestCase):
    def test_equal_positions(self):
        for n in (0, 1, 2, 3, 10, MAX_HOLDINGS):
            rows = [dict(symbol=f"X{i}", value=5) for i in range(n)]
            with self.subTest(size=n):
                if n == 0:
                    with self.assertRaisesRegex(ValueError, "Add a holding"):
                        diversification_score(rows)
                    continue
                result = diversification_score(rows)
                self.assertEqual(result["symbols"], n)
                self.assertEqual(result["score"], round(100 - 100 / n, 2))
                self.assertEqual(result["largest_pct"], round(100 / n, 2))

    def test_last_row_after_nine_skips(self):
        rows = [dict(symbol=f"Z{i}", value=0) for i in range(9)]
        rows.append(dict(symbol="LAST", value=7))
        self.assertEqual(diversification_score(rows)["largest_symbol"], "LAST")
        rows[-1]["value"] = -7
        with self.assertRaisesRegex(ValueError, "non-negative"):
            diversification_score(rows)
