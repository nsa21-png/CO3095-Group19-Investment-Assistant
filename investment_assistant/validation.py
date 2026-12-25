"""Input checks shared by the investor planning functions."""

import math


def check_amount(label, value):
    """Raise ValueError unless value is a finite number of zero or more."""
    if type(value) not in (int, float):
        raise ValueError(f"{label} must be a number.")
    if not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number.")
    if value < 0:
        raise ValueError(f"{label} cannot be negative.")


def check_whole(label, value, low, high):
    """Raise ValueError unless value is a whole number from low to high."""
    if type(value) is not int:
        raise ValueError(f"{label} must be a whole number.")
    if value < low or value > high:
        raise ValueError(f"{label} must be from {low} to {high}.")
