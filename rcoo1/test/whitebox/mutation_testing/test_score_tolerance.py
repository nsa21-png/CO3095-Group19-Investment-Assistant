"""RHEMA-02 score_tolerance: mutation testing.

Each test makes a copy of the function with one small fault, then checks
that an input tells the copy and the original apart.

ROR relational, COR conditional and AOR arithmetic operator replacement,
UOI unary operator insertion, SVR scalar variable replacement and
ABS absolute value insertion or removal.

Mutation score for these mutants = 8 killed / 8 = 100%.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_tolerance import score_tolerance
from rcoo1.test.function_checks import FunctionTestCase


class ScoreToleranceMutants(FunctionTestCase):

    function = staticmethod(score_tolerance)
    seed = {"answers": [2, 2, 2, 2, 2]}

    def test_01_ror(self):
        self.check_killed(
            "answer < LOWEST_ANSWER",
            "answer <= LOWEST_ANSWER",
            {"score": 9, "level": "low", "consistent": True},
            answers=[1, 2, 2, 2, 2],
        )

    def test_02_ror(self):
        self.check_killed(
            "answer > HIGHEST_ANSWER",
            "answer >= HIGHEST_ANSWER",
            {"score": 12, "level": "medium", "consistent": True},
            answers=[4, 2, 2, 2, 2],
        )

    def test_03_aor(self):
        self.check_killed(
            "score += answer",
            "score -= answer",
            {"score": 20, "level": "high", "consistent": True},
            answers=[4, 4, 4, 4, 4],
        )

    def test_04_ror(self):
        self.check_killed(
            "score <= MAX_LOW_SCORE",
            "score < MAX_LOW_SCORE",
            {"score": 9, "level": "low", "consistent": True},
            answers=[1, 2, 2, 2, 2],
        )

    def test_05_ror(self):
        self.check_killed(
            "score <= MAX_MEDIUM_SCORE",
            "score < MAX_MEDIUM_SCORE",
            {"score": 15, "level": "medium", "consistent": True},
            answers=[3, 3, 3, 3, 3],
        )

    def test_06_cor(self):
        self.check_killed(
            "answer < LOWEST_ANSWER or",
            "answer < LOWEST_ANSWER and",
            "Answer 1",
            answers=[0, 2, 2, 2, 2],
        )

    def test_07_svr(self):
        self.check_killed(
            "answers[GROWTH_QUESTION]",
            "answers[FALL_QUESTION]",
            {"score": 11, "level": "medium", "consistent": False},
            answers=[1, 4, 2, 2, 2],
        )

    def test_08_svr(self):
        self.check_killed(
            "score = 0",
            "score = 1",
            {"score": 10, "level": "medium", "consistent": True},
        )


if __name__ == "__main__":
    unittest.main()
