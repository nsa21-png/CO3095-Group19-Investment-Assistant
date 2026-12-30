"""Category partition. Tools: TSLgenerator and unittest.

Tests for issue #21.
"""

import unittest

from investment_assistant.products import price_alerts as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_category_frames(self):
        # Ordinary frames in TSLgenerator key order.
        frames = [
            (([('F', 'up', 98)],), [('F', 'up', 98)]),
            (([('F', 'up', 99)],), [('F', 'up', 99)]),
            (([('F', 'up', 100)],), []),
            (([('F', 'up', 101)],), []),
            (([('F', 'down', 98)],), []),
            (([('F', 'down', 99)],), [('F', 'down', 99)]),
            (([('F', 'down', 100)],), [('F', 'down', 100)]),
            (([('F', 'down', 101)],), [('F', 'down', 101)]),
            (([('S', 'up', 98)],), [('S', 'up', 98)]),
            (([('S', 'up', 99)],), [('S', 'up', 99)]),
            (([('S', 'up', 100)],), [('S', 'up', 100)]),
            (([('S', 'up', 101)],), []),
            (([('S', 'down', 98)],), []),
            (([('S', 'down', 99)],), []),
            (([('S', 'down', 100)],), [('S', 'down', 100)]),
            (([('S', 'down', 101)],), [('S', 'down', 101)]),
        ]
        for args, expected in frames:
            with self.subTest(inputs=args):
                result = run(DATA, *args)
                self.assertEqual(list(result), expected)

    def test_special_frames(self):
        # Unknown code
        args = ([("X", "up", 0)],)
        with self.assertRaises(ValueError):
            run(DATA, *args)
        # Bad direction
        args = ([("F", "side", 0)],)
        with self.assertRaises(ValueError):
            run(DATA, *args)
        # Negative
        args = ([("F", "up", -1)],)
        with self.assertRaises(ValueError):
            run(DATA, *args)
        # Bad type
        args = ([("F", "up", False)],)
        with self.assertRaises(ValueError):
            run(DATA, *args)
        # Fraction
        args = ([("F", "up", 0.001)],)
        with self.assertRaises(ValueError):
            run(DATA, *args)
        # Duplicate
        args = ([("F", "up", 0)] * 2,)
        self.assertEqual(list(run(DATA, *args)), [("F", "up", 0)])
