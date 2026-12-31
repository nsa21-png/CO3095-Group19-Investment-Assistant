# DAVID-04 | Recommended asset mix

The tree shows 25 paths with at most one visit to each loop body. R numbers match the runs
in the [full table](recommended_asset_mix.md) and [test
inputs](recommended_asset_mix.json).

The deposit loop and the spare penny loop each run at most once here. The displayed
amounts are pennies for bonds, funds and shares in that order. A single number becomes a
list before F runs.

Each edge adds a condition to the path. True means + and false means −. An asterisk asks
if another item is available. A single edge means only that outcome is feasible here.

A numbered continuation carries every condition above it to the matching part below.

The [amount subtree](amounts_tree.md) covers the shared conversion checks.

## Part 1. Read the risk level

A dictionary must first pass B. Both input forms require a text level of low, medium or
high.

```mermaid
flowchart TD
    n1{{"A · Profile dictionary?"}}
    n2{{"B · Inconsistent?"}}
    n3["R20 · ValueError"]
    n4{{"C · Level not text?"}}
    n5["R21 · ValueError"]
    n6{{"D · Unknown level?"}}
    n7["R22 · ValueError"]
    n8(["Go to part 3"])
    n9{{"C · Level not text?"}}
    n10["R1 · ValueError"]
    n11{{"D · Unknown level?"}}
    n12["R2 · ValueError"]
    n13(["Go to part 2"])
    n1 -->|True| n2
    n1 -->|False| n9
    n2 -->|True| n3
    n2 -->|False| n4
    n4 -->|True| n5
    n4 -->|False| n6
    n6 -->|True| n7
    n6 -->|False| n8
    n9 -->|True| n10
    n9 -->|False| n11
    n11 -->|True| n12
    n11 -->|False| n13
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n2,n4,n6,n9,n11 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n3,n5,n7,n10,n12 failure
    classDef carry fill:#f1edfc,stroke:#7760ac,color:#4b3978
    class n8,n13 carry
```

## Part 2. Level supplied directly

Start with `A- C- D-`. A list may be empty. A scalar creates one deposit. After deposits,
an extra penny goes to the largest fractional remainder.

```mermaid
flowchart TD
    n1{{"E · Single amount?"}}
    n2{{"F · Invalid container?"}}
    n3{{"* · Next deposit?"}}
    n4{{"H · Invalid amount?"}}
    n5["R3 · ValueError"]
    n6{{"I · Zero amount?"}}
    n7["R4 · ValueError"]
    n8{{"* · Next deposit?"}}
    n9{{"* · Spare penny?"}}
    n10{{"* · Spare penny?"}}
    n11["R5 · 1/0/0 pence"]
    n12["R7 · 40/40/20 pence"]
    n13{{"F · Invalid container?"}}
    n14["R8 · ValueError"]
    n15{{"* · Next deposit?"}}
    n16{{"H · Invalid amount?"}}
    n17["R10 · ValueError"]
    n18{{"I · Zero amount?"}}
    n19["R11 · ValueError"]
    n20{{"* · Next deposit?"}}
    n21{{"* · Spare penny?"}}
    n22{{"* · Spare penny?"}}
    n23["R12 · 1/0/0 pence"]
    n24["R14 · 40/40/20 pence"]
    n25{{"* · Spare penny?"}}
    n26["R9 · 0/0/0 pence"]
    n1 -->|True| n2
    n1 -->|False| n13
    n2 -->|False| n3
    n3 -->|True| n4
    n4 -->|True| n5
    n4 -->|False| n6
    n6 -->|True| n7
    n6 -->|False| n8
    n8 -->|False| n9
    n9 -->|True| n10
    n9 -->|False| n12
    n10 -->|False| n11
    n13 -->|True| n14
    n13 -->|False| n15
    n15 -->|True| n16
    n15 -->|False| n25
    n16 -->|True| n17
    n16 -->|False| n18
    n18 -->|True| n19
    n18 -->|False| n20
    n20 -->|False| n21
    n21 -->|True| n22
    n21 -->|False| n24
    n22 -->|False| n23
    n25 -->|False| n26
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n2,n3,n4,n6,n8,n9,n10,n13,n15,n16,n18,n20,n21,n22,n25 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n5,n7,n14,n17,n19 failure
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n11,n12,n23,n24,n26 result
```

## Part 3. Level from a profile

Start with `A+ B- C- D-`. The same amount decisions follow a consistent profile. The
second loop distributes at most one spare penny here.

```mermaid
flowchart TD
    n1{{"E · Single amount?"}}
    n2{{"F · Invalid container?"}}
    n3{{"* · Next deposit?"}}
    n4{{"H · Invalid amount?"}}
    n5["R23 · ValueError"]
    n6{{"I · Zero amount?"}}
    n7["R24 · ValueError"]
    n8{{"* · Next deposit?"}}
    n9{{"* · Spare penny?"}}
    n10{{"* · Spare penny?"}}
    n11["R25 · 1/0/0 pence"]
    n12["R27 · 40/40/20 pence"]
    n13{{"F · Invalid container?"}}
    n14["R28 · ValueError"]
    n15{{"* · Next deposit?"}}
    n16{{"H · Invalid amount?"}}
    n17["R30 · ValueError"]
    n18{{"I · Zero amount?"}}
    n19["R31 · ValueError"]
    n20{{"* · Next deposit?"}}
    n21{{"* · Spare penny?"}}
    n22{{"* · Spare penny?"}}
    n23["R32 · 1/0/0 pence"]
    n24["R34 · 40/40/20 pence"]
    n25{{"* · Spare penny?"}}
    n26["R29 · 0/0/0 pence"]
    n1 -->|True| n2
    n1 -->|False| n13
    n2 -->|False| n3
    n3 -->|True| n4
    n4 -->|True| n5
    n4 -->|False| n6
    n6 -->|True| n7
    n6 -->|False| n8
    n8 -->|False| n9
    n9 -->|True| n10
    n9 -->|False| n12
    n10 -->|False| n11
    n13 -->|True| n14
    n13 -->|False| n15
    n15 -->|True| n16
    n15 -->|False| n25
    n16 -->|True| n17
    n16 -->|False| n18
    n18 -->|True| n19
    n18 -->|False| n20
    n20 -->|False| n21
    n21 -->|True| n22
    n21 -->|False| n24
    n22 -->|False| n23
    n25 -->|False| n26
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n2,n3,n4,n6,n8,n9,n10,n13,n15,n16,n18,n20,n21,n22,n25 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n5,n7,n14,n17,n19 failure
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n11,n12,n23,n24,n26 result
```

## Worked path

R5 uses medium risk and 1p. The exact split is 0.4p, 0.4p and 0.2p. After rounding down,
the first equal remainder wins and the bond receives 1p.
