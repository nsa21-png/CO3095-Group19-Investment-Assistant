# RHEMA-03: symbolic execution of assess_capacity

Every parameter starts as a symbol with its own name instead of a value. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Step 1: input checks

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

A loop is treated by the condition that decides its result, so paths that differ only in the number of repeats are grouped. The loop tests cover the repeats.

```mermaid
flowchart TD
    S(["assess_capacity"])
    S --> C1
    C1{{"C1: type(annual_income) not in (int, float)"}}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> C2
    C2{{"C2: not math.isfinite(annual_income)"}}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3
    C3{{"C3: annual_income &lt; 0"}}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4
    C4{{"C4: type(monthly_expenses) not in (int, float)"}}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> C5
    C5{{"C5: not math.isfinite(monthly_expenses)"}}
    C5 -- true --> P5["P5: ValueError"]
    C5 -- false --> C6
    C6{{"C6: monthly_expenses &lt; 0"}}
    C6 -- true --> P6["P6: ValueError"]
    C6 -- false --> C7
    C7{{"C7: type(savings) not in (int, float)"}}
    C7 -- true --> P7["P7: ValueError"]
    C7 -- false --> C8
    C8{{"C8: not math.isfinite(savings)"}}
    C8 -- true --> P8["P8: ValueError"]
    C8 -- false --> C9
    C9{{"C9: savings &lt; 0"}}
    C9 -- true --> P9["P9: ValueError"]
    C9 -- false --> C10
    C10{{"C10: type(debt) not in (int, float)"}}
    C10 -- true --> P10["P10: ValueError"]
    C10 -- false --> C11
    C11{{"C11: not math.isfinite(debt)"}}
    C11 -- true --> P11["P11: ValueError"]
    C11 -- false --> C12
    C12{{"C12: debt &lt; 0"}}
    C12 -- true --> P12["P12: ValueError"]
    C12 -- false --> C13
    C13{{"C13: type(years) is not int"}}
    C13 -- true --> P13["P13: ValueError"]
    C13 -- false --> C14
    C14{{"C14: years &lt; 0"}}
    C14 -- true --> P14["P14: ValueError"]
    C14 -- false --> C15
    C15{{"C15: years &gt; 60"}}
    C15 -- true --> P15["P15: ValueError"]
    C15 -- false --> V
    V(["input is valid"])
```

"valid" below means that all of these are false: ¬C1 ∧ … ∧ ¬C15.

## Step 2: decisions for a valid input

| Decision | Condition |
|---|---|
| D1 | `monthly_expenses == 0` |
| D2 | `savings / monthly_expenses >= 6` |
| D3 | `savings / monthly_expenses >= 3` |
| D4 | `spare > 0` |
| D5 | `spare >= 0.2 * monthly income` |
| D6 | `debt == 0` |
| D7 | `debt <= savings` |
| D8 | `years >= 10` |
| D9 | `years >= 5` |
| D10 | `spare < 0` |

"spare" is annual_income / 12 − monthly_expenses. The months, spare income, debt and years decisions add up the points, so the total is a known number at the end of each path. The last test, `points < 4` or `points < 7`, therefore needs no decision of its own. Decisions that an earlier one already settles are left out: for example, no expenses means the months decisions are always true.

There are 126 possible valid paths. The 9 followed here were chosen so that every decision is both true and false at least once.

Each box is one decision, in the order the code makes it. The same decision can appear in more than one place, because it is reached by different paths. A dotted line to an empty circle is a branch that was not followed any further.

```mermaid
flowchart TD
    V(["input is valid"]) --> N1
    N1{{"D1: monthly_expenses == 0"}}
    N2{{"D4: spare &gt; 0"}}
    N3{{"D5: spare &gt;= 0.2 * monthly income"}}
    N4{{"D6: debt == 0"}}
    N5{{"D8: years &gt;= 10"}}
    P16["P16: high, 8 points"]
    N5 -- true --> P16
    N5 -. false .-> U1((" "))
    N4 -- true --> N5
    N4 -. false .-> U2((" "))
    N3 -- true --> N4
    N3 -. false .-> U3((" "))
    N2 -- true --> N3
    N2 -. false .-> U4((" "))
    N1 -- true --> N2
    N6{{"D2: savings / monthly_expenses &gt;= 6"}}
    N7{{"D4: spare &gt; 0"}}
    N8{{"D5: spare &gt;= 0.2 * monthly income"}}
    N9{{"D6: debt == 0"}}
    N10{{"D8: years &gt;= 10"}}
    P17["P17: high, 8 points"]
    N10 -- true --> P17
    N11{{"D9: years &gt;= 5"}}
    N11 -. true .-> U5((" "))
    P18["P18: low, 6 points"]
    N11 -- false --> P18
    N10 -- false --> N11
    N9 -- true --> N10
    N12{{"D7: debt &lt;= savings"}}
    N12 -. true .-> U6((" "))
    N13{{"D8: years &gt;= 10"}}
    P19["P19: medium, 6 points"]
    N13 -- true --> P19
    N13 -. false .-> U7((" "))
    N12 -- false --> N13
    N9 -- false --> N12
    N8 -- true --> N9
    N14{{"D6: debt == 0"}}
    N15{{"D8: years &gt;= 10"}}
    P20["P20: high, 7 points"]
    N15 -- true --> P20
    N15 -. false .-> U8((" "))
    N14 -- true --> N15
    N14 -. false .-> U9((" "))
    N8 -- false --> N14
    N7 -- true --> N8
    N16{{"D6: debt == 0"}}
    N17{{"D8: years &gt;= 10"}}
    N18{{"D10: spare &lt; 0"}}
    P21["P21: low, 6 points"]
    N18 -- true --> P21
    N18 -. false .-> U10((" "))
    N17 -- true --> N18
    N17 -. false .-> U11((" "))
    N16 -- true --> N17
    N16 -. false .-> U12((" "))
    N7 -- false --> N16
    N6 -- true --> N7
    N19{{"D3: savings / monthly_expenses &gt;= 3"}}
    N20{{"D4: spare &gt; 0"}}
    N21{{"D5: spare &gt;= 0.2 * monthly income"}}
    N22{{"D6: debt == 0"}}
    N22 -. true .-> U13((" "))
    N23{{"D7: debt &lt;= savings"}}
    N24{{"D8: years &gt;= 10"}}
    N24 -. true .-> U14((" "))
    N25{{"D9: years &gt;= 5"}}
    P22["P22: medium, 5 points"]
    N25 -- true --> P22
    N25 -. false .-> U15((" "))
    N24 -- false --> N25
    N23 -- true --> N24
    N23 -. false .-> U16((" "))
    N22 -- false --> N23
    N21 -- true --> N22
    N21 -. false .-> U17((" "))
    N20 -- true --> N21
    N26{{"D6: debt == 0"}}
    N26 -. true .-> U18((" "))
    N27{{"D7: debt &lt;= savings"}}
    N27 -. true .-> U19((" "))
    N28{{"D8: years &gt;= 10"}}
    N28 -. true .-> U20((" "))
    N29{{"D9: years &gt;= 5"}}
    N30{{"D10: spare &lt; 0"}}
    N30 -. true .-> U21((" "))
    P23["P23: low, 2 points"]
    N30 -- false --> P23
    N29 -- true --> N30
    N29 -. false .-> U22((" "))
    N28 -- false --> N29
    N27 -- false --> N28
    N26 -- false --> N27
    N20 -- false --> N26
    N19 -- true --> N20
    N31{{"D4: spare &gt; 0"}}
    N32{{"D5: spare &gt;= 0.2 * monthly income"}}
    N33{{"D6: debt == 0"}}
    N34{{"D8: years &gt;= 10"}}
    P24["P24: low, 6 points"]
    N34 -- true --> P24
    N34 -. false .-> U23((" "))
    N33 -- true --> N34
    N33 -. false .-> U24((" "))
    N32 -- true --> N33
    N32 -. false .-> U25((" "))
    N31 -- true --> N32
    N31 -. false .-> U26((" "))
    N19 -- false --> N31
    N6 -- false --> N19
    N1 -- false --> N6
```

## Path conditions and test inputs

¬ means the decision is false. Inputs not mentioned keep the seed values:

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
| P16 | valid ∧ D1 ∧ D4 ∧ D5 ∧ D6 ∧ D8 | `monthly_expenses = 0` | level: high, points: 8, months_covered: infinite |
| P17 | valid ∧ ¬D1 ∧ D2 ∧ D4 ∧ D5 ∧ D6 ∧ D8 | `seed input` | level: high, points: 8, months_covered: 6.0 |
| P18 | valid ∧ ¬D1 ∧ D2 ∧ D4 ∧ D5 ∧ D6 ∧ ¬D8 ∧ ¬D9 | `years = 4` | level: low, points: 6, months_covered: 6.0 |
| P19 | valid ∧ ¬D1 ∧ D2 ∧ D4 ∧ D5 ∧ ¬D6 ∧ ¬D7 ∧ D8 | `debt = 12001` | level: medium, points: 6, months_covered: 6.0 |
| P20 | valid ∧ ¬D1 ∧ D2 ∧ D4 ∧ ¬D5 ∧ D6 ∧ D8 | `monthly_expenses = 2500, savings = 15000` | level: high, points: 7, months_covered: 6.0 |
| P21 | valid ∧ ¬D1 ∧ D2 ∧ ¬D4 ∧ D6 ∧ D8 ∧ D10 | `monthly_expenses = 3001, savings = 20000` | level: low, points: 6, months_covered: 6.7 |
| P22 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ D4 ∧ D5 ∧ ¬D6 ∧ D7 ∧ ¬D8 ∧ D9 | `savings = 6000, debt = 6000, years = 5` | level: medium, points: 5, months_covered: 3.0 |
| P23 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ ¬D4 ∧ ¬D6 ∧ ¬D7 ∧ ¬D8 ∧ D9 ∧ ¬D10 | `monthly_expenses = 3000, savings = 9000, debt = 9001, years = 5` | level: low, points: 2, months_covered: 3.0 |
| P24 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ D4 ∧ D5 ∧ D6 ∧ D8 | `savings = 5000` | level: low, points: 6, months_covered: 2.5 |

The tests are in `test_assess_capacity.py`, one for each path.
