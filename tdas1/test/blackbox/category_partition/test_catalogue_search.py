"""Tests for issue #19."""

import unittest

from investment_assistant.products import catalogue_search as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_category_frames(self):
        frames = [
            (('', None, 0, None), ['F', 'S', 'B']),
            (('', None, 0, 99), ['F', 'B']),
            (('', 'fund', 0, None), ['F']),
            (('', 'fund', 0, 99), ['F']),
            (('', 'share', 0, None), ['S']),
            (('', 'share', 0, 99), []),
            (('', 'bond', 0, None), ['B']),
            (('', 'bond', 0, 99), ['B']),
            (('growth', None, 0, None), ['F']),
            (('growth', None, 0, 99), ['F']),
            (('growth', 'fund', 0, None), ['F']),
            (('growth', 'fund', 0, 99), ['F']),
            (('growth', 'share', 0, None), []),
            (('growth', 'share', 0, 99), []),
            (('growth', 'bond', 0, None), []),
            (('growth', 'bond', 0, 99), []),
            (('S', None, 0, None), ['S', 'B']),
            (('S', None, 0, 99), ['B']),
            (('S', 'fund', 0, None), []),
            (('S', 'fund', 0, 99), []),
            (('S', 'share', 0, None), ['S']),
            (('S', 'share', 0, 99), []),
            (('S', 'bond', 0, None), ['B']),
            (('S', 'bond', 0, 99), ['B']),
        ]
        for args, expected in frames:
            with self.subTest(inputs=args):
                result = run(DATA, *args)
                self.assertEqual(list(result), expected)
