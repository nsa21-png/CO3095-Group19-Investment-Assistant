# RHEMA-07: symbolic execution of add_goal

Every parameter starts as a symbol with its own name instead of a value. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Step 1: input checks

| Constraint | Condition |
|---|---|
| C1 | `len(goals) >= 10` |
| C2 | `not isinstance(name, str)` |
| C3 | `not name.strip()` |
| C4 | `len(name.strip()) > 40` |
| C5 | the name is already used by another goal (decided by a loop) |
| C6 | `type(target) not in (int, float)` |
| C7 | `not math.isfinite(target)` |
| C8 | `target < 0` |
| C9 | `type(saved) not in (int, float)` |
| C10 | `not math.isfinite(saved)` |
| C11 | `saved < 0` |
| C12 | `target == 0` |
| C13 | `saved >= target` |
| C14 | `type(years) is not int` |
| C15 | `years < 1` |
| C16 | `years > 50` |
| C17 | `priority not in ("high", "medium", "low")` |

A loop is treated by the condition that decides its result, so paths that differ only in the number of repeats are grouped. The loop tests cover the repeats.

```mermaid
flowchart TD
    S(["add_goal"])
    S --> C1
    C1{{"C1: len(goals) &gt;= 10"}}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> C2
    C2{{"C2: not isinstance(name, str)"}}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3
    C3{{"C3: not name.strip()"}}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4
    C4{{"C4: len(name.strip()) &gt; 40"}}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> C5
    C5{{"C5: name is already used"}}
    C5 -- true --> P5["P5: ValueError"]
    C5 -- false --> C6
    C6{{"C6: type(target) not in (int, float)"}}
    C6 -- true --> P6["P6: ValueError"]
    C6 -- false --> C7
    C7{{"C7: not math.isfinite(target)"}}
    C7 -- true --> P7["P7: ValueError"]
    C7 -- false --> C8
    C8{{"C8: target &lt; 0"}}
    C8 -- true --> P8["P8: ValueError"]
    C8 -- false --> C9
    C9{{"C9: type(saved) not in (int, float)"}}
    C9 -- true --> P9["P9: ValueError"]
    C9 -- false --> C10
    C10{{"C10: not math.isfinite(saved)"}}
    C10 -- true --> P10["P10: ValueError"]
    C10 -- false --> C11
    C11{{"C11: saved &lt; 0"}}
    C11 -- true --> P11["P11: ValueError"]
    C11 -- false --> C12
    C12{{"C12: target == 0"}}
    C12 -- true --> P12["P12: ValueError"]
    C12 -- false --> C13
    C13{{"C13: saved &gt;= target"}}
    C13 -- true --> P13["P13: ValueError"]
    C13 -- false --> C14
    C14{{"C14: type(years) is not int"}}
    C14 -- true --> P14["P14: ValueError"]
    C14 -- false --> C15
    C15{{"C15: years &lt; 1"}}
    C15 -- true --> P15["P15: ValueError"]
    C15 -- false --> C16
    C16{{"C16: years &gt; 50"}}
    C16 -- true --> P16["P16: ValueError"]
    C16 -- false --> C17
    C17{{"C17: priority not in ('high', 'medium', 'low')"}}
    C17 -- true --> P17["P17: ValueError"]
    C17 -- false --> V
    V(["input is valid"])
```

"valid" below means that all of these are false: ¬C1 ∧ … ∧ ¬C17.

## Step 2: decisions for a valid input

| Decision | Condition |
|---|---|
| D1 | `there are no goals yet` |
| D2 | `new goal has a higher priority` |
| D3 | `new goal has the same priority` |
| D4 | `new goal has a sooner deadline` |

This tree covers an empty list and a list with one goal. The code compares `goal_order` of the two goals, which means priority first and then deadline, so that one comparison is shown here as D2, D3 and D4. If everything is equal, the new goal goes last.

That gives 5 possible valid paths, and all five are tested. With more goals, the loop repeats D2 to D4 for each one. The loop tests cover up to nine goals.

Each box is one decision, in the order the code makes it. The same decision can appear in more than one place, because it is reached by different paths.

```mermaid
flowchart TD
    V(["input is valid"]) --> N1
    N1{{"D1: there are no goals yet"}}
    P18["P18: order is House"]
    N1 -- true --> P18
    N2{{"D2: new goal has a higher priority"}}
    P19["P19: order is House, Car"]
    N2 -- true --> P19
    N3{{"D3: new goal has the same priority"}}
    N4{{"D4: new goal has a sooner deadline"}}
    P20["P20: order is House, Trip"]
    N4 -- true --> P20
    P21["P21: order is Trip, House"]
    N4 -- false --> P21
    N3 -- true --> N4
    P22["P22: order is Rent, House"]
    N3 -- false --> P22
    N2 -- false --> N3
    N1 -- false --> N2
```

## Path conditions and test inputs

¬ means the decision is false. Inputs not mentioned keep the seed values:

In the inputs, `goal("Car", 2, "low")` is an existing goal called Car, with 2 years left and a low priority. The new goal is called House.

| Input | Value |
|---|---|
| goals | `[goal("Car", 2, "low")]` |
| name | `"House"` |
| target | `20000` |
| saved | `5000` |
| years | `5` |
| priority | `"medium"` |

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| P1 | C1 | `goals = [goal(str(n), 1, "low") for n in range(10)]` | ValueError |
| P2 | ¬C1 ∧ C2 | `name = 5` | ValueError |
| P3 | ¬C1 ∧ ¬C2 ∧ C3 | `name = "   "` | ValueError |
| P4 | ¬C1 ∧ … ∧ ¬C3 ∧ C4 | `name = "A" * 41` | ValueError |
| P5 | ¬C1 ∧ … ∧ ¬C4 ∧ C5 | `name = " CAR "` | ValueError |
| P6 | ¬C1 ∧ … ∧ ¬C5 ∧ C6 | `target = "100"` | ValueError |
| P7 | ¬C1 ∧ … ∧ ¬C6 ∧ C7 | `target = float("inf")` | ValueError |
| P8 | ¬C1 ∧ … ∧ ¬C7 ∧ C8 | `target = -1` | ValueError |
| P9 | ¬C1 ∧ … ∧ ¬C8 ∧ C9 | `saved = "100"` | ValueError |
| P10 | ¬C1 ∧ … ∧ ¬C9 ∧ C10 | `saved = float("inf")` | ValueError |
| P11 | ¬C1 ∧ … ∧ ¬C10 ∧ C11 | `saved = -1` | ValueError |
| P12 | ¬C1 ∧ … ∧ ¬C11 ∧ C12 | `target = 0` | ValueError |
| P13 | ¬C1 ∧ … ∧ ¬C12 ∧ C13 | `saved = 20000` | ValueError |
| P14 | ¬C1 ∧ … ∧ ¬C13 ∧ C14 | `years = 5.5` | ValueError |
| P15 | ¬C1 ∧ … ∧ ¬C14 ∧ C15 | `years = 0` | ValueError |
| P16 | ¬C1 ∧ … ∧ ¬C15 ∧ C16 | `years = 51` | ValueError |
| P17 | ¬C1 ∧ … ∧ ¬C16 ∧ C17 | `priority = "urgent"` | ValueError |
| P18 | valid ∧ D1 | `goals = []` | order: House; remaining 15000 |
| P19 | valid ∧ ¬D1 ∧ D2 | `seed input` | order: House, Car; remaining 15000 |
| P20 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ D4 | `goals = [goal("Trip", 8, "medium")]` | order: House, Trip; remaining 15000 |
| P21 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ ¬D4 | `goals = [goal("Trip", 1, "medium")]` | order: Trip, House; remaining 15000 |
| P22 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 | `goals = [goal("Rent", 9, "high")]` | order: Rent, House; remaining 15000 |

The tests are in `test_add_goal.py`, one for each path.
