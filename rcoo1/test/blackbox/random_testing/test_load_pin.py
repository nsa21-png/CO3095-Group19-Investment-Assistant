"""RHEMA-05 load_pin: random testing.

A fixed seed makes every run repeat the same inputs.

Tool: unittest.
"""

import random
import unittest

from rcoo1.test.pin_file_checks import PinFileTestCase


class LoadPinRandom(PinFileTestCase):

    def setUp(self):
        super().setUp()
        self.rng = random.Random(3095)

    def test_random_good_records(self):
        """Any record with all four parts must come back unchanged."""
        for _ in range(100):
            self.check_loaded({
                "salt": f"{self.rng.getrandbits(128):032x}",
                "hash": f"{self.rng.getrandbits(256):064x}",
                "failed": self.rng.randint(0, 3),
                "locked_until": self.rng.randint(0, 10**9)})

    def test_random_text(self):
        """Random letters must never be accepted as a record."""
        for _ in range(100):
            self.check_damaged("".join(self.rng.choices("abc{}[]:", k=12)))


if __name__ == "__main__":
    unittest.main()
