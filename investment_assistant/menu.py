"""Shared text menu functions for the Financial Investment Assistant."""

import math


def run_menu(title, options):
    """Show numbered options and run the chosen one until the user leaves.

    Args:
        title: Heading shown above the options.
        options: List of (name, function) pairs.
    """
    while True:
        print(f"\n{title}")
        for number, (name, _) in enumerate(options, start=1):
            print(f"{number}. {name}")
        print("0. Back or exit")
        choice = read_number("Choose an option: ", int)
        if choice == 0:
            return
        if choice < 0 or choice > len(options):
            print("That option is not on the list.")
            continue
        try:
            options[choice - 1][1]()
        except ValueError as error:
            print(f"Please check your answers. {error}")


def read_number(prompt, convert=float):
    """Ask until the user types a number, then return it.

    Args:
        prompt: Question to show.
        convert: float for any number, int for a whole number.
    """
    while True:
        try:
            value = convert(input(prompt))
        except ValueError:
            print("Please enter a number, such as 5.")
            continue
        if math.isfinite(value):
            return value
        print("Please enter a number, such as 5.")
