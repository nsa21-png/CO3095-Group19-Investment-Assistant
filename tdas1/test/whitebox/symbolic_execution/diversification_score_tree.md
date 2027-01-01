# DAVID-07 | Diversification score

The tree shows 8 paths with at most one visit to each loop body. R numbers match the runs
in the [full table](diversification_score.md) and [test
inputs](diversification_score.json).

A holding supplies a symbol and a value. Zero contributes nothing. Repeated symbols are
combined before the squared weights are calculated. The tests check the majority flag
before rounding.

Each edge adds a condition to the path. True means + and false means −. An asterisk asks
if another item is available. A single edge means only that outcome is feasible here.

The [amount subtree](amounts_tree.md) covers the shared conversion checks.

B stops an empty list before the loop. A zero value leaves the totals empty. One positive
symbol takes the entire weight.

```mermaid
flowchart TD
    n1{{"A · Invalid container?"}}
    n2["R1 · ValueError"]
    n3{{"B · Empty holdings?"}}
    n4["R2 · ValueError"]
    n5{{"* · Next holding?"}}
    n6{{"D · Row not a dictionary?"}}
    n7["R3 · ValueError"]
    n8{{"E · Symbol not text?"}}
    n9["R4 · ValueError"]
    n10{{"F · Invalid symbol?"}}
    n11["R5 · ValueError"]
    n12{{"G · Invalid value?"}}
    n13["R6 · ValueError"]
    n14{{"H · Value zero?"}}
    n15{{"* · Next holding?"}}
    n16{{"I · No positive value?"}}
    n17["R7 · ValueError"]
    n18{{"* · Next holding?"}}
    n19{{"I · No positive value?"}}
    n20["R8 · Score 0"]
    n1 -->|True| n2
    n1 -->|False| n3
    n3 -->|True| n4
    n3 -->|False| n5
    n5 -->|True| n6
    n6 -->|True| n7
    n6 -->|False| n8
    n8 -->|True| n9
    n8 -->|False| n10
    n10 -->|True| n11
    n10 -->|False| n12
    n12 -->|True| n13
    n12 -->|False| n14
    n14 -->|True| n15
    n14 -->|False| n18
    n15 -->|False| n16
    n16 -->|True| n17
    n18 -->|False| n19
    n19 -->|False| n20
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n3,n5,n6,n8,n10,n12,n14,n15,n16,n18,n19 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n2,n4,n7,n9,n11,n13,n17 failure
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n20 result
```

## Worked path

R8 contains Y worth 30. Its weight is 1, so the score is 100 × (1 − 1²) = 0. R20 in the
full table adds a second symbol, giving weights of 0.25 and 0.75 and a score of 37.5.
