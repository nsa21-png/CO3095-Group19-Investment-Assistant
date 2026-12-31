"""RHEMA-02 score_tolerance: boundary value analysis.

Each limit is tested on, just below and just above the edge where that
is possible. The other inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_tolerance import score_tolerance
from rcoo1.test.function_checks import FunctionTestCase


class ScoreToleranceBoundaries(FunctionTestCase):

    function = staticmethod(score_tolerance)
    seed = {"answers": [2, 2, 2, 2, 2]}

    def test_01_answer_zero(self):
        self.check_error("Answer 5", answers=[2, 2, 2, 2, 0])

    def test_02_answer_one(self):
        self.check(
            {"score": 9, "level": "low", "consistent": True},
            answers=[2, 2, 2, 2, 1],
        )

    def test_03_answer_two(self):
        self.check(
            {"score": 10, "level": "medium", "consistent": True},
            answers=[2, 2, 2, 2, 2],
        )

    def test_04_answer_three(self):
        self.check(
            {"score": 11, "level": "medium", "consistent": True},
            answers=[2, 2, 2, 2, 3],
        )

    def test_05_answer_four(self):
        self.check(
            {"score": 12, "level": "medium", "consistent": True},
            answers=[2, 2, 2, 2, 4],
        )

    def test_06_answer_five(self):
        self.check_error("Answer 5", answers=[2, 2, 2, 2, 5])

    def test_07_four_answers(self):
        self.check_error("Answer all", answers=[1, 1, 1, 1])

    def test_08_five_answers(self):
        self.check(
            {"score": 5, "level": "low", "consistent": True},
            answers=[1, 1, 1, 1, 1],
        )

    def test_09_six_answers(self):
        self.check_error("Answer all", answers=[1, 1, 1, 1, 1, 1])

    def test_10_low_upper_edge(self):
        self.check(
            {"score": 9, "level": "low", "consistent": True},
            answers=[2, 2, 2, 2, 1],
        )

    def test_11_medium_lower_edge(self):
        self.check(
            {"score": 10, "level": "medium", "consistent": True},
            answers=[2, 2, 2, 3, 1],
        )

    def test_12_medium_upper_edge(self):
        self.check(
            {"score": 15, "level": "medium", "consistent": True},
            answers=[3, 3, 3, 3, 3],
        )

    def test_13_high_lower_edge(self):
        self.check(
            {"score": 16, "level": "high", "consistent": True},
            answers=[4, 3, 3, 3, 3],
        )

    def test_14_highest_score(self):
        self.check(
            {"score": 20, "level": "high", "consistent": True},
            answers=[4, 4, 4, 4, 4],
        )


if __name__ == "__main__":
    unittest.main()
