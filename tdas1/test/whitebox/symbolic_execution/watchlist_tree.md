# DAVID-02 | Watchlist

The tree shows 20 paths with at most one visit to each loop body. R numbers match the runs
in the [full table](watchlist.md) and [test inputs](watchlist.json).

P01 to P20 match the [report table](watchlist_report.md). Ten paths enter the loop and ten
finish without entering it. A and B are catalogue codes. Z is unknown.

Each edge adds a condition to the path. True means + and false means −. An asterisk asks
if another item is available. A single edge means only that outcome is feasible here.

A numbered continuation carries every condition above it to the matching part below.

## Part 1. View, clear and input checks

Clear returns an empty list immediately. A valid view copies the first saved code.

```mermaid
flowchart TD
    n1{{"A · Unknown action?"}}
    n2["P01 / R1 · ValueError"]
    n3{{"B · Invalid saved list?"}}
    n4["P02 / R2 · TypeError"]
    n5{{"C · View or clear?"}}
    n6{{"D · Code supplied?"}}
    n7["P03 / R3 · ValueError"]
    n8{{"G · Clear list?"}}
    n9["P04 / R4 · Empty list"]
    n10{{"* · Next saved item?"}}
    n11{{"I · Item not text?"}}
    n12["P05 / R5 · ValueError"]
    n13{{"J · Blank item?"}}
    n14["P06 / R6 · ValueError"]
    n15{{"K · Remove action?"}}
    n16{{"M · New item?"}}
    n17{{"* · Next saved item?"}}
    n18{{"N · Add action?"}}
    n19["P07 / R11 · Keep A"]
    n20{{"N · Add action?"}}
    n21["P08 / R12 · Empty list"]
    n22(["Go to part 2"])
    n1 -->|True| n2
    n1 -->|False| n3
    n3 -->|True| n4
    n3 -->|False| n5
    n5 -->|True| n6
    n5 -->|False| n22
    n6 -->|True| n7
    n6 -->|False| n8
    n8 -->|True| n9
    n8 -->|False| n10
    n10 -->|True| n11
    n10 -->|False| n20
    n11 -->|True| n12
    n11 -->|False| n13
    n13 -->|True| n14
    n13 -->|False| n15
    n15 -->|False| n16
    n16 -->|True| n17
    n17 -->|False| n18
    n18 -->|False| n19
    n20 -->|False| n21
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n3,n5,n6,n8,n10,n11,n13,n15,n16,n17,n18,n20 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n2,n4,n7,n12,n14 failure
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n9,n19,n21 result
    classDef carry fill:#f1edfc,stroke:#7760ac,color:#4b3978
    class n22 carry
```

## Part 2. Add and remove

Start with `A- B- C-`. Remove skips a matching item. Add checks the catalogue after the
loop, then avoids a duplicate.

```mermaid
flowchart TD
    n1{{"E · Code not text?"}}
    n2["P09 / R13 · ValueError"]
    n3{{"F · Blank code?"}}
    n4["P10 / R14 · ValueError"]
    n5{{"G · Clear list?"}}
    n6{{"* · Next saved item?"}}
    n7{{"I · Item not text?"}}
    n8["P11 / R15 · ValueError"]
    n9{{"J · Blank item?"}}
    n10["P12 / R16 · ValueError"]
    n11{{"K · Remove action?"}}
    n12{{"L · Item equals code?"}}
    n13{{"* · Next saved item?"}}
    n14{{"N · Add action?"}}
    n15["P13 / R21 · Empty list"]
    n16{{"M · New item?"}}
    n17{{"* · Next saved item?"}}
    n18{{"N · Add action?"}}
    n19["P14 / R27 · Keep A"]
    n20{{"M · New item?"}}
    n21{{"* · Next saved item?"}}
    n22{{"N · Add action?"}}
    n23{{"O · Unknown product?"}}
    n24["P15 / R36 · ValueError"]
    n25{{"P · Code still absent?"}}
    n26["P16 / R37 · Keep B, A"]
    n27["P17 / R38 · Keep A"]
    n28{{"N · Add action?"}}
    n29{{"O · Unknown product?"}}
    n30["P18 / R39 · ValueError"]
    n31{{"P · Code still absent?"}}
    n32["P19 / R40 · Keep A"]
    n33["P20 / R41 · Empty list"]
    n1 -->|True| n2
    n1 -->|False| n3
    n3 -->|True| n4
    n3 -->|False| n5
    n5 -->|False| n6
    n6 -->|True| n7
    n6 -->|False| n28
    n7 -->|True| n8
    n7 -->|False| n9
    n9 -->|True| n10
    n9 -->|False| n11
    n11 -->|True| n12
    n11 -->|False| n20
    n12 -->|True| n13
    n12 -->|False| n16
    n13 -->|False| n14
    n14 -->|False| n15
    n16 -->|True| n17
    n17 -->|False| n18
    n18 -->|False| n19
    n20 -->|True| n21
    n21 -->|False| n22
    n22 -->|True| n23
    n23 -->|True| n24
    n23 -->|False| n25
    n25 -->|True| n26
    n25 -->|False| n27
    n28 -->|True| n29
    n28 -->|False| n33
    n29 -->|True| n30
    n29 -->|False| n31
    n31 -->|True| n32
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n3,n5,n6,n7,n9,n11,n12,n13,n14,n16,n17,n18,n20,n21,n22,n23,n25,n28,n29,n31 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n2,n4,n8,n10,n24,n30 failure
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n15,n19,n26,n27,n32,n33 result
```

## Worked path

P17 follows R38. The saved item A is copied. Adding A passes the catalogue check at O, but
P is false because A is already present. The result still contains A once.
