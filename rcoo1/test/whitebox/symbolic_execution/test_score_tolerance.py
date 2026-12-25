"""RHEMA-02 score_tolerance: symbolic execution.

The path conditions and tree are in score_tolerance_tree.md.
Each test uses one concrete input that satisfies its path condition.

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

    # P6: valid input and sum(answers) <= 9 and answers[:2] not in ([1, 4],
    # [4, 1])
    def test_06_low_score(self):
        self.check(
            {"score": 9, "level": "low", "consistent": True},
            answers=[1, 2, 2, 2, 2],
        )

    # P7: valid input and 9 < sum(answers) <= 15 and answers[:2] not in ([1,
    # 4], [4, 1])
    def test_07_medium_score(self):
        self.check({"score": 10, "level": "medium", "consistent": True})

    # P8: valid input and sum(answers) > 15
    def test_08_high_score(self):
        self.check(
            {"score": 18, "level": "high", "consistent": True},
            answers=[4, 4, 4, 3, 3],
        )

    # P9: valid input and 9 < sum(answers) <= 15 and answers[:2] == [1, 4]
    def test_09_sells_but_wants_growth(self):
        self.check(
            {"score": 11, "level": "medium", "consistent": False},
            answers=[1, 4, 2, 2, 2],
        )

    # P10: valid input and 9 < sum(answers) <= 15 and answers[:2] == [4, 1]
    def test_10_buys_but_wants_steady(self):
        self.check(
            {"score": 11, "level": "medium", "consistent": False},
            answers=[4, 1, 2, 2, 2],
        )

    # P11: valid input and sum(answers) <= 9 and answers[:2] in ([1, 4], [4,
    # 1])
    def test_11_low_and_inconsistent(self):
        self.check(
            {"score": 8, "level": "low", "consistent": False},
            answers=[1, 4, 1, 1, 1],
        )


if __name__ == "__main__":
    unittest.main()
