# Category partition. Tool: unittest.

import unittest
from investment_assistant.products import portfolio_risk_sustainability as run


class TestSuitability(unittest.TestCase):

    def test_categories(self):
        for kind, score in [
            ("cash", 0),
            ("bond", 0),
            ("fund", 100),
            ("etf", 100),
            ("stock", 200),
            ("share", 200),
            ("crypto", 300),
        ]:
            for level, limit in [("low", 35), ("medium", 80), ("high", 135)]:
                with self.subTest(kind=kind, level=level):
                    self.assertEqual(
                        run([(kind, 100)], level),
                        dict(
                            level=level,
                            score=score,
                            limit=limit,
                            suitable=score <= limit,
                            status=(
                                "within_profile"
                                if score <= limit
                                else "above_profile"
                            ),
                        ),
                    )
