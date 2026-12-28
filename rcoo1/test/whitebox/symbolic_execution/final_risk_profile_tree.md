# RHEMA-04: symbolic execution of final_risk_profile

Every parameter starts as a symbol with its own name instead of a value. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Step 1: input checks

| Constraint | Condition |
|---|---|
| C1 | `tolerance not in ("low", "medium", "high")` |
| C2 | `capacity not in ("low", "medium", "high")` |
| C3 | `experience not in ("beginner", "intermediate", "advanced")` |
| C4 | `type(consistent) is not bool` |

A loop is treated by the condition that decides its result, so paths that differ only in the number of repeats are grouped. The loop tests cover the repeats.

```mermaid
flowchart TD
    S(["final_risk_profile"])
    S --> C1
    C1{{"C1: tolerance not in ('low', 'medium', 'high')"}}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> C2
    C2{{"C2: capacity not in ('low', 'medium', 'high')"}}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3
    C3{{"C3: experience not in ('beginner', 'intermediate', 'advanced')"}}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4
    C4{{"C4: type(consistent) is not bool"}}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> V
    V(["input is valid"])
```

"valid" below means that all of these are false: ¬C1 ∧ … ∧ ¬C4.

## Step 2: decisions for a valid input

| Decision | Condition |
|---|---|
| D1 | `tolerance is lower than capacity` |
| D2 | `capacity is lower than tolerance` |
| D3 | `level == "high"` |
| D4 | `experience == "beginner"` |
| D5 | `not consistent` |

The levels are ordered low, medium, high. In D3, `level` is the lower of tolerance and capacity.

If D1 or D2 is true, one level is lower than the other, so the result cannot be high. D3 would always be false there, so it is left out and the path ends.

There are 6 possible valid paths, and all six are tested.

Each box is one decision, in the order the code makes it. The same decision can appear in more than one place, because it is reached by different paths.

```mermaid
flowchart TD
    V(["input is valid"]) --> N1
    N1{{"D1: tolerance is lower than capacity"}}
    P5["P5: low, limited by tolerance"]
    N1 -- true --> P5
    N2{{"D2: capacity is lower than tolerance"}}
    P6["P6: medium, limited by capacity"]
    N2 -- true --> P6
    N3{{"D3: level == 'high'"}}
    N4{{"D4: experience == 'beginner'"}}
    P7["P7: medium, limited by experience"]
    N4 -- true --> P7
    N5{{"D5: not consistent"}}
    P8["P8: medium, limited by answers"]
    N5 -- true --> P8
    P9["P9: high, limited by both"]
    N5 -- false --> P9
    N4 -- false --> N5
    N3 -- true --> N4
    P10["P10: medium, limited by both"]
    N3 -- false --> P10
    N2 -- false --> N3
    N1 -- false --> N2
```

## Path conditions and test inputs

¬ means the decision is false. Inputs not mentioned keep the seed values:

| Input | Value |
|---|---|
| tolerance | `"high"` |
| capacity | `"high"` |
| experience | `"advanced"` |
| consistent | `True` |

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| P1 | C1 | `tolerance = "extreme"` | ValueError |
| P2 | ¬C1 ∧ C2 | `capacity = "none"` | ValueError |
| P3 | ¬C1 ∧ ¬C2 ∧ C3 | `experience = "expert"` | ValueError |
| P4 | ¬C1 ∧ … ∧ ¬C3 ∧ C4 | `consistent = "yes"` | ValueError |
| P5 | valid ∧ D1 | `tolerance = "low"` | level: low, limited_by: tolerance |
| P6 | valid ∧ ¬D1 ∧ D2 | `capacity = "medium"` | level: medium, limited_by: capacity |
| P7 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ D4 | `experience = "beginner"` | level: medium, limited_by: experience |
| P8 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ ¬D4 ∧ D5 | `consistent = False` | level: medium, limited_by: answers |
| P9 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ ¬D4 ∧ ¬D5 | `seed input` | level: high, limited_by: both |
| P10 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 | `tolerance = "medium", capacity = "medium"` | level: medium, limited_by: both |

The tests are in `test_final_risk_profile.py`, one for each path.
