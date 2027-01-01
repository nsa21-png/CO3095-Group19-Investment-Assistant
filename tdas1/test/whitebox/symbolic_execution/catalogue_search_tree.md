# DAVID-01 | Catalogue search

The tree shows 41 paths with at most one visit to each loop body. R numbers match the runs
in the [full table](catalogue_search.md) and [test inputs](catalogue_search.json).

The query is x. The lower limit is 1 and an optional upper limit is 2. A matching code
bypasses the name check. An active type filter can skip a product before the text search.

Each edge adds a condition to the path. True means + and false means −. An asterisk asks
if another item is available. A single edge means only that outcome is feasible here.

A numbered continuation carries every condition above it to the matching part below.

The [amount subtree](amounts_tree.md) covers the shared conversion checks.

## Part 1. Search inputs

The first product inherits the upper limit from D. H selects the relevant type filter.

```mermaid
flowchart TD
    n1{{"A · Query not text?"}}
    n2["R1 · TypeError"]
    n3{{"B · Unknown kind?"}}
    n4["R2 · ValueError"]
    n5{{"C · Invalid minimum?"}}
    n6["R3 · ValueError"]
    n7{{"D · Maximum supplied?"}}
    n8{{"E · Invalid maximum?"}}
    n9["R4 · ValueError"]
    n10{{"F · High below low?"}}
    n11["R5 · ValueError"]
    n12{{"* · Next product?"}}
    n13{{"H · Kind supplied?"}}
    n14(["Go to part 2"])
    n15(["Go to part 3"])
    n16["R168 · No match"]
    n17{{"* · Next product?"}}
    n18{{"H · Kind supplied?"}}
    n19(["Go to part 4"])
    n20(["Go to part 5"])
    n21["R267 · No match"]
    n1 -->|True| n2
    n1 -->|False| n3
    n3 -->|True| n4
    n3 -->|False| n5
    n5 -->|True| n6
    n5 -->|False| n7
    n7 -->|True| n8
    n7 -->|False| n17
    n8 -->|True| n9
    n8 -->|False| n10
    n10 -->|True| n11
    n10 -->|False| n12
    n12 -->|True| n13
    n12 -->|False| n16
    n13 -->|True| n14
    n13 -->|False| n15
    n17 -->|True| n18
    n17 -->|False| n21
    n18 -->|True| n19
    n18 -->|False| n20
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n3,n5,n7,n8,n10,n12,n13,n17,n18 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n2,n4,n6,n9,n11 failure
    classDef carry fill:#f1edfc,stroke:#7760ac,color:#4b3978
    class n14,n15,n19,n20 carry
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n16,n21 result
```

## Part 2. Upper limit and type filter

Start with `A- B- C- D+ E- F- *+ H+`. A mismatched type skips the price checks. Both price
limits include equality.

```mermaid
flowchart TD
    n1{{"I · Different kind?"}}
    n2{{"* · Next product?"}}
    n3["R16 · No match"]
    n4{{"J · Code misses?"}}
    n5{{"K · Name misses?"}}
    n6{{"* · Next product?"}}
    n7["R27 · No match"]
    n8{{"L · Invalid price?"}}
    n9["R28 · ValueError"]
    n10{{"M · Below minimum?"}}
    n11{{"* · Next product?"}}
    n12["R39 · No match"]
    n13{{"N · Maximum active?"}}
    n14{{"O · Above maximum?"}}
    n15{{"* · Next product?"}}
    n16["R50 · No match"]
    n17{{"* · Next product?"}}
    n18["R61 · Return Y0"]
    n19{{"L · Invalid price?"}}
    n20["R62 · ValueError"]
    n21{{"M · Below minimum?"}}
    n22{{"* · Next product?"}}
    n23["R73 · No match"]
    n24{{"N · Maximum active?"}}
    n25{{"O · Above maximum?"}}
    n26{{"* · Next product?"}}
    n27["R84 · No match"]
    n28{{"* · Next product?"}}
    n29["R95 · Return X0"]
    n1 -->|True| n2
    n1 -->|False| n4
    n2 -->|False| n3
    n4 -->|True| n5
    n4 -->|False| n19
    n5 -->|True| n6
    n5 -->|False| n8
    n6 -->|False| n7
    n8 -->|True| n9
    n8 -->|False| n10
    n10 -->|True| n11
    n10 -->|False| n13
    n11 -->|False| n12
    n13 -->|True| n14
    n14 -->|True| n15
    n14 -->|False| n17
    n15 -->|False| n16
    n17 -->|False| n18
    n19 -->|True| n20
    n19 -->|False| n21
    n21 -->|True| n22
    n21 -->|False| n24
    n22 -->|False| n23
    n24 -->|True| n25
    n25 -->|True| n26
    n25 -->|False| n28
    n26 -->|False| n27
    n28 -->|False| n29
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n2,n4,n5,n6,n8,n10,n11,n13,n14,n15,n17,n19,n21,n22,n24,n25,n26,n28 choice
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n3,n7,n12,n16,n18,n23,n27,n29 result
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n9,n20 failure
```

## Part 3. Upper limit only

Start with `A- B- C- D+ E- F- *+ H-`. The name is checked only when the code misses. N
must be true because the maximum passed validation.

```mermaid
flowchart TD
    n1{{"J · Code misses?"}}
    n2{{"K · Name misses?"}}
    n3{{"* · Next product?"}}
    n4["R105 · No match"]
    n5{{"L · Invalid price?"}}
    n6["R106 · ValueError"]
    n7{{"M · Below minimum?"}}
    n8{{"* · Next product?"}}
    n9["R116 · No match"]
    n10{{"N · Maximum active?"}}
    n11{{"O · Above maximum?"}}
    n12{{"* · Next product?"}}
    n13["R126 · No match"]
    n14{{"* · Next product?"}}
    n15["R136 · Return Y0"]
    n16{{"L · Invalid price?"}}
    n17["R137 · ValueError"]
    n18{{"M · Below minimum?"}}
    n19{{"* · Next product?"}}
    n20["R147 · No match"]
    n21{{"N · Maximum active?"}}
    n22{{"O · Above maximum?"}}
    n23{{"* · Next product?"}}
    n24["R157 · No match"]
    n25{{"* · Next product?"}}
    n26["R167 · Return X0"]
    n1 -->|True| n2
    n1 -->|False| n16
    n2 -->|True| n3
    n2 -->|False| n5
    n3 -->|False| n4
    n5 -->|True| n6
    n5 -->|False| n7
    n7 -->|True| n8
    n7 -->|False| n10
    n8 -->|False| n9
    n10 -->|True| n11
    n11 -->|True| n12
    n11 -->|False| n14
    n12 -->|False| n13
    n14 -->|False| n15
    n16 -->|True| n17
    n16 -->|False| n18
    n18 -->|True| n19
    n18 -->|False| n21
    n19 -->|False| n20
    n21 -->|True| n22
    n22 -->|True| n23
    n22 -->|False| n25
    n23 -->|False| n24
    n25 -->|False| n26
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n2,n3,n5,n7,n8,n10,n11,n12,n14,n16,n18,n19,n21,n22,n23,n25 choice
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n4,n9,n13,n15,n20,n24,n26 result
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n6,n17 failure
```

## Part 4. Type filter only

Start with `A- B- C- D- *+ H+`. N must be false. A matching product at or above the
minimum needs no upper price test.

```mermaid
flowchart TD
    n1{{"I · Different kind?"}}
    n2{{"* · Next product?"}}
    n3["R177 · No match"]
    n4{{"J · Code misses?"}}
    n5{{"K · Name misses?"}}
    n6{{"* · Next product?"}}
    n7["R186 · No match"]
    n8{{"L · Invalid price?"}}
    n9["R187 · ValueError"]
    n10{{"M · Below minimum?"}}
    n11{{"* · Next product?"}}
    n12["R196 · No match"]
    n13{{"N · Maximum active?"}}
    n14{{"* · Next product?"}}
    n15["R205 · Return Y0"]
    n16{{"L · Invalid price?"}}
    n17["R206 · ValueError"]
    n18{{"M · Below minimum?"}}
    n19{{"* · Next product?"}}
    n20["R215 · No match"]
    n21{{"N · Maximum active?"}}
    n22{{"* · Next product?"}}
    n23["R224 · Return X0"]
    n1 -->|True| n2
    n1 -->|False| n4
    n2 -->|False| n3
    n4 -->|True| n5
    n4 -->|False| n16
    n5 -->|True| n6
    n5 -->|False| n8
    n6 -->|False| n7
    n8 -->|True| n9
    n8 -->|False| n10
    n10 -->|True| n11
    n10 -->|False| n13
    n11 -->|False| n12
    n13 -->|False| n14
    n14 -->|False| n15
    n16 -->|True| n17
    n16 -->|False| n18
    n18 -->|True| n19
    n18 -->|False| n21
    n19 -->|False| n20
    n21 -->|False| n22
    n22 -->|False| n23
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n2,n4,n5,n6,n8,n10,n11,n13,n14,n16,n18,n19,n21,n22 choice
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n3,n7,n12,n15,n20,n23 result
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n9,n17 failure
```

## Part 5. No type filter or upper limit

Start with `A- B- C- D- *+ H-`. The minimum still applies. A hit by name and a hit by code
have distinct paths.

```mermaid
flowchart TD
    n1{{"J · Code misses?"}}
    n2{{"K · Name misses?"}}
    n3{{"* · Next product?"}}
    n4["R232 · No match"]
    n5{{"L · Invalid price?"}}
    n6["R233 · ValueError"]
    n7{{"M · Below minimum?"}}
    n8{{"* · Next product?"}}
    n9["R241 · No match"]
    n10{{"N · Maximum active?"}}
    n11{{"* · Next product?"}}
    n12["R249 · Return Y0"]
    n13{{"L · Invalid price?"}}
    n14["R250 · ValueError"]
    n15{{"M · Below minimum?"}}
    n16{{"* · Next product?"}}
    n17["R258 · No match"]
    n18{{"N · Maximum active?"}}
    n19{{"* · Next product?"}}
    n20["R266 · Return X0"]
    n1 -->|True| n2
    n1 -->|False| n13
    n2 -->|True| n3
    n2 -->|False| n5
    n3 -->|False| n4
    n5 -->|True| n6
    n5 -->|False| n7
    n7 -->|True| n8
    n7 -->|False| n10
    n8 -->|False| n9
    n10 -->|False| n11
    n11 -->|False| n12
    n13 -->|True| n14
    n13 -->|False| n15
    n15 -->|True| n16
    n15 -->|False| n18
    n16 -->|False| n17
    n18 -->|False| n19
    n19 -->|False| n20
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n2,n3,n5,n7,n8,n10,n11,n13,n15,n16,n18,n19 choice
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n4,n9,n12,n17,n20 result
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n6,n14 failure
```

## Worked path

R61 reaches part 2. The type matches, the code misses and the name matches. The price
passes both limits, so Y0 is copied into the result.
