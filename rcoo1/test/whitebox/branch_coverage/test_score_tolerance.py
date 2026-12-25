"""RHEMA-02 score_tolerance: branch coverage.

Together these inputs run every branch, true and false,
of the function at least once.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_tolerance import score_tolerance
from rcoo1.test.function_checks import FunctionTestCase


class ScoreToleranceBranches(FunctionTestCase):

    function = staticmethod(score_tolerance)
    seed = {"answers": [2, 2, 2, 2, 2]}

    # Condition: not isinstance(answers, (list, tuple))
    def test_01_answers_not_a_list(self):
        self.check_error("must be a list", answers="22222")

    # Condition: len(answers) != 5
    def test_02_one_answer_missing(self):
        self.check_error("Answer all 5", answers=[2, 2, 2, 2])

    # Condition: any(type(x) is not int for x in answers)
    def test_03_answer_not_whole(self):
        self.check_error("Answer 2 must be a whole", answers=[2, 2.5, 2, 2, 2])

    # Condition: any(x < 1 for x in answers)
    def test_04_answer_below_one(self):
        self.check_error(
            "Answer 1 must be from 1 to 4", answers=[0, 2, 2, 2, 2]
        )

    # Condition: sum(answers) > 15
    def test_05_high_score(self):
        self.check(
            {"score": 18, "level": "high", "consistent": True},
            answers=[4, 4, 4, 3, 3],
        )

    # Condition: 9 < sum(answers) <= 15 and answers[:2] == [4, 1]
    def test_06_buys_but_wants_steady(self):
        self.check(
            {"score": 11, "level": "medium", "consistent": False},
            answers=[4, 1, 2, 2, 2],
        )

    # Condition: sum(answers) <= 9 and answers[:2] in ([1, 4], [4, 1])
    def test_07_low_and_inconsistent(self):
        self.check(
            {"score": 8, "level": "low", "consistent": False},
            answers=[1, 4, 1, 1, 1],
        )


if __name__ == "__main__":
    unittest.main()
