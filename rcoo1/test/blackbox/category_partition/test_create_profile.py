import unittest
from investment_assistant.profiles import create_profile


class TestCategoryPartition(unittest.TestCase):

    def test_beginner_no_savings(self):
        profile = create_profile("Alex", 22, 20000, 800, 0, "beginner")
        self.assertEqual(profile.savings, 0)
        self.assertEqual(profile.experience, "beginner")

    def test_intermediate_with_savings(self):
        profile = create_profile("Sarah", 30, 40000, 1200, 5000, "intermediate")
        self.assertEqual(profile.savings, 5000)
        self.assertEqual(profile.experience, "intermediate")

    def test_advanced_with_savings(self):
        profile = create_profile("James", 45, 60000, 1500, 25000, "advanced")
        self.assertEqual(profile.savings, 25000)
        self.assertEqual(profile.experience, "advanced")

    def test_invalid_experience(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1000, 5000, "expert")


if __name__ == "__main__":
    unittest.main()

