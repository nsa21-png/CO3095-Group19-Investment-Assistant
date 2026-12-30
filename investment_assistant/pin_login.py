"""RHEMA-05: PIN authentication.

The PIN itself is never saved, only a salted hash of it. The PIN controls
who can open the program. It does not encrypt the saved files.
"""

import hashlib
import hmac
import json
import os

MIN_LENGTH = 4
MAX_LENGTH = 8
MAX_REPEATS = 2
MAX_ATTEMPTS = 3
LOCK_SECONDS = 300
HASH_ROUNDS = 100_000
DIGITS = "0123456789"
RECORD_KEYS = {"salt", "hash", "failed", "locked_until"}


def hash_pin(pin, salt):
    """Return the salted hash of a PIN as text."""
    return hashlib.pbkdf2_hmac(
        "sha256", pin.encode(), bytes.fromhex(salt), HASH_ROUNDS).hex()


def create_pin(pin, confirmation):
    """Check a new PIN and return the record to save.

    Args:
        pin: 4 to 8 digits as text. It cannot have the same digit three
            times in a row, such as 1112, or be a run, such as 1234 or 4321.
        confirmation: The same PIN typed again.

    Returns:
        A dictionary with salt, hash, failed (wrong PINs in a row) and
        locked_until (a time in seconds, or 0 when not locked).

    Raises:
        ValueError: If the PIN is not allowed or the two do not match.
    """
    if (not isinstance(pin, str) or not pin.isascii()
            or not pin.isdigit()):
        raise ValueError("PIN must contain only digits.")
    if len(pin) < MIN_LENGTH or len(pin) > MAX_LENGTH:
        raise ValueError("PIN must have 4 to 8 digits.")
    repeats = 1
    for previous, digit in zip(pin, pin[1:]):
        repeats = repeats + 1 if digit == previous else 1
        if repeats > MAX_REPEATS:
            raise ValueError("PIN cannot have a digit 3 times in a row.")
    if pin in DIGITS or pin in DIGITS[::-1]:
        raise ValueError("PIN cannot be a run of digits.")
    if pin != confirmation:
        raise ValueError("The PINs do not match.")

    salt = os.urandom(16).hex()
    return {"salt": salt, "hash": hash_pin(pin, salt),
            "failed": 0, "locked_until": 0}


def log_in(record, pin, now):
    """Check a PIN and count the wrong attempts.

    Three wrong PINs in a row lock the login for five minutes. After that
    the count starts again.

    Args:
        record: The record from create_pin or an earlier log_in.
        pin: The PIN the user typed, as text.
        now: The current time in seconds.

    Returns:
        A dictionary with status (ok, wrong or locked), attempts_left and
        the new record to save. The old record is not changed.

    Raises:
        ValueError: If pin is not text.
    """
    if not isinstance(pin, str):
        raise ValueError("PIN must be text.")
    if now < record["locked_until"]:
        return {"status": "locked", "attempts_left": 0, "record": record}

    failed = record["failed"]
    if record["locked_until"] > 0:
        failed = 0  # The lock has finished, so start counting again.

    if hmac.compare_digest(hash_pin(pin, record["salt"]), record["hash"]):
        status, failed, locked_until = "ok", 0, 0
    elif failed + 1 >= MAX_ATTEMPTS:
        status, failed, locked_until = "locked", failed + 1, now + LOCK_SECONDS
    else:
        status, failed, locked_until = "wrong", failed + 1, 0

    return {"status": status, "attempts_left": MAX_ATTEMPTS - failed,
            "record": {**record, "failed": failed,
                       "locked_until": locked_until}}


def save_pin(record, path):
    """Save the PIN record as a JSON text file."""
    with open(path, "w", encoding="utf-8") as file:
        json.dump(record, file, indent=2)


def load_pin(path):
    """Return the saved PIN record, or None if no PIN has been set.

    Raises:
        ValueError: If the file has been damaged.
    """
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as file:
            record = json.load(file)
    except ValueError:
        raise ValueError("The saved PIN file is damaged.") from None
    if not isinstance(record, dict) or set(record) != RECORD_KEYS:
        raise ValueError("The saved PIN file is damaged.")
    return record
