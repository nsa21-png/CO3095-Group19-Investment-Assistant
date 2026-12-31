# RHEMA-09: symbolic execution of check_readiness

Every parameter starts as a symbol with its own name instead of a value. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Step 1: input checks

| Constraint | Condition |
|---|---|
| C1 | `type(debt) not in (int, float)` |
| C2 | `not math.isfinite(debt)` |
| C3 | `debt < 0` |
| C4 | `type(amount) not in (int, float)` |
| C5 | `not math.isfinite(amount)` |
| C6 | `amount < 0` |
| C7 | `type(years) is not int` |
| C8 | `years < 0` |
| C9 | `years > 60` |
| C10 | `amount == 0` |
| C11 | `amount > profile.savings` |

A loop is treated by the condition that decides its result, so paths that differ only in the number of repeats are grouped. The loop tests cover the repeats.

```mermaid
flowchart TD
    S(["check_readiness"])
    S --> C1
    C1{{"C1: type(debt) not in (int, float)"}}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> C2
    C2{{"C2: not math.isfinite(debt)"}}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3
    C3{{"C3: debt &lt; 0"}}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4
    C4{{"C4: type(amount) not in (int, float)"}}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> C5
    C5{{"C5: not math.isfinite(amount)"}}
    C5 -- true --> P5["P5: ValueError"]
    C5 -- false --> C6
    C6{{"C6: amount &lt; 0"}}
    C6 -- true --> P6["P6: ValueError"]
    C6 -- false --> C7
    C7{{"C7: type(years) is not int"}}
    C7 -- true --> P7["P7: ValueError"]
    C7 -- false --> C8
    C8{{"C8: years &lt; 0"}}
    C8 -- true --> P8["P8: ValueError"]
    C8 -- false --> C9
    C9{{"C9: years &gt; 60"}}
    C9 -- true --> P9["P9: ValueError"]
    C9 -- false --> C10
    C10{{"C10: amount == 0"}}
    C10 -- true --> P10["P10: ValueError"]
    C10 -- false --> C11
    C11{{"C11: amount &gt; profile.savings"}}
    C11 -- true --> P11["P11: ValueError"]
    C11 -- false --> V
    V(["input is valid"])
```

"valid" below means that all of these are false: ¬C1 ∧ … ∧ ¬C11.

## Step 2: decisions for a valid input

| Decision | Condition |
|---|---|
| D1 | `spare < 0` |
| D2 | `debt > 0` |
| D3 | `kept < minimum` |
| D4 | `kept < safer` |
| D5 | `years < 5` |

In symbols:

- `spare` = income ÷ 12 − expenses
- `kept` = savings − money for goals under 5 years away − amount
- `minimum` = 3 × expenses and `safer` = 6 × expenses

D1, D2, D3 and D5 each add a problem when they are true, and D4 adds a warning. The status needs no decision of its own, because it is already settled at the end of each path: any problem means not ready, only a warning means nearly ready, and neither means ready.

There are 2 choices for D1, 2 for D2, 3 for the savings kept (D3 and D4) and 2 for D5. That gives 2 × 2 × 3 × 2 = 24 possible valid paths, and all of them are tested. The goals only change the value of `kept`, so they do not add paths. The paths where D4 is true use one goal that is soon and one that is not. The loop tests cover from zero to ten goals.

Each box is one decision, in the order the code makes it. The same decision can appear in more than one place, because it is reached by different paths.

```mermaid
flowchart LR
    V(["input is valid"]) --> N1
    N1{{"D1: spare &lt; 0"}}
    N2{{"D2: debt &gt; 0"}}
    N3{{"D3: kept &lt; minimum"}}
    N4{{"D5: years &lt; 5"}}
    P12["P12: not ready"]
    N4 -- true --> P12
    P13["P13: not ready"]
    N4 -- false --> P13
    N3 -- true --> N4
    N5{{"D4: kept &lt; safer"}}
    N6{{"D5: years &lt; 5"}}
    P14["P14: not ready"]
    N6 -- true --> P14
    P15["P15: not ready"]
    N6 -- false --> P15
    N5 -- true --> N6
    N7{{"D5: years &lt; 5"}}
    P16["P16: not ready"]
    N7 -- true --> P16
    P17["P17: not ready"]
    N7 -- false --> P17
    N5 -- false --> N7
    N3 -- false --> N5
    N2 -- true --> N3
    N8{{"D3: kept &lt; minimum"}}
    N9{{"D5: years &lt; 5"}}
    P18["P18: not ready"]
    N9 -- true --> P18
    P19["P19: not ready"]
    N9 -- false --> P19
    N8 -- true --> N9
    N10{{"D4: kept &lt; safer"}}
    N11{{"D5: years &lt; 5"}}
    P20["P20: not ready"]
    N11 -- true --> P20
    P21["P21: not ready"]
    N11 -- false --> P21
    N10 -- true --> N11
    N12{{"D5: years &lt; 5"}}
    P22["P22: not ready"]
    N12 -- true --> P22
    P23["P23: not ready"]
    N12 -- false --> P23
    N10 -- false --> N12
    N8 -- false --> N10
    N2 -- false --> N8
    N1 -- true --> N2
    N13{{"D2: debt &gt; 0"}}
    N14{{"D3: kept &lt; minimum"}}
    N15{{"D5: years &lt; 5"}}
    P24["P24: not ready"]
    N15 -- true --> P24
    P25["P25: not ready"]
    N15 -- false --> P25
    N14 -- true --> N15
    N16{{"D4: kept &lt; safer"}}
    N17{{"D5: years &lt; 5"}}
    P26["P26: not ready"]
    N17 -- true --> P26
    P27["P27: not ready"]
    N17 -- false --> P27
    N16 -- true --> N17
    N18{{"D5: years &lt; 5"}}
    P28["P28: not ready"]
    N18 -- true --> P28
    P29["P29: not ready"]
    N18 -- false --> P29
    N16 -- false --> N18
    N14 -- false --> N16
    N13 -- true --> N14
    N19{{"D3: kept &lt; minimum"}}
    N20{{"D5: years &lt; 5"}}
    P30["P30: not ready"]
    N20 -- true --> P30
    P31["P31: not ready"]
    N20 -- false --> P31
    N19 -- true --> N20
    N21{{"D4: kept &lt; safer"}}
    N22{{"D5: years &lt; 5"}}
    P32["P32: not ready"]
    N22 -- true --> P32
    P33["P33: nearly ready"]
    N22 -- false --> P33
    N21 -- true --> N22
    N23{{"D5: years &lt; 5"}}
    P34["P34: not ready"]
    N23 -- true --> P34
    P35["P35: ready"]
    N23 -- false --> P35
    N21 -- false --> N23
    N19 -- false --> N21
    N13 -- false --> N19
    N1 -- false --> N13
```

## Path conditions and test inputs

¬ means the decision is false. Inputs not mentioned keep the seed values:

In the inputs, `investor(36000, 2000, 30000)` has an income of £36,000 a year, expenses of £2,000 a month and savings of £30,000. `goal(9000, 2)` has £9,000 saved and 2 years left.

| Input | Value |
|---|---|
| profile | `investor(36000, 2000, 30000)` |
| goals | `[]` |
| debt | `0` |
| amount | `10000` |
| years | `10` |

The words in capitals are the messages, using their names from the test file.

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| P1 | C1 | `debt = "100"` | ValueError |
| P2 | ¬C1 ∧ C2 | `debt = float("inf")` | ValueError |
| P3 | ¬C1 ∧ ¬C2 ∧ C3 | `debt = -1` | ValueError |
| P4 | ¬C1 ∧ … ∧ ¬C3 ∧ C4 | `amount = "100"` | ValueError |
| P5 | ¬C1 ∧ … ∧ ¬C4 ∧ C5 | `amount = float("inf")` | ValueError |
| P6 | ¬C1 ∧ … ∧ ¬C5 ∧ C6 | `amount = -1` | ValueError |
| P7 | ¬C1 ∧ … ∧ ¬C6 ∧ C7 | `years = 5.5` | ValueError |
| P8 | ¬C1 ∧ … ∧ ¬C7 ∧ C8 | `years = -1` | ValueError |
| P9 | ¬C1 ∧ … ∧ ¬C8 ∧ C9 | `years = 61` | ValueError |
| P10 | ¬C1 ∧ … ∧ ¬C9 ∧ C10 | `amount = 0` | ValueError |
| P11 | ¬C1 ∧ … ∧ ¬C10 ∧ C11 | `amount = 30001` | ValueError |
| P12 | valid ∧ D1 ∧ D2 ∧ D3 ∧ D5 | `profile = investor(12000, 2000, 30000), debt = 500, amount = 27000, years = 2` | not ready; OVERSPENDING, DEBT, LOW_SAVINGS, NEEDED_SOON; safe amount £18,000 |
| P13 | valid ∧ D1 ∧ D2 ∧ D3 ∧ ¬D5 | `profile = investor(12000, 2000, 30000), debt = 500, amount = 27000` | not ready; OVERSPENDING, DEBT, LOW_SAVINGS; safe amount £18,000 |
| P14 | valid ∧ D1 ∧ D2 ∧ ¬D3 ∧ D4 ∧ D5 | `profile = investor(12000, 2000, 30000), goals = [goal(9000, 2), goal(4000, 8)], debt = 500, years = 2` | not ready; OVERSPENDING, DEBT, NEEDED_SOON, THIN_SAVINGS; safe amount £9,000 |
| P15 | valid ∧ D1 ∧ D2 ∧ ¬D3 ∧ D4 ∧ ¬D5 | `profile = investor(12000, 2000, 30000), goals = [goal(9000, 2), goal(4000, 8)], debt = 500` | not ready; OVERSPENDING, DEBT, THIN_SAVINGS; safe amount £9,000 |
| P16 | valid ∧ D1 ∧ D2 ∧ ¬D3 ∧ ¬D4 ∧ D5 | `profile = investor(12000, 2000, 30000), debt = 500, years = 2` | not ready; OVERSPENDING, DEBT, NEEDED_SOON; safe amount £18,000 |
| P17 | valid ∧ D1 ∧ D2 ∧ ¬D3 ∧ ¬D4 ∧ ¬D5 | `profile = investor(12000, 2000, 30000), debt = 500` | not ready; OVERSPENDING, DEBT; safe amount £18,000 |
| P18 | valid ∧ D1 ∧ ¬D2 ∧ D3 ∧ D5 | `profile = investor(12000, 2000, 30000), amount = 27000, years = 2` | not ready; OVERSPENDING, LOW_SAVINGS, NEEDED_SOON; safe amount £18,000 |
| P19 | valid ∧ D1 ∧ ¬D2 ∧ D3 ∧ ¬D5 | `profile = investor(12000, 2000, 30000), amount = 27000` | not ready; OVERSPENDING, LOW_SAVINGS; safe amount £18,000 |
| P20 | valid ∧ D1 ∧ ¬D2 ∧ ¬D3 ∧ D4 ∧ D5 | `profile = investor(12000, 2000, 30000), goals = [goal(9000, 2), goal(4000, 8)], years = 2` | not ready; OVERSPENDING, NEEDED_SOON, THIN_SAVINGS; safe amount £9,000 |
| P21 | valid ∧ D1 ∧ ¬D2 ∧ ¬D3 ∧ D4 ∧ ¬D5 | `profile = investor(12000, 2000, 30000), goals = [goal(9000, 2), goal(4000, 8)]` | not ready; OVERSPENDING, THIN_SAVINGS; safe amount £9,000 |
| P22 | valid ∧ D1 ∧ ¬D2 ∧ ¬D3 ∧ ¬D4 ∧ D5 | `profile = investor(12000, 2000, 30000), years = 2` | not ready; OVERSPENDING, NEEDED_SOON; safe amount £18,000 |
| P23 | valid ∧ D1 ∧ ¬D2 ∧ ¬D3 ∧ ¬D4 ∧ ¬D5 | `profile = investor(12000, 2000, 30000)` | not ready; OVERSPENDING; safe amount £18,000 |
| P24 | valid ∧ ¬D1 ∧ D2 ∧ D3 ∧ D5 | `debt = 500, amount = 27000, years = 2` | not ready; DEBT, LOW_SAVINGS, NEEDED_SOON; safe amount £18,000 |
| P25 | valid ∧ ¬D1 ∧ D2 ∧ D3 ∧ ¬D5 | `debt = 500, amount = 27000` | not ready; DEBT, LOW_SAVINGS; safe amount £18,000 |
| P26 | valid ∧ ¬D1 ∧ D2 ∧ ¬D3 ∧ D4 ∧ D5 | `goals = [goal(9000, 2), goal(4000, 8)], debt = 500, years = 2` | not ready; DEBT, NEEDED_SOON, THIN_SAVINGS; safe amount £9,000 |
| P27 | valid ∧ ¬D1 ∧ D2 ∧ ¬D3 ∧ D4 ∧ ¬D5 | `goals = [goal(9000, 2), goal(4000, 8)], debt = 500` | not ready; DEBT, THIN_SAVINGS; safe amount £9,000 |
| P28 | valid ∧ ¬D1 ∧ D2 ∧ ¬D3 ∧ ¬D4 ∧ D5 | `debt = 500, years = 2` | not ready; DEBT, NEEDED_SOON; safe amount £18,000 |
| P29 | valid ∧ ¬D1 ∧ D2 ∧ ¬D3 ∧ ¬D4 ∧ ¬D5 | `debt = 500` | not ready; DEBT; safe amount £18,000 |
| P30 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ D5 | `amount = 27000, years = 2` | not ready; LOW_SAVINGS, NEEDED_SOON; safe amount £18,000 |
| P31 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ ¬D5 | `amount = 27000` | not ready; LOW_SAVINGS; safe amount £18,000 |
| P32 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ D4 ∧ D5 | `goals = [goal(9000, 2), goal(4000, 8)], years = 2` | not ready; NEEDED_SOON, THIN_SAVINGS; safe amount £9,000 |
| P33 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ D4 ∧ ¬D5 | `goals = [goal(9000, 2), goal(4000, 8)]` | nearly ready; THIN_SAVINGS; safe amount £9,000 |
| P34 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ ¬D4 ∧ D5 | `years = 2` | not ready; NEEDED_SOON; safe amount £18,000 |
| P35 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ ¬D4 ∧ ¬D5 | `seed input` | ready; no messages; safe amount £18,000 |

The tests are in `test_check_readiness.py`, one for each path.
