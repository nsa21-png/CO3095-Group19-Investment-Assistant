# Shared helper | Amount conversion

The six leaves M1 to M6 follow the example order in the [amount
table](catalogue_search.md#amount-subtree) and [conversion test](test_amounts.py).

The helper accepts integers, floats and Decimals that can be expressed in whole pennies.
Its branches are checked separately from each caller.

Follow the edges from A. A rejected amount returns None to the calling function.

D checks the decimal exponent. E checks whether any digit after the second decimal place
changes the value.

```mermaid
flowchart TD
    n1{{"A · Unsupported type?"}}
    n2["M1 · Invalid"]
    n3{{"B · Nonfinite amount?"}}
    n4["M2 · Invalid"]
    n5{{"C · Negative amount?"}}
    n6["M3 · Invalid"]
    n7{{"D · Exponent below −2?"}}
    n8{{"E · Extra nonzero digit?"}}
    n9["M5 · Invalid"]
    n10["M6 · Valid"]
    n11["M4 · Valid"]
    n1 -->|True| n2
    n1 -->|False| n3
    n3 -->|True| n4
    n3 -->|False| n5
    n5 -->|True| n6
    n5 -->|False| n7
    n7 -->|True| n8
    n7 -->|False| n11
    n8 -->|True| n9
    n8 -->|False| n10
    classDef choice fill:#eff5fa,stroke:#607b94,color:#122f47
    class n1,n3,n5,n7,n8 choice
    classDef failure fill:#fff1ed,stroke:#b7614e,color:#782f21
    class n2,n4,n6,n9 failure
    classDef result fill:#e5f6ef,stroke:#32846f,color:#125741
    class n10,n11 result
```

## Worked path

M5 rejects 9.991 because the last digit is nonzero. M6 accepts 9.990 because the extra
digit is zero.
