# DAVID-05 | Product recommendations

The tree shows 16 paths with at most one visit to each loop body. R numbers match the runs
in the [full table](product_recommendations.md) and [test
inputs](product_recommendations.json).

The input contains three budgets in pennies. Each category starts with its whole budget
unspent. An affordable first quote always leaves less, so P cannot be false on the first
visit.

Each edge adds a condition to the path. True means + and false means −. An asterisk asks
if another item is available. A single edge means only that outcome is feasible here.

A numbered continuation carries every condition above it to the matching part below.

The [amount subtree](amounts_tree.md) covers the shared conversion checks.

## Part 1. Validate the budgets

C checks the budget dictionary before D checks its keys. A valid mix with an empty
catalogue returns no purchase.

```mermaid
flowchart TD
    n1{{"A · Invalid catalogue?"}}
    n2["R1 · ValueError"]
    n3{{"B · Invalid mix?"}}
    n4["R2 · ValueError"]
    n5{{"C · Invalid budget map?"}}
    n6["R3 · ValueError"]
    n7{{"D · Wrong budget keys?"}}
    n8["R4 · ValueError"]
    n9{{"E · Noninteger budget?"}}
    n10["R5 · ValueError"]
    n11{{"F · Negative budget?"}}
    n12["R6 · ValueError"]
    n13{{"G · No funds at all?"}}
    n14["R7 · ValueError"]
    n15{{"* · Next product?"}}
    n16(["Go to part 2"])
    n17["R8 · No purchase"]
    n1 -->|True| n2
    n1 -->|False| n3
    n3 -->|True| n4
    n3 -->|False| n5
    n5 -->|True| n6
    n5 -->|False| n7
    n7 -->|True| n8
    n7 -->|False| n9
    n9 -->|True| n10
    n9 -->|False| n11
    n11 -->|True| n12
    n11 -->|False| n13
    n13 -->|True| n14
    n13 -->|False| n15
    n15 -->|True| n16
    n15 -->|False| n17
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n3,n5,n7,n9,n11,n13,n15 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n2,n4,n6,n8,n10,n12,n14 failure
    classDef carry fill:#f1edfc,stroke:#7760ac,color:#4b3978
    class n16 carry
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n17 result
```

## Part 2. Consider one quote

Start with `A- B- C- D- E- F- G- *+`. Skip a quote with an unsupported kind, zero price or
no affordable unit. Only a better fit changes a choice.

```mermaid
flowchart TD
    n1{{"I · Code not text?"}}
    n2["R9 · ValueError"]
    n3{{"J · Blank code?"}}
    n4["R10 · ValueError"]
    n5{{"K · Invalid record?"}}
    n6["R11 · ValueError"]
    n7{{"L · Unsupported kind?"}}
    n8{{"* · Next product?"}}
    n9["R13 · No purchase"]
    n10{{"M · Invalid price?"}}
    n11["R12 · ValueError"]
    n12{{"N · Zero price?"}}
    n13{{"* · Next product?"}}
    n14["R22 · No purchase"]
    n15{{"O · No unit fits?"}}
    n16{{"* · Next product?"}}
    n17["R31 · No purchase"]
    n18{{"P · Less left over?"}}
    n19{{"* · Next product?"}}
    n20["R40 · A, 1 unit, 40p left"]
    n1 -->|True| n2
    n1 -->|False| n3
    n3 -->|True| n4
    n3 -->|False| n5
    n5 -->|True| n6
    n5 -->|False| n7
    n7 -->|True| n8
    n7 -->|False| n10
    n8 -->|False| n9
    n10 -->|True| n11
    n10 -->|False| n12
    n12 -->|True| n13
    n12 -->|False| n15
    n13 -->|False| n14
    n15 -->|True| n16
    n15 -->|False| n18
    n16 -->|False| n17
    n18 -->|True| n19
    n19 -->|False| n20
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n3,n5,n7,n8,n10,n12,n13,n15,n16,n18,n19 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n2,n4,n6,n11 failure
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n9,n14,n17,n20 result
```

## Worked path

R40 has 100p for funds and a 60p quote for A. One unit fits. Its 40p remainder beats 100p,
so the fund choice becomes A.
