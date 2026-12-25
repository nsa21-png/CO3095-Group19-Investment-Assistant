"""RHEMA-02: risk tolerance questionnaire."""

# Each question has four answers, scored 1 (cautious) to 4 (adventurous).
QUESTIONS = [
    ("If your investments fell 20% in a month, what would you do?",
     ("Sell everything", "Sell some", "Wait", "Buy more")),
    ("Which result would you prefer over ten years?",
     ("Small but steady growth", "Modest growth with small dips",
      "Good growth with some large dips",
      "The highest growth, whatever the dips")),
    ("What is the largest yearly loss you could accept?",
     ("None", "Up to 10%", "Up to 25%", "More than 25%")),
    ("How do you feel about taking financial risks?",
     ("I avoid them", "I am careful", "I accept them", "I enjoy them")),
    ("How often would a falling balance worry you?",
     ("Every day", "Often", "Sometimes", "Hardly ever")),
]
LOWEST_ANSWER = 1
HIGHEST_ANSWER = 4
FALL_QUESTION = 0
GROWTH_QUESTION = 1
MAX_LOW_SCORE = 9
MAX_MEDIUM_SCORE = 15


def score_tolerance(answers):
    """Turn the questionnaire answers into a risk tolerance level.

    Args:
        answers: One whole number from 1 to 4 for each question, in order.

    Returns:
        A dictionary with score (5 to 20), level (low, medium or high) and
        consistent. Answers are inconsistent when someone who would sell
        everything after a fall also wants the highest growth, or the
        other way round.

    Raises:
        ValueError: If answers are missing or outside 1 to 4.
    """
    if not isinstance(answers, (list, tuple)):
        raise ValueError("Answers must be a list.")
    if len(answers) != len(QUESTIONS):
        raise ValueError(f"Answer all {len(QUESTIONS)} questions.")

    score = 0
    for number, answer in enumerate(answers, start=1):
        if type(answer) is not int:
            raise ValueError(f"Answer {number} must be a whole number.")
        if answer < LOWEST_ANSWER or answer > HIGHEST_ANSWER:
            raise ValueError(f"Answer {number} must be from 1 to 4.")
        score += answer

    if score <= MAX_LOW_SCORE:
        level = "low"
    elif score <= MAX_MEDIUM_SCORE:
        level = "medium"
    else:
        level = "high"

    pair = (answers[FALL_QUESTION], answers[GROWTH_QUESTION])
    consistent = True
    if pair == (LOWEST_ANSWER, HIGHEST_ANSWER):
        consistent = False
    elif pair == (HIGHEST_ANSWER, LOWEST_ANSWER):
        consistent = False

    return {"score": score, "level": level, "consistent": consistent}
