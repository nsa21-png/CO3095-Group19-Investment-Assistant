# RHEMA-06: symbolic execution of update_profile

The profile and the changes start as symbols instead of values. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Step 1: input checks

| Constraint | Condition |
|---|---|
| C1 | `not isinstance(profile, InvestorProfile)` |
| C2 | `not isinstance(changes, dict)` |
| C3 | `not changes` |
| C4 | a field in changes is not in the profile (decided by a loop) |
| C5 | create_profile raises ValueError |

create_profile has its own tree from RHEMA-01, so here it is one decision: it either raises an error or returns a profile.

"valid" below means that all of these are false: ¬C1 ∧ … ∧ ¬C5.

## Step 2: the loop over the six fields

The loop always runs six times. Each time, the only symbolic decision is whether that field changed. The other two decisions already have a known answer, because the field name is a fixed value:

| Iteration | Field | If it changed |
|---|---|---|
| 1 | name | added to changed |
| 2 | age | added to changed |
| 3 | annual_income | added to changed, check_capacity becomes True |
| 4 | monthly_expenses | added to changed, check_capacity becomes True |
| 5 | savings | added to changed, check_capacity becomes True |
| 6 | experience | added to changed, check_risk becomes True |

Six yes or no decisions give 2 × 2 × 2 × 2 × 2 × 2 = 64 paths. Many of them do the same thing, so they are grouped by what they change in the result:

| Decision | Condition | Iterations |
|---|---|---|
| D1 | an amount of money changed | 3, 4 or 5 |
| D2 | experience changed | 6 |
| D3 | name or age changed | 1 or 2 |

If D1 or D2 is true, something has changed, so D3 makes no difference to the two checks and is left out. This gives 5 groups, and every group is tested. The random tests also mix changes to all six fields.

## Symbolic tree

```mermaid
flowchart TD
    S(["update_profile"]) --> C1{{"C1: profile is not an InvestorProfile"}}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> C2{{"C2: changes is not a dictionary"}}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3{{"C3: changes is empty"}}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4{{"C4: a field is unknown"}}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> C5{{"C5: create_profile raises ValueError"}}
    C5 -- true --> P5["P5: ValueError"]
    C5 -- false --> D1{{"D1: money changed"}}
    D1 -- true --> D2a{{"D2: experience changed"}}
    D1 -- false --> D2b{{"D2: experience changed"}}
    D2a -- true --> P6["P6: check capacity and risk"]
    D2a -- false --> P7["P7: check capacity"]
    D2b -- true --> P8["P8: check risk"]
    D2b -- false --> D3{{"D3: name or age changed"}}
    D3 -- true --> P9["P9: nothing to check"]
    D3 -- false --> P10["P10: ValueError, nothing changed"]
```

## Path conditions and test inputs

¬ means the decision is false. Inputs not mentioned keep the seed values:

| Input | Value |
|---|---|
| profile | `create_profile("Alex", 30, 30000, 1500, 5000, "beginner")` |
| changes | `{"savings": 6000}` |

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| P1 | C1 | `profile = None` | ValueError |
| P2 | ¬C1 ∧ C2 | `changes = ["savings"]` | ValueError |
| P3 | ¬C1 ∧ ¬C2 ∧ C3 | `changes = {}` | ValueError |
| P4 | ¬C1 ∧ … ∧ ¬C3 ∧ C4 | `changes = {"email": "a@b.c"}` | ValueError |
| P5 | ¬C1 ∧ … ∧ ¬C4 ∧ C5 | `changes = {"age": 17}` | ValueError |
| P6 | valid ∧ D1 ∧ D2 | `changes = {"savings": 6000, "experience": "advanced"}` | changed: savings, experience. check_capacity True, check_risk True |
| P7 | valid ∧ D1 ∧ ¬D2 | `seed input` | changed: savings. check_capacity True, check_risk False |
| P8 | valid ∧ ¬D1 ∧ D2 | `changes = {"experience": "advanced"}` | changed: experience. check_capacity False, check_risk True |
| P9 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 | `changes = {"name": "Sam"}` | changed: name. check_capacity False, check_risk False |
| P10 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 | `changes = {"savings": 5000}` | ValueError |

The tests are in `test_update_profile.py`, one for each path.
