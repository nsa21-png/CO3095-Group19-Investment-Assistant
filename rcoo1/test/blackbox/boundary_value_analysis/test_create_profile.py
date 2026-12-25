import unittest
from investment_assistant.profiles import create_profile


class TestProfileBoundaries(unittest.TestCase):

    def test_age_below_minimum(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 17, 30000, 1200, 5000, "beginner")

    def test_age_at_minimum(self):
        profile = create_profile("Alex", 18, 30000, 1200, 5000, "beginner")
        self.assertEqual(profile.age, 18)

    def test_age_above_minimum(self):
        profile = create_profile("Alex", 19, 30000, 1200, 5000, "beginner")
        self.assertEqual(profile.age, 19)


if __name__ == "__main__":
    unittest.main()