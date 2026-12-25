"""RHEMA-02 score_tolerance: category partition.

The tests follow the frames in score_tolerance_frames.txt, which come from
the categories and choices in score_tolerance.tsl.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_tolerance import score_tolerance
from rcoo1.test.function_checks import FunctionTestCase


class ScoreToleranceCategories(FunctionTestCase):

    function = staticmethod(score_tolerance)
    seed = {"answers": [2, 2, 2, 2, 2]}

    # Frame 1 <error>. Answer list: Not a list
    def test_01_answer_list_not_a_list(self):
        self.check_error("must be a list", answers=5)

    # Frame 2 <error>. Answer list: Too few
    def test_02_answer_list_too_few(self):
        self.check_error("Answer all", answers=[1])

    # Frame 3 <error>. Answer list: Too many
    def test_03_answer_list_too_many(self):
        self.check_error("Answer all", answers=[1, 1, 1, 1, 1, 1])

    # Frame 4 <error>. Answer value: Not a whole number
    def test_04_answer_value_not_a_whole_number(self):
        self.check_error("Answer 1 must be a whole", answers=[1.5, 2, 2, 2, 2])

    # Frame 5 <error>. Answer value: Below 1
    def test_05_answer_value_below_1(self):
        self.check_error("Answer 2 must be from", answers=[2, -1, 2, 2, 2])

    # Frame 6 <error>. Answer value: Above 4
    def test_06_answer_value_above_4(self):
        self.check_error("Answer 3 must be from", answers=[2, 2, 7, 2, 2])

    # Frame 7 <single>. Total score: 9 or less
    def test_07_total_score_9_or_less(self):
        self.check(
            {"score": 7, "level": "low", "consistent": True},
            answers=[1, 1, 1, 2, 2],
        )

    # Frame 8 <single>. Total score: 16 or more
    def test_08_total_score_16_or_more(self):
        self.check(
            {"score": 18, "level": "high", "consistent": True},
            answers=[4, 4, 3, 3, 4],
        )

    # Frame 9 <single>. First two answers: Sell and highest growth
    def test_09_first_two_answers_sell_and_highest_growth(self):
        self.check(
            {"score": 12, "level": "medium", "consistent": False},
            answers=[1, 4, 2, 3, 2],
        )

    # Frame 10 <single>. First two answers: Buy and steady growth
    def test_10_first_two_answers_buy_and_steady_growth(self):
        self.check(
            {"score": 14, "level": "medium", "consistent": False},
            answers=[4, 1, 3, 3, 3],
        )

    # Frame 11. First choice of every category
    def test_11_all_first_choices(self):
        self.check({"score": 10, "level": "medium", "consistent": True})


if __name__ == "__main__":
    unittest.main()
