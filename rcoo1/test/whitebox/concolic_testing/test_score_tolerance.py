"""RHEMA-02 score_tolerance: concolic testing.

The first test runs the seed input. Each later input was found by negating
one constraint on an earlier path.
See score_tolerance_trace.md.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_tolerance import score_tolerance
from rcoo1.test.function_checks import FunctionTestCase


class ScoreToleranceConcolic(FunctionTestCase):

    function = staticmethod(score_tolerance)
    seed = {"answers": [2, 2, 2, 2, 2]}

    # Seed run
    def test_01_medium_score(self):
        self.check({"score": 10, "level": "medium", "consistent": True})

    # Aim for P11: sum(answers) <= 9 and answers[:2] in ([1, 4], [4, 1])
    def test_02_low_and_inconsistent(self):
        self.check(
            {"score": 8, "level": "low", "consistent": False},
            answers=[1, 4, 1, 1, 1],
        )

    # Aim for P10: 9 < sum(answers) <= 15 and answers[:2] == [4, 1]
    def test_03_buys_but_wants_steady(self):
        self.check(
            {"score": 11, "level": "medium", "consistent": False},
            answers=[4, 1, 2, 2, 2],
        )

    # Aim for P9: 9 < sum(answers) <= 15 and answers[:2] == [1, 4]
    def test_04_sells_but_wants_growth(self):
        self.check(
            {"score": 11, "level": "medium", "consistent": False},
            answers=[1, 4, 2, 2, 2],
        )

    # Aim for P8: sum(answers) > 15
    def test_05_high_score(self):
        self.check(
            {"score": 18, "level": "high", "consistent": True},
            answers=[4, 4, 4, 3, 3],
        )

    # Aim for P6: sum(answers) <= 9 and answers[:2] not in ([1, 4], [4, 1])
    def test_06_low_score(self):
        self.check(
            {"score": 9, "level": "low", "consistent": True},
            answers=[1, 2, 2, 2, 2],
        )

    # Aim for P5: any(x > 4 for x in answers)
    def test_07_answer_above_four(self):
        self.check_error(
            "Answer 5 must be from 1 to 4", answers=[2, 2, 2, 2, 5]
        )

    # Aim for P4: any(x < 1 for x in answers)
    def test_08_answer_below_one(self):
        self.check_error(
            "Answer 1 must be from 1 to 4", answers=[0, 2, 2, 2, 2]
        )

    # Aim for P3: any(type(x) is not int for x in answers)
    def test_09_answer_not_whole(self):
        self.check_error("Answer 2 must be a whole", answers=[2, 2.5, 2, 2, 2])

    # Aim for P2: len(answers) != 5
    def test_10_one_answer_missing(self):
        self.check_error("Answer all 5", answers=[2, 2, 2, 2])

    # Aim for P1: not isinstance(answers, (list, tuple))
    def test_11_answers_not_a_list(self):
        self.check_error("must be a list", answers="22222")


if __name__ == "__main__":
    unittest.main()
