import unittest
from investment_assistant.profiles import create_profile


class TestCreateProfile(unittest.TestCase):

    def test_valid_profile(self):
        profile = create_profile(
            "Alex", 25, 30000, 1200, 5000, "beginner"
        )
        self.assertEqual(profile.name, "Alex")
        self.assertEqual(profile.age, 25)

    def test_underage_profile(self):
        with self.assertRaises(ValueError):
            create_profile(
                "Alex", 17, 30000, 1200, 5000, "beginner"
            )


if __name__ == "__main__":
    unittest.main()