"""RHEMA-04: final risk profile."""

# In order from least to most risk.
LEVELS = ("low", "medium", "high")
EXPERIENCE_LEVELS = ("beginner", "intermediate", "advanced")


def final_risk_profile(tolerance, capacity, experience, consistent):
    """Combine tolerance and capacity into one risk level.

    The lower of the two is used, so the result is never more than the
    investor can bear. High is also reduced to medium for a beginner, or
    when two questionnaire answers disagree.

    Args:
        tolerance: Risk tolerance: low, medium or high.
        capacity: Capacity for loss: low, medium or high.
        experience: beginner, intermediate or advanced.
        consistent: True if the questionnaire answers agree.

    Returns:
        A dictionary with level (low, medium or high) and limited_by (what
        decided it: tolerance, capacity, both, experience or answers).

    Raises:
        ValueError: If a value is not one of those listed.
    """
    for label, value in (("Tolerance", tolerance), ("Capacity", capacity)):
        if value not in LEVELS:
            raise ValueError(f"{label} must be low, medium or high.")
    if experience not in EXPERIENCE_LEVELS:
        raise ValueError("Invalid investment experience.")
    if type(consistent) is not bool:
        raise ValueError("Consistent must be True or False.")

    # Start with the lower of the two levels.
    tolerance_rank = LEVELS.index(tolerance)
    capacity_rank = LEVELS.index(capacity)
    if tolerance_rank < capacity_rank:
        level, limited_by = tolerance, "tolerance"
    elif capacity_rank < tolerance_rank:
        level, limited_by = capacity, "capacity"
    else:
        level, limited_by = tolerance, "both"

    # High risk needs some experience and answers that agree.
    if level == "high" and experience == "beginner":
        level, limited_by = "medium", "experience"
    elif level == "high" and not consistent:
        level, limited_by = "medium", "answers"

    return {"level": level, "limited_by": limited_by}
