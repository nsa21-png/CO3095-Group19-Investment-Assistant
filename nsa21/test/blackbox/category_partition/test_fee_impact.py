"""NED-02 black-box tests: category partition.

Tools: TSLgenerator and unittest. The specification is fee_impact.txt.
TSLgenerator turned it into the 22 test frames in fee_impact.tsl.

Choices: annual fee 0 or 1.5, other fee 0 or 0.5, rate -10 or 8, years
1 or 15. The lump sum is 1000 and the contribution is 200 throughout.
Expected values come from the standard compound growth and annuity formulas.
"""

import unittest

from investment_assistant.calculators import fee_impact

# Frames 1 to 6 are marked [error] in the specification.
ERROR_FRAMES = [
    (1, (1000, 200, 8, 1, -1, 0.5)),
    (2, (1000, 200, 8, 1, 11, 0.5)),
    (3, (1000, 200, 8, 1, 1.5, -1)),
    (4, (1000, 200, 8, 1, 1.5, 11)),
    (5, (1000, 200, 101, 1, 1.5, 0.5)),
    (6, (1000, 200, 8, 61, 1.5, 0.5)),
]

# Frame, (rate, years, annual fee, other fee), value with each fee.
VALID_FRAMES = [
    (7, (-10, 1, 0, 0), 3187.91, 3187.91),
    (8, (-10, 15, 0, 0), 18374.37, 18374.37),
    (9, (8, 1, 0, 0), 3566.78, 3566.78),
    (10, (8, 15, 0, 0), 70693.43, 70693.43),
    (11, (-10, 1, 0, 0.5), 3187.91, 3178.26),
    (12, (-10, 15, 0, 0.5), 18374.37, 17863.73),
    (13, (8, 1, 0, 0.5), 3566.78, 3555.59),
    (14, (8, 15, 0, 0.5), 70693.43, 67541.56),
    (15, (-10, 1, 1.5, 0), 3158.93, 3187.91),
    (16, (-10, 15, 1.5, 0), 16899.51, 18374.37),
    (17, (8, 1, 1.5, 0), 3533.20, 3566.78),
    (18, (8, 15, 1.5, 0), 61698.02, 70693.43),
    (19, (-10, 1, 1.5, 0.5), 3158.93, 3178.26),
    (20, (-10, 15, 1.5, 0.5), 16899.51, 17863.73),
    (21, (8, 1, 1.5, 0.5), 3533.20, 3555.59),
    (22, (8, 15, 1.5, 0.5), 61698.02, 67541.56),
]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the TSLgenerator frames."""

    def test_error_frames(self):
        """Frames 1 to 6: expected ValueError."""
        for frame, inputs in ERROR_FRAMES:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    fee_impact(*inputs)

    def test_valid_frames(self):
        """Frames 7 to 22: expected values as listed above."""
        for frame, inputs, with_fee, with_other in VALID_FRAMES:
            with self.subTest(frame=frame):
                result = fee_impact(1000, 200, *inputs)
                self.assertAlmostEqual(with_fee, result["value_with_fee"], 2)
                self.assertAlmostEqual(
                    with_other, result["value_with_other_fee"], 2)


if __name__ == "__main__":
    unittest.main()
