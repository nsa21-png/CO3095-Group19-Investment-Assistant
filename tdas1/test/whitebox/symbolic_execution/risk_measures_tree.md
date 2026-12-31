# DAVID-06 | Risk measures

The tree shows 8 paths with at most one visit to each loop body. R numbers match the runs
in the [full table](risk_measures.md) and [test inputs](risk_measures.json).

One loop visit compares two values. The starting value is positive, so F is false on that
visit. The table assumes the displayed percentages fit the rounding precision.

Each edge adds a condition to the path. True means + and false means −. An asterisk asks
if another item is available. A single edge means only that outcome is feasible here.

The [amount subtree](amounts_tree.md) covers the shared conversion checks.

A first rise sets a new peak. An unchanged value leaves the peak and drawdown alone. A
first loss makes the drawdown larger.

```mermaid
flowchart TD
    n1{{"A · Invalid container?"}}
    n2["R1 · ValueError"]
    n3{{"B · Fewer than two?"}}
    n4["R2 · ValueError"]
    n5{{"C · Invalid first value?"}}
    n6["R3 · ValueError"]
    n7{{"D · First value zero?"}}
    n8["R4 · ValueError"]
    n9{{"* · Next period?"}}
    n10{{"F · Previous value zero?"}}
    n11{{"G · Invalid next value?"}}
    n12["R5 · ValueError"]
    n13{{"H · Loss this period?"}}
    n14{{"I · New peak?"}}
    n15{{"J · Deeper drawdown?"}}
    n16{{"* · Next period?"}}
    n17["R16 · Fall"]
    n18{{"I · New peak?"}}
    n19{{"J · Deeper drawdown?"}}
    n20{{"* · Next period?"}}
    n21["R6 · Rise"]
    n22{{"J · Deeper drawdown?"}}
    n23{{"* · Next period?"}}
    n24["R11 · Flat"]
    n1 -->|True| n2
    n1 -->|False| n3
    n3 -->|True| n4
    n3 -->|False| n5
    n5 -->|True| n6
    n5 -->|False| n7
    n7 -->|True| n8
    n7 -->|False| n9
    n9 -->|True| n10
    n10 -->|False| n11
    n11 -->|True| n12
    n11 -->|False| n13
    n13 -->|True| n14
    n13 -->|False| n18
    n14 -->|False| n15
    n15 -->|True| n16
    n16 -->|False| n17
    n18 -->|True| n19
    n18 -->|False| n22
    n19 -->|False| n20
    n20 -->|False| n21
    n22 -->|False| n23
    n23 -->|False| n24
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n3,n5,n7,n9,n10,n11,n13,n14,n15,n16,n18,n19,n20,n22,n23 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n2,n4,n6,n8,n12 failure
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n17,n21,n24 result
```

## Worked path

R16 falls from 100 to 80. H is true, I is false and J is true. The drawdown is 20% and
there is one negative return. With one period the volatility is zero.
