"""RHEMA-02 score_tolerance: equivalence partitioning.

Each test takes one value from a valid or invalid partition. The other
inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_tolerance import score_tolerance
from rcoo1.test.function_checks import FunctionTestCase


class ScoreTolerancePartitions(FunctionTestCase):

    function = staticmethod(score_tolerance)
    seed = {"answers": [2, 2, 2, 2, 2]}

    def test_01_seed_input(self):
        self.check({"score": 10, "level": "medium", "consistent": True})

    def test_02_valid_low_scores(self):
        self.check(
            {"score": 7, "level": "low", "consistent": True},
            answers=[1, 1, 2, 1, 2],
        )

    def test_03_valid_medium_scores(self):
        self.check(
            {"score": 13, "level": "medium", "consistent": True},
            answers=[3, 2, 3, 2, 3],
        )

    def test_04_valid_high_scores(self):
        self.check(
            {"score": 19, "level": "high", "consistent": True},
            answers=[4, 3, 4, 4, 4],
        )

    def test_05_valid_tuple(self):
        self.check(
            {"score": 12, "level": "medium", "consistent": True},
            answers=(2, 3, 2, 3, 2),
        )

    def test_06_valid_opposite_answers(self):
        self.check(
            {"score": 14, "level": "medium", "consistent": False},
            answers=[1, 4, 3, 3, 3],
        )

    def test_07_invalid_text(self):
        self.check_error("must be a list", answers="12341")

    def test_08_invalid_none(self):
        self.check_error("must be a list", answers=None)

    def test_09_invalid_too_many_answers(self):
        self.check_error("Answer all 5", answers=[2, 2, 2, 2, 2, 2])

    def test_10_invalid_text_answer(self):
        self.check_error("Answer 3 must be a whole", answers=[2, 2, "3", 2, 2])

    def test_11_invalid_true_answer(self):
        self.check_error(
            "Answer 1 must be a whole", answers=[True, 2, 2, 2, 2]
        )

    def test_12_invalid_negative_answer(self):
        self.check_error("Answer 4 must be from", answers=[2, 2, 2, -3, 2])

    def test_13_invalid_large_answer(self):
        self.check_error("Answer 2 must be from", answers=[2, 9, 2, 2, 2])


if __name__ == "__main__":
    unittest.main()
