"""RHEMA-02 score_tolerance: symbolic execution.

The tree and the conditions C1 to C5 and D1 to D4 are in
score_tolerance_tree.md. Each test uses one concrete input that satisfies its
path condition.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_tolerance import score_tolerance
from rcoo1.test.function_checks import FunctionTestCase


class ScoreToleranceSymbolicPaths(FunctionTestCase):

    function = staticmethod(score_tolerance)
    seed = {"answers": [2, 2, 2, 2, 2]}

    # P1: not isinstance(answers, (list, tuple))
    def test_01_answers_not_a_list(self):
        self.check_error("must be a list", answers="22222")

    # P2: len(answers) != 5
    def test_02_one_answer_missing(self):
        self.check_error("Answer all 5", answers=[2, 2, 2, 2])

    # P3: any(type(x) is not int for x in answers)
    def test_03_answer_not_whole(self):
        self.check_error("Answer 2 must be a whole", answers=[2, 2.5, 2, 2, 2])

    # P4: any(x < 1 for x in answers)
    def test_04_answer_below_one(self):
        self.check_error(
            "Answer 1 must be from 1 to 4", answers=[0, 2, 2, 2, 2]
        )

    # P5: any(x > 4 for x in answers)
    def test_05_answer_above_four(self):
        self.check_error(
            "Answer 5 must be from 1 to 4", answers=[2, 2, 2, 2, 5]
        )

    # P6: valid, D1 true, D3 true
    def test_06_low_sells_but_wants_growth(self):
        self.check(
            {"score": 8, "level": "low", "consistent": False},
            answers=[1, 4, 1, 1, 1],
        )

    # P7: valid, D1 true, D3 false, D4 true
    def test_07_low_buys_but_wants_steady(self):
        self.check(
            {"score": 8, "level": "low", "consistent": False},
            answers=[4, 1, 1, 1, 1],
        )

    # P8: valid, D1 true, D3 false, D4 false
    def test_08_low_score(self):
        self.check(
            {"score": 9, "level": "low", "consistent": True},
            answers=[1, 2, 2, 2, 2],
        )

    # P9: valid, D1 false, D2 true, D3 true
    def test_09_medium_sells_but_wants_growth(self):
        self.check(
            {"score": 11, "level": "medium", "consistent": False},
            answers=[1, 4, 2, 2, 2],
        )

    # P10: valid, D1 false, D2 true, D3 false, D4 true
    def test_10_medium_buys_but_wants_steady(self):
        self.check(
            {"score": 11, "level": "medium", "consistent": False},
            answers=[4, 1, 2, 2, 2],
        )

    # P11: valid, D1 false, D2 true, D3 false, D4 false
    def test_11_medium_score(self):
        self.check({"score": 10, "level": "medium", "consistent": True})

    # P12: valid, D1 false, D2 false, D3 true
    def test_12_high_sells_but_wants_growth(self):
        self.check(
            {"score": 17, "level": "high", "consistent": False},
            answers=[1, 4, 4, 4, 4],
        )

    # P13: valid, D1 false, D2 false, D3 false, D4 true
    def test_13_high_buys_but_wants_steady(self):
        self.check(
            {"score": 16, "level": "high", "consistent": False},
            answers=[4, 1, 4, 4, 3],
        )

    # P14: valid, D1 false, D2 false, D3 false, D4 false
    def test_14_high_score(self):
        self.check(
            {"score": 18, "level": "high", "consistent": True},
            answers=[4, 4, 4, 3, 3],
        )


if __name__ == "__main__":
    unittest.main()
