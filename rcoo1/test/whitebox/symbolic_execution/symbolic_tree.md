# RHEMA-01 – Symbolic Execution Tree

## Function
create_profile()

## Symbolic Variables

| Variable | Description |
|----------|-------------|
| N | Investor name |
| A | Age |
| I | Annual income |
| E | Monthly expenses |
| S | Savings |
| X | Investment experience |

## Execution Tree

```mermaid
flowchart TD
    Start([Start]) --> A1{Is N text?}

    A1 -->|No| P01[P01 Invalid name type]
    A1 -->|Yes| A2{Is trimmed N non-empty?}

    A2 -->|No| P02[P02 Empty name]
    A2 -->|Yes| A3{Trimmed name length <= 50?}

    A3 -->|No| P03[P03 Name too long]
    A3 -->|Yes| A4{Is A an integer?}

    A4 -->|No| P04[P04 Invalid age type]
    A4 -->|Yes| A5{A >= 18?}

    A5 -->|No| P05[P05 Underage]
    A5 -->|Yes| A6{A <= 120?}

    A6 -->|No| P06[P06 Over maximum age]
    A6 -->|Yes| A7{Is I numeric?}

    A7 -->|No| P07[P07 Invalid income type]
    A7 -->|Yes| A8{Is I finite?}

    A8 -->|No| P08[P08 Non-finite income]
    A8 -->|Yes| A9{I >= 0?}

    A9 -->|No| P09[P09 Negative income]
    A9 -->|Yes| A10{Is E numeric?}

    A10 -->|No| P10[P10 Invalid expenses type]
    A10 -->|Yes| A11{Is E finite?}

    A11 -->|No| P11[P11 Non-finite expenses]
    A11 -->|Yes| A12{E >= 0?}

    A12 -->|No| P12[P12 Negative expenses]
    A12 -->|Yes| A13{Is S numeric?}

    A13 -->|No| P13[P13 Invalid savings type]
    A13 -->|Yes| A14{Is S finite?}

    A14 -->|No| P14[P14 Non-finite savings]
    A14 -->|Yes| A15{S >= 0?}

    A15 -->|No| P15[P15 Negative savings]
    A15 -->|Yes| A16{Is X text?}

    A16 -->|No| P16[P16 Invalid experience type]
    A16 -->|Yes| A17{Is normalised X supported?}

    A17 -->|No| P17[P17 Unsupported experience]
    A17 -->|Yes| P18[P18 Profile created]

    style P18 fill:#90EE90,color:#000
```

## Path Constraints

Each path requires all preceding decisions to pass before
reaching its final condition. The first failed condition
terminates execution with a ValueError.

| Path | Final condition | Example | Expected result |
|------|-----------------|---------|-----------------|
| P01 | N is not text | 123 | ValueError |
| P02 | Trimmed N is empty | Spaces | ValueError |
| P03 | Length of N > 50 | 51 characters | ValueError |
| P04 | A is not an integer | 25.5 | ValueError |
| P05 | A < 18 | 17 | ValueError |
| P06 | A > 120 | 121 | ValueError |
| P07 | I is not numeric | money | ValueError |
| P08 | I is not finite | Infinity | ValueError |
| P09 | I < 0 | -100 | ValueError |
| P10 | E is not numeric | invalid | ValueError |
| P11 | E is not finite | Infinity | ValueError |
| P12 | E < 0 | -100 | ValueError |
| P13 | S is not numeric | invalid | ValueError |
| P14 | S is not finite | Infinity | ValueError |
| P15 | S < 0 | -100 | ValueError |
| P16 | X is not text | 123 | ValueError |
| P17 | X is unsupported | expert | ValueError |
| P18 | All conditions satisfied | Valid profile | InvestorProfile |

## Execution Summary

The financial validation loop processes annual income,
monthly expenses and savings in that order. The tree
expands these three iterations individually.

The supported experience levels are beginner,
intermediate and advanced.

The tree models 18 feasible validation paths, including
17 rejection paths and one successful profile creation
path. Each path has a corresponding unit test.

## Test Results

- Total path tests: 18
- Passed: 18
- Failed: 0
- Statement coverage: 100%
- Branch coverage: 100%