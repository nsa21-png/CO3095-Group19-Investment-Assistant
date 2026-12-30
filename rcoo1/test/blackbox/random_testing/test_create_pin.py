"""RHEMA-05 create_pin: random testing.

A fixed seed makes every run repeat the same inputs. Expected results come
from rules written separately in the test.

Tool: unittest.
"""

import random
import unittest

from investment_assistant.pin_login import create_pin


class CreatePinRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(3095)

    def test_random_digits(self):
        """Compare with rules worked out from the gaps between digits."""
        for _ in range(150):
            length = self.rng.randint(1, 11)
            pin = "".join(self.rng.choices("0123456789", k=length))
            gaps = {int(b) - int(a) for a, b in zip(pin, pin[1:])}
            allowed = 4 <= length <= 8 and gaps not in ({0}, {1}, {-1})
            if allowed:
                record = create_pin(pin, pin)
                self.assertNotIn(pin, record["salt"] + record["hash"], pin)
            else:
                with self.assertRaises(ValueError, msg=pin):
                    create_pin(pin, pin)

    def test_same_pin_gets_different_hashes(self):
        """A new random salt must be used every time."""
        hashes = {create_pin("2580", "2580")["hash"] for _ in range(10)}
        self.assertEqual(len(hashes), 10)


if __name__ == "__main__":
    unittest.main()
