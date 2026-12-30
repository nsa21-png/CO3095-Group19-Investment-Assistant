"""NED-01 black-box tests: equivalence partitioning.

Tool: unittest. Each input is split into valid and invalid classes, and one
value stands for each class.

Class  Input                 Range              Value   Expected
EP1    lump_sum              below 0 (invalid)  -500    ValueError
EP2    lump_sum              0 or more (valid)  1000    accepted
EP3    monthly_contribution  below 0 (invalid)  -50     ValueError
EP4    monthly_contribution  0 or more (valid)  100     accepted
EP5    both amounts          both 0 (invalid)   0, 0    ValueError
EP6    annual_rate           -100 or lower      -150    ValueError
EP7    annual_rate           above -100 to 100  5       accepted
EP8    annual_rate           above 100          150     ValueError
EP9    years                 below 1            -3      ValueError
EP10   years                 1 to 60            10      accepted
EP11   years                 above 60           75      ValueError
EP12   pay_at_start          True               True    17128.10
EP13   pay_at_start          False              False   17065.21
"""

import unittest

from investment_assistant.calculators import project_growth


class TestEquivalencePartitioning(unittest.TestCase):
    """One test for each equivalence class."""

    def test_all_valid_classes_paid_at_end(self):
        """EP2, EP4, EP7, EP10, EP13: expected 17065.21."""
        result = project_growth(1000, 100, 5, 10)
        self.assertAlmostEqual(17065.21, result["final_value"], places=2)
        self.assertEqual(13000, result["total_paid_in"])
        self.assertAlmostEqual(4065.21, result["growth"], places=2)
        self.assertEqual("gain", result["outcome"])

    def test_valid_class_paid_at_start(self):
        """EP12: expected 17128.10."""
        result = project_growth(1000, 100, 5, 10, True)
        self.assertAlmostEqual(17128.10, result["final_value"], places=2)

    def test_negative_lump_sum(self):
        """EP1: expected ValueError."""
        with self.assertRaises(ValueError):
            project_growth(-500, 100, 5, 10)

    def test_negative_contribution(self):
        """EP3: expected ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, -50, 5, 10)

    def test_nothing_invested(self):
        """EP5: expected ValueError."""
        with self.assertRaises(ValueError):
            project_growth(0, 0, 5, 10)

    def test_rate_too_low(self):
        """EP6: expected ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, 100, -150, 10)

    def test_rate_too_high(self):
        """EP8: expected ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, 100, 150, 10)

    def test_too_few_years(self):
        """EP9: expected ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, 100, 5, -3)

    def test_too_many_years(self):
        """EP11: expected ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, 100, 5, 75)


if __name__ == "__main__":
    unittest.main()
