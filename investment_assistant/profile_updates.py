"""RHEMA-06: update an investor profile."""

from dataclasses import asdict

from investment_assistant.profiles import InvestorProfile, create_profile

MONEY_FIELDS = ("annual_income", "monthly_expenses", "savings")


def update_profile(profile, changes):
    """Return a new profile with some details changed.

    create_profile checks every value again, so an update can never leave
    an invalid profile. The original profile is not changed.

    Args:
        profile: The current InvestorProfile.
        changes: A dictionary of field names and their new values.

    Returns:
        A dictionary with profile (the new one), changed (the fields that
        are different), check_capacity (True if an amount of money changed)
        and check_risk (True if experience changed).

    Raises:
        ValueError: If a field or value is not allowed, or nothing changes.
    """
    if not isinstance(profile, InvestorProfile):
        raise ValueError("Create an investor profile first.")
    if not isinstance(changes, dict) or not changes:
        raise ValueError("Enter at least one change.")

    old = asdict(profile)
    for field in changes:
        if field not in old:
            raise ValueError(f"Unknown profile detail: {field}.")

    # Put the changes over the old details, then check them all again.
    details = asdict(profile)
    details.update(changes)
    updated = create_profile(**details)
    new = asdict(updated)

    # Work out what changed and which advice it affects.
    changed = []
    check_capacity = False
    check_risk = False
    for field in old:
        if new[field] != old[field]:
            changed.append(field)
            if field in MONEY_FIELDS:
                check_capacity = True
            elif field == "experience":
                check_risk = True
    if not changed:
        raise ValueError("The new details are the same as before.")

    return {"profile": updated, "changed": changed,
            "check_capacity": check_capacity, "check_risk": check_risk}
