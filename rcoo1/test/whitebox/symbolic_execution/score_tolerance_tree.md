# RHEMA-02: symbolic execution of score_tolerance

Every parameter starts as a symbol with its own name instead of a value. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Step 1: input checks

| Constraint | Condition |
|---|---|
| C1 | `not isinstance(answers, (list, tuple))` |
| C2 | `len(answers) != 5` |
| C3 | `any(type(x) is not int for x in answers)` |
| C4 | `any(x < 1 for x in answers)` |
| C5 | `any(x > 4 for x in answers)` |

A loop is treated by the condition that decides its result, so paths that differ only in the number of repeats are grouped. The loop tests cover the repeats.

```mermaid
flowchart TD
    S(["score_tolerance"])
    S --> C1
    C1{{"C1: not isinstance(answers, (list, tuple))"}}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> C2
    C2{{"C2: len(answers) != 5"}}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3
    C3{{"C3: any(type(x) is not int for x in answers)"}}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4
    C4{{"C4: any(x &lt; 1 for x in answers)"}}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> C5
    C5{{"C5: any(x &gt; 4 for x in answers)"}}
    C5 -- true --> P5["P5: ValueError"]
    C5 -- false --> V
    V(["input is valid"])
```

"valid" below means that all of these are false: ¬C1 ∧ … ∧ ¬C5.

## Step 2: decisions for a valid input

| Decision | Condition |
|---|---|
| D1 | `sum(answers) <= 9` |
| D2 | `sum(answers) <= 15` |
| D3 | `answers[0] == 1 and answers[1] == 4` |
| D4 | `answers[0] == 4 and answers[1] == 1` |

The score and the two flags do not depend on each other, so there are 3 × 3 = 9 valid paths. All nine are possible, and all nine are tested.

Each box is one decision, in the order the code makes it. The same decision can appear in more than one place, because it is reached by different paths.

```mermaid
flowchart TD
    V(["input is valid"]) --> N1
    N1{{"D1: sum(answers) &lt;= 9"}}
    N2{{"D3: answers[0] == 1 and answers[1] == 4"}}
    P6["P6: low, not consistent"]
    N2 -- true --> P6
    N3{{"D4: answers[0] == 4 and answers[1] == 1"}}
    P7["P7: low, not consistent"]
    N3 -- true --> P7
    P8["P8: low, consistent"]
    N3 -- false --> P8
    N2 -- false --> N3
    N1 -- true --> N2
    N4{{"D2: sum(answers) &lt;= 15"}}
    N5{{"D3: answers[0] == 1 and answers[1] == 4"}}
    P9["P9: medium, not consistent"]
    N5 -- true --> P9
    N6{{"D4: answers[0] == 4 and answers[1] == 1"}}
    P10["P10: medium, not consistent"]
    N6 -- true --> P10
    P11["P11: medium, consistent"]
    N6 -- false --> P11
    N5 -- false --> N6
    N4 -- true --> N5
    N7{{"D3: answers[0] == 1 and answers[1] == 4"}}
    P12["P12: high, not consistent"]
    N7 -- true --> P12
    N8{{"D4: answers[0] == 4 and answers[1] == 1"}}
    P13["P13: high, not consistent"]
    N8 -- true --> P13
    P14["P14: high, consistent"]
    N8 -- false --> P14
    N7 -- false --> N8
    N4 -- false --> N7
    N1 -- false --> N4
```

## Path conditions and test inputs

¬ means the decision is false. Inputs not mentioned keep the seed values:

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
| P6 | valid ∧ D1 ∧ D3 | `answers = [1, 4, 1, 1, 1]` | score: 8, level: low, consistent: False |
| P7 | valid ∧ D1 ∧ ¬D3 ∧ D4 | `answers = [4, 1, 1, 1, 1]` | score: 8, level: low, consistent: False |
| P8 | valid ∧ D1 ∧ ¬D3 ∧ ¬D4 | `answers = [1, 2, 2, 2, 2]` | score: 9, level: low, consistent: True |
| P9 | valid ∧ ¬D1 ∧ D2 ∧ D3 | `answers = [1, 4, 2, 2, 2]` | score: 11, level: medium, consistent: False |
| P10 | valid ∧ ¬D1 ∧ D2 ∧ ¬D3 ∧ D4 | `answers = [4, 1, 2, 2, 2]` | score: 11, level: medium, consistent: False |
| P11 | valid ∧ ¬D1 ∧ D2 ∧ ¬D3 ∧ ¬D4 | `seed input` | score: 10, level: medium, consistent: True |
| P12 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 | `answers = [1, 4, 4, 4, 4]` | score: 17, level: high, consistent: False |
| P13 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ D4 | `answers = [4, 1, 4, 4, 3]` | score: 16, level: high, consistent: False |
| P14 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ ¬D4 | `answers = [4, 4, 4, 3, 3]` | score: 18, level: high, consistent: True |

The tests are in `test_score_tolerance.py`, one for each path.
