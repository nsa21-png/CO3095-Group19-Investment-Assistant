# DAVID-03 | Price alerts

The tree shows 9 paths with at most one visit to each loop body. R numbers match the runs
in the [full table](price_alerts.md) and [test inputs](price_alerts.json).

Each rule has a code, direction and target. Equality triggers either direction. With one
visit, the set of previous hits is empty, so I can only be true.

Each edge adds a condition to the path. True means + and false means −. An asterisk asks
if another item is available. A single edge means only that outcome is feasible here.

The [amount subtree](amounts_tree.md) covers the shared conversion checks.

An empty rule list gives R43. A failed comparison leaves the hit list empty. A hit adds
the original rule.

```mermaid
flowchart TD
    n1{{"* · Next rule?"}}
    n2{{"B · Unknown code?"}}
    n3["R1 · ValueError"]
    n4{{"C · Invalid direction?"}}
    n5["R2 · ValueError"]
    n6{{"D · Invalid target?"}}
    n7["R3 · ValueError"]
    n8{{"E · Invalid price?"}}
    n9["R4 · ValueError"]
    n10{{"F · Up rule?"}}
    n11{{"G · Price below target?"}}
    n12{{"* · Next rule?"}}
    n13["R13 · No hits"]
    n14{{"I · New rule?"}}
    n15{{"* · Next rule?"}}
    n16["R23 · Up alert"]
    n17{{"H · Price above target?"}}
    n18{{"* · Next rule?"}}
    n19["R32 · No hits"]
    n20{{"I · New rule?"}}
    n21{{"* · Next rule?"}}
    n22["R42 · Down alert"]
    n23["R43 · No hits"]
    n1 -->|True| n2
    n1 -->|False| n23
    n2 -->|True| n3
    n2 -->|False| n4
    n4 -->|True| n5
    n4 -->|False| n6
    n6 -->|True| n7
    n6 -->|False| n8
    n8 -->|True| n9
    n8 -->|False| n10
    n10 -->|True| n11
    n10 -->|False| n17
    n11 -->|True| n12
    n11 -->|False| n14
    n12 -->|False| n13
    n14 -->|True| n15
    n15 -->|False| n16
    n17 -->|True| n18
    n17 -->|False| n20
    n18 -->|False| n19
    n20 -->|True| n21
    n21 -->|False| n22
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n2,n4,n6,n8,n10,n11,n12,n14,n15,n17,n18,n20,n21 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n3,n5,n7,n9 failure
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n13,n16,n19,n22,n23 result
```

## Worked path

R42 checks a down rule for A at a target of 2. The price is 2, so H is false. I is true
and the down alert is returned.
