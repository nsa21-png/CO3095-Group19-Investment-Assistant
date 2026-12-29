"""Loop testing. Tool: unittest.

Vary actual rule count and the location of the exit.
"""

import unittest

from investment_assistant.products import price_alerts


class TestRuleLoop(unittest.TestCase):
    def test_scan_and_accumulate_each_hit(self):
        for size in (0, 1, 2, 3, 10):
            with self.subTest(items=size):
                catalogue = {f"F{i}": {"price": i} for i in range(size)}
                rules = [(f"F{i}", "up", i) for i in range(size)]
                self.assertEqual(price_alerts(catalogue, rules), rules)

    def test_last_hit_after_misses_and_duplicates(self):
        rules = [("S", "up", 8), ("S", "down", 3), ("S", "up", 4)] * 3
        rules.append(("S", "down", 6))
        hits = price_alerts({"S": {"price": 5}}, rules)
        self.assertEqual(hits, [rules[2], rules[9]])

    def test_error_terminates_iteration(self):
        for index in (0, 4, 9):
            with self.subTest(invalid_at=index):
                rules = [("X", "down", i) for i in range(10)]
                rules[index] = ("X", "up", -1)
                pending = iter(rules)
                with self.assertRaisesRegex(ValueError, "Invalid target"):
                    price_alerts({"X": {"price": 2}}, pending)
                self.assertEqual(list(pending), rules[index + 1:])
