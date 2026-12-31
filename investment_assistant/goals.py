"""RHEMA-07: set financial goals."""

from investment_assistant.validation import check_amount, check_whole

# In order from most to least important.
PRIORITIES = ("high", "medium", "low")
MAX_GOALS = 10
MAX_NAME_LENGTH = 40
MAX_YEARS = 50


def goal_order(goal):
    """Return values that order goals by priority, then by deadline."""
    return PRIORITIES.index(goal["priority"]), goal["years"]


def add_goal(goals, name, target, saved, years, priority):
    """Add a financial goal, keeping the most important goals first.

    Args:
        goals: The list of goals so far. It is not changed.
        name: Goal name of up to 40 characters, different from the others.
        target: Amount needed in pounds, above zero.
        saved: Amount already saved in pounds, below the target.
        years: Whole years until the deadline, from 1 to 50.
        priority: high, medium or low.

    Returns:
        A dictionary with goals (the new list, in order) and remaining (the
        amount still to save).

    Raises:
        ValueError: If a value is not allowed or there are already 10 goals.
    """
    if len(goals) >= MAX_GOALS:
        raise ValueError("You can have up to 10 goals.")

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Goal name cannot be empty.")
    name = name.strip()
    if len(name) > MAX_NAME_LENGTH:
        raise ValueError("Goal name cannot exceed 40 characters.")
    for goal in goals:
        if goal["name"].lower() == name.lower():
            raise ValueError("You already have a goal with that name.")

    check_amount("Target", target)
    check_amount("Amount saved", saved)
    if target == 0:
        raise ValueError("Target must be above zero.")
    if saved >= target:
        raise ValueError("You have already reached that target.")
    check_whole("Years", years, 1, MAX_YEARS)
    if priority not in PRIORITIES:
        raise ValueError("Priority must be high, medium or low.")

    new_goal = {"name": name, "target": target, "saved": saved,
                "years": years, "priority": priority}

    # Count the goals that come before the new one, then put it after them.
    position = 0
    for goal in goals:
        if goal_order(goal) <= goal_order(new_goal):
            position += 1
    return {"goals": goals[:position] + [new_goal] + goals[position:],
            "remaining": round(target - saved, 2)}
