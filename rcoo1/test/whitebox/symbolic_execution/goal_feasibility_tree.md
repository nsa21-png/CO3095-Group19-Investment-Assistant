# RHEMA-08: symbolic execution of goal_feasibility

Every parameter starts as a symbol with its own name instead of a value. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Step 1: input checks

| Constraint | Condition |
|---|---|
| C1 | `type(monthly) not in (int, float)` |
| C2 | `not math.isfinite(monthly)` |
| C3 | `monthly < 0` |
| C4 | `type(affordable) not in (int, float)` |
| C5 | `not math.isfinite(affordable)` |
| C6 | `affordable < 0` |
| C7 | `type(rate) not in (int, float)` |
| C8 | `not math.isfinite(rate)` |
| C9 | `rate < 0` |
| C10 | `rate > 20` |
| C11 | `monthly > affordable` |

A loop is treated by the condition that decides its result, so paths that differ only in the number of repeats are grouped. The loop tests cover the repeats.

```mermaid
flowchart TD
    S(["goal_feasibility"])
    S --> C1
    C1{{"C1: type(monthly) not in (int, float)"}}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> C2
    C2{{"C2: not math.isfinite(monthly)"}}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3
    C3{{"C3: monthly &lt; 0"}}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4
    C4{{"C4: type(affordable) not in (int, float)"}}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> C5
    C5{{"C5: not math.isfinite(affordable)"}}
    C5 -- true --> P5["P5: ValueError"]
    C5 -- false --> C6
    C6{{"C6: affordable &lt; 0"}}
    C6 -- true --> P6["P6: ValueError"]
    C6 -- false --> C7
    C7{{"C7: type(rate) not in (int, float)"}}
    C7 -- true --> P7["P7: ValueError"]
    C7 -- false --> C8
    C8{{"C8: not math.isfinite(rate)"}}
    C8 -- true --> P8["P8: ValueError"]
    C8 -- false --> C9
    C9{{"C9: rate &lt; 0"}}
    C9 -- true --> P9["P9: ValueError"]
    C9 -- false --> C10
    C10{{"C10: rate &gt; 20"}}
    C10 -- true --> P10["P10: ValueError"]
    C10 -- false --> C11
    C11{{"C11: monthly &gt; affordable"}}
    C11 -- true --> P11["P11: ValueError"]
    C11 -- false --> V
    V(["input is valid"])
```

"valid" below means that all of these are false: ¬C1 ∧ … ∧ ¬C11.

## Step 2: decisions for a valid input

| Decision | Condition |
|---|---|
| D1 | `projected >= target` |
| D2 | `needed <= affordable` |
| D3 | `total >= target, after up to 50 years` |
| D4 | `years < 5` |
| D5 | `rate > 0` |

D1 to D3 choose the status, and D4 and D5 decide whether to add a warning. In symbols, when there is no growth:

- `projected` = saved + 12 × years × monthly
- `needed` = (target − saved) ÷ (12 × years)
- `total` = saved + months × affordable

With growth, each month's balance is also multiplied by the monthly growth. The first loop works out `projected` and `needed`, and the second loop works out `total`.

There are 4 statuses, and each one can end in 3 ways: no short deadline, a short deadline without growth, or a short deadline with growth and a warning. That gives 4 × 3 = 12 possible valid paths, and all twelve are tested.

Each box is one decision, in the order the code makes it. The same decision can appear in more than one place, because it is reached by different paths.

```mermaid
flowchart TD
    V(["input is valid"]) --> N1
    N1{{"D1: projected &gt;= target"}}
    N2{{"D4: years &lt; 5"}}
    N3{{"D5: rate &gt; 0"}}
    P12["P12: on track + warning"]
    N3 -- true --> P12
    P13["P13: on track"]
    N3 -- false --> P13
    N2 -- true --> N3
    P14["P14: on track"]
    N2 -- false --> P14
    N1 -- true --> N2
    N4{{"D2: needed &lt;= affordable"}}
    N5{{"D4: years &lt; 5"}}
    N6{{"D5: rate &gt; 0"}}
    P15["P15: save more + warning"]
    N6 -- true --> P15
    P16["P16: save more"]
    N6 -- false --> P16
    N5 -- true --> N6
    P17["P17: save more"]
    N5 -- false --> P17
    N4 -- true --> N5
    N7{{"D3: total &gt;= target, after up to 50 years"}}
    N8{{"D4: years &lt; 5"}}
    N9{{"D5: rate &gt; 0"}}
    P18["P18: extend deadline + warning"]
    N9 -- true --> P18
    P19["P19: extend deadline"]
    N9 -- false --> P19
    N8 -- true --> N9
    P20["P20: extend deadline"]
    N8 -- false --> P20
    N7 -- true --> N8
    N10{{"D4: years &lt; 5"}}
    N11{{"D5: rate &gt; 0"}}
    P21["P21: unrealistic + warning"]
    N11 -- true --> P21
    P22["P22: unrealistic"]
    N11 -- false --> P22
    N10 -- true --> N11
    P23["P23: unrealistic"]
    N10 -- false --> P23
    N7 -- false --> N10
    N4 -- false --> N7
    N1 -- false --> N4
```

## Path conditions and test inputs

¬ means the decision is false. Inputs not mentioned keep the seed values:

In the inputs, `goal(12000, 0, 5)` is a goal with a target of £12,000, nothing saved and 5 years left.

| Input | Value |
|---|---|
| goal | `goal(12000, 0, 5)` |
| monthly | `200` |
| affordable | `300` |
| rate | `0` |

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| P1 | C1 | `monthly = "100"` | ValueError |
| P2 | ¬C1 ∧ C2 | `monthly = float("inf")` | ValueError |
| P3 | ¬C1 ∧ ¬C2 ∧ C3 | `monthly = -1` | ValueError |
| P4 | ¬C1 ∧ … ∧ ¬C3 ∧ C4 | `affordable = "100"` | ValueError |
| P5 | ¬C1 ∧ … ∧ ¬C4 ∧ C5 | `affordable = float("inf")` | ValueError |
| P6 | ¬C1 ∧ … ∧ ¬C5 ∧ C6 | `affordable = -1` | ValueError |
| P7 | ¬C1 ∧ … ∧ ¬C6 ∧ C7 | `rate = "100"` | ValueError |
| P8 | ¬C1 ∧ … ∧ ¬C7 ∧ C8 | `rate = float("inf")` | ValueError |
| P9 | ¬C1 ∧ … ∧ ¬C8 ∧ C9 | `rate = -1` | ValueError |
| P10 | ¬C1 ∧ … ∧ ¬C9 ∧ C10 | `rate = 20.5` | ValueError |
| P11 | ¬C1 ∧ … ∧ ¬C10 ∧ C11 | `monthly = 301` | ValueError |
| P12 | valid ∧ D1 ∧ D4 ∧ D5 | `goal = goal(12000, 10000, 1), rate = 10` | on track; worth £13,508.11; needs £79.75 a month; 1 year; warning |
| P13 | valid ∧ D1 ∧ D4 ∧ ¬D5 | `goal = goal(4800, 0, 2)` | on track; worth £4,800.00; needs £200.00 a month; 2 years |
| P14 | valid ∧ D1 ∧ ¬D4 | `seed input` | on track; worth £12,000.00; needs £200.00 a month; 5 years |
| P15 | valid ∧ ¬D1 ∧ D2 ∧ D4 ∧ D5 | `goal = goal(13000, 10000, 1), monthly = 100, rate = 10` | save more; worth £12,254.05; needs £159.49 a month; 1 year; warning |
| P16 | valid ∧ ¬D1 ∧ D2 ∧ D4 ∧ ¬D5 | `goal = goal(4800, 0, 2), monthly = 100` | save more; worth £2,400.00; needs £200.00 a month; 2 years |
| P17 | valid ∧ ¬D1 ∧ D2 ∧ ¬D4 | `monthly = 100` | save more; worth £6,000.00; needs £200.00 a month; 5 years |
| P18 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ D4 ∧ D5 | `goal = goal(20000, 10000, 1), rate = 10` | extend deadline; worth £13,508.11; needs £717.68 a month; 2 years; warning |
| P19 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ D4 ∧ ¬D5 | `goal = goal(12000, 0, 2)` | extend deadline; worth £4,800.00; needs £500.00 a month; 4 years |
| P20 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ ¬D4 | `goal = goal(30000, 0, 5)` | extend deadline; worth £12,000.00; needs £500.00 a month; 9 years |
| P21 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ D4 ∧ D5 | `goal = goal(9000000, 10000, 1), rate = 10` | unrealistic; worth £13,508.11; needs £716,795.49 a month; over 50 years; warning |
| P22 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ D4 ∧ ¬D5 | `goal = goal(1000000, 0, 2)` | unrealistic; worth £4,800.00; needs £41,666.67 a month; over 50 years |
| P23 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ ¬D4 | `goal = goal(1000000, 0, 5)` | unrealistic; worth £12,000.00; needs £16,666.67 a month; over 50 years |

The tests are in `test_goal_feasibility.py`, one for each path.
