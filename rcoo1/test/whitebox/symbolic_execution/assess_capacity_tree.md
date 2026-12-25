# RHEMA-03: symbolic execution of assess_capacity

Every parameter starts as a symbol with its own name instead of a value. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Constraints that reject the input

| Constraint | Condition |
|---|---|
| C1 | `type(annual_income) not in (int, float)` |
| C2 | `not math.isfinite(annual_income)` |
| C3 | `annual_income < 0` |
| C4 | `type(monthly_expenses) not in (int, float)` |
| C5 | `not math.isfinite(monthly_expenses)` |
| C6 | `monthly_expenses < 0` |
| C7 | `type(savings) not in (int, float)` |
| C8 | `not math.isfinite(savings)` |
| C9 | `savings < 0` |
| C10 | `type(debt) not in (int, float)` |
| C11 | `not math.isfinite(debt)` |
| C12 | `debt < 0` |
| C13 | `type(years) is not int` |
| C14 | `years < 0` |
| C15 | `years > 60` |

"valid" below means that all of these are false: ¬C1 ∧ … ∧ ¬C15.

A loop is treated by the condition that decides its result, such as "any answer is below 1", so paths that differ only in the number of repeats are grouped. The loop tests cover the repeats.

## Symbolic tree

Some valid inputs meet more than one condition, or a path not listed here. The 9 valid paths below were chosen so that every branch is reached, not every combination of branches.

```mermaid
flowchart TD
    S(["assess_capacity"])
    S --> C1
    C1{"C1: type(annual_income) not in (int, float)"}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> C2
    C2{"C2: not math.isfinite(annual_income)"}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3
    C3{"C3: annual_income &lt; 0"}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4
    C4{"C4: type(monthly_expenses) not in (int, float)"}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> C5
    C5{"C5: not math.isfinite(monthly_expenses)"}
    C5 -- true --> P5["P5: ValueError"]
    C5 -- false --> C6
    C6{"C6: monthly_expenses &lt; 0"}
    C6 -- true --> P6["P6: ValueError"]
    C6 -- false --> C7
    C7{"C7: type(savings) not in (int, float)"}
    C7 -- true --> P7["P7: ValueError"]
    C7 -- false --> C8
    C8{"C8: not math.isfinite(savings)"}
    C8 -- true --> P8["P8: ValueError"]
    C8 -- false --> C9
    C9{"C9: savings &lt; 0"}
    C9 -- true --> P9["P9: ValueError"]
    C9 -- false --> C10
    C10{"C10: type(debt) not in (int, float)"}
    C10 -- true --> P10["P10: ValueError"]
    C10 -- false --> C11
    C11{"C11: not math.isfinite(debt)"}
    C11 -- true --> P11["P11: ValueError"]
    C11 -- false --> C12
    C12{"C12: debt &lt; 0"}
    C12 -- true --> P12["P12: ValueError"]
    C12 -- false --> C13
    C13{"C13: type(years) is not int"}
    C13 -- true --> P13["P13: ValueError"]
    C13 -- false --> C14
    C14{"C14: years &lt; 0"}
    C14 -- true --> P14["P14: ValueError"]
    C14 -- false --> C15
    C15{"C15: years &gt; 60"}
    C15 -- true --> P15["P15: ValueError"]
    C15 -- false --> V
    V(["input is valid"])
    V -- "annual_income / 12 &lt; monthly_expenses" --> P16["P16: overspending"]
    V -- "monthly_expenses &gt; 0 and savings / monthly_expenses &lt; 3 and annual_income / 12 &gt;= monthly_expenses" --> P17["P17: little saved"]
    V -- "years &lt; 5 and savings / monthly_expenses &gt;= 6 and debt == 0" --> P18["P18: money needed soon"]
    V -- "years &lt; 10 and debt &gt; savings and savings / monthly_expenses &lt; 6 and annual_income / 12 == monthly_expenses" --> P19["P19: too few points"]
    V -- "3 &lt;= savings / monthly_expenses &lt; 6 and 0 &lt; debt &lt;= savings and 5 &lt;= years &lt; 10" --> P20["P20: several medium factors"]
    V -- "debt &gt; savings and savings / monthly_expenses &gt;= 6 and years &gt;= 10" --> P21["P21: large debt"]
    V -- "0 &lt; annual_income / 12 - monthly_expenses &lt; 0.2 * annual_income / 12 and debt == 0" --> P22["P22: small spare income"]
    V -- "monthly_expenses == 0" --> P23["P23: no expenses"]
    V -- "savings / monthly_expenses &gt;= 6 and annual_income / 12 - monthly_expenses &gt;= 0.2 * annual_income / 12 and debt == 0 and years &gt;= 10" --> P24["P24: every factor strong"]
```

## Path conditions and test inputs

Inputs not mentioned keep the seed values:

| Input | Value |
|---|---|
| annual_income | `36000` |
| monthly_expenses | `2000` |
| savings | `12000` |
| debt | `0` |
| years | `10` |

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| P1 | C1 | `annual_income = "100"` | ValueError |
| P2 | ¬C1 ∧ C2 | `annual_income = float("inf")` | ValueError |
| P3 | ¬C1 ∧ ¬C2 ∧ C3 | `annual_income = -1` | ValueError |
| P4 | ¬C1 ∧ … ∧ ¬C3 ∧ C4 | `monthly_expenses = "100"` | ValueError |
| P5 | ¬C1 ∧ … ∧ ¬C4 ∧ C5 | `monthly_expenses = float("inf")` | ValueError |
| P6 | ¬C1 ∧ … ∧ ¬C5 ∧ C6 | `monthly_expenses = -1` | ValueError |
| P7 | ¬C1 ∧ … ∧ ¬C6 ∧ C7 | `savings = "100"` | ValueError |
| P8 | ¬C1 ∧ … ∧ ¬C7 ∧ C8 | `savings = float("inf")` | ValueError |
| P9 | ¬C1 ∧ … ∧ ¬C8 ∧ C9 | `savings = -1` | ValueError |
| P10 | ¬C1 ∧ … ∧ ¬C9 ∧ C10 | `debt = "100"` | ValueError |
| P11 | ¬C1 ∧ … ∧ ¬C10 ∧ C11 | `debt = float("inf")` | ValueError |
| P12 | ¬C1 ∧ … ∧ ¬C11 ∧ C12 | `debt = -1` | ValueError |
| P13 | ¬C1 ∧ … ∧ ¬C12 ∧ C13 | `years = 5.5` | ValueError |
| P14 | ¬C1 ∧ … ∧ ¬C13 ∧ C14 | `years = -1` | ValueError |
| P15 | ¬C1 ∧ … ∧ ¬C14 ∧ C15 | `years = 61` | ValueError |
| P16 | valid ∧ `annual_income / 12 < monthly_expenses` | `monthly_expenses = 3001, savings = 20000` | level: low, points: 6, months_covered: 6.7 |
| P17 | valid ∧ `monthly_expenses > 0 and savings / monthly_expenses < 3 and annual_income / 12 >= monthly_expenses` | `savings = 5000` | level: low, points: 6, months_covered: 2.5 |
| P18 | valid ∧ `years < 5 and savings / monthly_expenses >= 6 and debt == 0` | `years = 4` | level: low, points: 6, months_covered: 6.0 |
| P19 | valid ∧ `years < 10 and debt > savings and savings / monthly_expenses < 6 and annual_income / 12 == monthly_expenses` | `monthly_expenses = 3000, savings = 9000, debt = 9001, years = 5` | level: low, points: 2, months_covered: 3.0 |
| P20 | valid ∧ `3 <= savings / monthly_expenses < 6 and 0 < debt <= savings and 5 <= years < 10` | `savings = 6000, debt = 6000, years = 5` | level: medium, points: 5, months_covered: 3.0 |
| P21 | valid ∧ `debt > savings and savings / monthly_expenses >= 6 and years >= 10` | `debt = 12001` | level: medium, points: 6, months_covered: 6.0 |
| P22 | valid ∧ `0 < annual_income / 12 - monthly_expenses < 0.2 * annual_income / 12 and debt == 0` | `monthly_expenses = 2500, savings = 15000` | level: high, points: 7, months_covered: 6.0 |
| P23 | valid ∧ `monthly_expenses == 0` | `monthly_expenses = 0` | level: high, points: 8, months_covered: float(inf) |
| P24 | valid ∧ `savings / monthly_expenses >= 6 and annual_income / 12 - monthly_expenses >= 0.2 * annual_income / 12 and debt == 0 and years >= 10` | `seed input` | level: high, points: 8, months_covered: 6.0 |

The tests are in `test_assess_capacity.py`, one for each path.
