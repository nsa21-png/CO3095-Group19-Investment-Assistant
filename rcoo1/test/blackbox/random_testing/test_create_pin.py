"""RHEMA-05 create_pin: random testing.

A fixed seed makes every run repeat the same inputs. Expected results come
from rules written separately in the test.

Tool: unittest.
"""

import random
import re
import unittest

from investment_assistant.pin_login import create_pin


class CreatePinRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(3095)

    def test_random_digits(self):
        """Compare with the rules written in a different way."""
        for number in range(200):
            # Every other PIN uses only 1 and 2, so repeats are common.
            digits = "0123456789" if number % 2 else "12"
            length = self.rng.randint(1, 11)
            pin = "".join(self.rng.choices(digits, k=length))
            repeated = re.search(r"(.)\1\1", pin)
            run = pin in "0123456789" or pin in "9876543210"
            if 4 <= length <= 8 and not repeated and not run:
                record = create_pin(pin, pin)
                self.assertNotIn(pin, (record["salt"], record["hash"]))
            else:
                with self.assertRaises(ValueError, msg=pin):
                    create_pin(pin, pin)

    def test_same_pin_gets_different_hashes(self):
        """A new random salt must be used every time."""
        hashes = {create_pin("2580", "2580")["hash"] for _ in range(10)}
        self.assertEqual(len(hashes), 10)


if __name__ == "__main__":
    unittest.main()
