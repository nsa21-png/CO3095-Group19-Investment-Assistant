"""RHEMA-05 log_in: random testing.

A fixed seed makes every run repeat the same inputs. Expected results come
from rules written separately in the test.

Tool: unittest.
"""

import random
import unittest

from investment_assistant.pin_login import create_pin, log_in

RECORD = create_pin("2580", "2580")


class LogInRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(3095)

    def test_random_attempts(self):
        """Follow random attempts with a simple separate counter."""
        record, now, failures, locked_until = RECORD, 0, 0, 0
        for _ in range(150):
            now += self.rng.choice([1, 100, 299, 300, 301])
            right = self.rng.random() < 0.3
            pin = "2580" if right else str(self.rng.randint(3000, 9999))
            result = log_in(record, pin, now)
            record = result["record"]
            if now < locked_until:
                expected = "locked"
            else:
                if locked_until:
                    failures = locked_until = 0
                failures = 0 if right else failures + 1
                expected = "ok" if right else "wrong"
                if failures == 3:
                    expected, locked_until = "locked", now + 300
            self.assertEqual(result["status"], expected)


if __name__ == "__main__":
    unittest.main()
