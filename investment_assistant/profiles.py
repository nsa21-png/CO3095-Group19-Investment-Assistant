from dataclasses import dataclass
import math


@dataclass
class InvestorProfile:
    name: str
    age: int
    annual_income: float
    monthly_expenses: float
    savings: float
    experience: str

def create_profile(
    name, age, annual_income,
    monthly_expenses, savings, experience
    ):

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Name cannot be empty.")

    if len(name.strip()) > 50:
        raise ValueError("Name cannot exceed 50 characters.")

    if type(age) is not int:
        raise ValueError("Age must be a whole number.")

    if age < 18 or age > 120:
        raise ValueError("Age must be between 18 and 120.")

    amounts = {
        "Annual income": annual_income,
        "Monthly expenses": monthly_expenses,
        "Savings": savings
    }

    for field, value in amounts.items():
        if type(value) not in (int, float):
            raise ValueError(f"{field} must be a number.")

        if not math.isfinite(value):
            raise ValueError(f"{field} must be a finite number.")

        if value < 0:
            raise ValueError(f"{field} cannot be negative.")

    if not isinstance(experience, str):
        raise ValueError("Experience must be text.")

    experience = experience.strip().lower()

    if experience not in ("beginner", "intermediate", "advanced"):
        raise ValueError("Invalid investment experience.")

    return InvestorProfile(
        name.strip(),
        age,
        annual_income,
        monthly_expenses,
        savings,
        experience
    )



