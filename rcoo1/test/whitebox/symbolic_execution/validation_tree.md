# RHEMA-03: symbolic execution of check_amount and check_whole

These two short functions check the numbers for assess_capacity. Every parameter starts as a symbol with its own name instead of a value. Each function has 4 possible paths, and all of them are tested.

## check_amount

```mermaid
flowchart TD
    S(["check_amount"]) --> C1
    C1{{"C1: type is not int or float"}}
    C1 -- true --> A1["A1: ValueError"]
    C1 -- false --> C2
    C2{{"C2: value is not finite"}}
    C2 -- true --> A2["A2: ValueError"]
    C2 -- false --> C3
    C3{{"C3: value < 0"}}
    C3 -- true --> A3["A3: ValueError"]
    C3 -- false --> A4["A4: allowed"]
```

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| A1 | C1 | `check_amount("Cost", "5")` | ValueError |
| A2 | ¬C1 ∧ C2 | `check_amount("Cost", float("inf"))` | ValueError |
| A3 | ¬C1 ∧ ¬C2 ∧ C3 | `check_amount("Cost", -1)` | ValueError |
| A4 | ¬C1 ∧ ¬C2 ∧ ¬C3 | `check_amount("Cost", 5)` | no error |

## check_whole

```mermaid
flowchart TD
    S(["check_whole"]) --> C1
    C1{{"C1: type is not int"}}
    C1 -- true --> W1["W1: ValueError"]
    C1 -- false --> C2
    C2{{"C2: value < low"}}
    C2 -- true --> W2["W2: ValueError"]
    C2 -- false --> C3
    C3{{"C3: value > high"}}
    C3 -- true --> W3["W3: ValueError"]
    C3 -- false --> W4["W4: allowed"]
```

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| W1 | C1 | `check_whole("Years", 5.5, 1, 10)` | ValueError |
| W2 | ¬C1 ∧ C2 | `check_whole("Years", 0, 1, 10)` | ValueError |
| W3 | ¬C1 ∧ ¬C2 ∧ C3 | `check_whole("Years", 11, 1, 10)` | ValueError |
| W4 | ¬C1 ∧ ¬C2 ∧ ¬C3 | `check_whole("Years", 5, 1, 10)` | no error |

¬ means the decision is false. The tests are in `test_validation.py`, one for each path.
