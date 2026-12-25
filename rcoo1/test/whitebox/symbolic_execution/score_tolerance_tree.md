# RHEMA-02: symbolic execution of score_tolerance

Every parameter starts as a symbol with its own name instead of a value. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Constraints that reject the input

| Constraint | Condition |
|---|---|
| C1 | `not isinstance(answers, (list, tuple))` |
| C2 | `len(answers) != 5` |
| C3 | `any(type(x) is not int for x in answers)` |
| C4 | `any(x < 1 for x in answers)` |
| C5 | `any(x > 4 for x in answers)` |

"valid" below means that all of these are false: ¬C1 ∧ … ∧ ¬C5.

A loop is treated by the condition that decides its result, such as "any answer is below 1", so paths that differ only in the number of repeats are grouped. The loop tests cover the repeats.

## Symbolic tree

Some valid inputs meet more than one condition, or a path not listed here. The 6 valid paths below were chosen so that every branch is reached, not every combination of branches.

```mermaid
flowchart TD
    S(["score_tolerance"])
    S --> C1
    C1{"C1: not isinstance(answers, (list, tuple))"}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> C2
    C2{"C2: len(answers) != 5"}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3
    C3{"C3: any(type(x) is not int for x in answers)"}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4
    C4{"C4: any(x &lt; 1 for x in answers)"}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> C5
    C5{"C5: any(x &gt; 4 for x in answers)"}
    C5 -- true --> P5["P5: ValueError"]
    C5 -- false --> V
    V(["input is valid"])
    V -- "sum(answers) &lt;= 9 and answers[:2] not in ([1, 4], [4, 1])" --> P6["P6: low score"]
    V -- "9 &lt; sum(answers) &lt;= 15 and answers[:2] not in ([1, 4], [4, 1])" --> P7["P7: medium score"]
    V -- "sum(answers) &gt; 15" --> P8["P8: high score"]
    V -- "9 &lt; sum(answers) &lt;= 15 and answers[:2] == [1, 4]" --> P9["P9: sells but wants growth"]
    V -- "9 &lt; sum(answers) &lt;= 15 and answers[:2] == [4, 1]" --> P10["P10: buys but wants steady"]
    V -- "sum(answers) &lt;= 9 and answers[:2] in ([1, 4], [4, 1])" --> P11["P11: low and inconsistent"]
```

## Path conditions and test inputs

Inputs not mentioned keep the seed values:

| Input | Value |
|---|---|
| answers | `[2, 2, 2, 2, 2]` |

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| P1 | C1 | `answers = "22222"` | ValueError |
| P2 | ¬C1 ∧ C2 | `answers = [2, 2, 2, 2]` | ValueError |
| P3 | ¬C1 ∧ ¬C2 ∧ C3 | `answers = [2, 2.5, 2, 2, 2]` | ValueError |
| P4 | ¬C1 ∧ … ∧ ¬C3 ∧ C4 | `answers = [0, 2, 2, 2, 2]` | ValueError |
| P5 | ¬C1 ∧ … ∧ ¬C4 ∧ C5 | `answers = [2, 2, 2, 2, 5]` | ValueError |
| P6 | valid ∧ `sum(answers) <= 9 and answers[:2] not in ([1, 4], [4, 1])` | `answers = [1, 2, 2, 2, 2]` | score: 9, level: low, consistent: True |
| P7 | valid ∧ `9 < sum(answers) <= 15 and answers[:2] not in ([1, 4], [4, 1])` | `seed input` | score: 10, level: medium, consistent: True |
| P8 | valid ∧ `sum(answers) > 15` | `answers = [4, 4, 4, 3, 3]` | score: 18, level: high, consistent: True |
| P9 | valid ∧ `9 < sum(answers) <= 15 and answers[:2] == [1, 4]` | `answers = [1, 4, 2, 2, 2]` | score: 11, level: medium, consistent: False |
| P10 | valid ∧ `9 < sum(answers) <= 15 and answers[:2] == [4, 1]` | `answers = [4, 1, 2, 2, 2]` | score: 11, level: medium, consistent: False |
| P11 | valid ∧ `sum(answers) <= 9 and answers[:2] in ([1, 4], [4, 1])` | `answers = [1, 4, 1, 1, 1]` | score: 8, level: low, consistent: False |

The tests are in `test_score_tolerance.py`, one for each path.
