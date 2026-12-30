"""Text prompts for setting a PIN and logging in with it."""

import time

from investment_assistant.pin_login import (
    create_pin, load_pin, log_in, save_pin)

PIN_FILE = "pin.json"


def unlock(path=PIN_FILE):
    """RHEMA-05: Ask for the PIN and return True if the user may go in.

    Anyone may go in until a PIN has been set.
    """
    try:
        record = load_pin(path)
    except ValueError as error:
        print(error)
        return False
    if record is None:
        return True

    while True:
        result = log_in(record, input("Enter your PIN: "), time.time())
        record = result["record"]
        save_pin(record, path)
        if result["status"] == "ok":
            return True
        if result["status"] == "locked":
            print("Too many wrong PINs. Please wait 5 minutes.")
            return False
        print(f"Wrong PIN. Attempts left: {result['attempts_left']}")


def set_pin(path=PIN_FILE):
    """RHEMA-05: Set a PIN, or replace the old one."""
    save_pin(create_pin(input("New PIN (4 to 8 digits): "),
                        input("Type it again: ")), path)
    print("PIN saved. You will need it next time you start the program.")
