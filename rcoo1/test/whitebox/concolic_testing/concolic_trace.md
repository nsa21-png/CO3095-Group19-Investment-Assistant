# RHEMA-01 – Concolic Testing

## Function

create_profile()

## Testing Approach

Manual concolic testing was used to explore the validation
paths of the investor profile function.

A valid concrete input was selected as the starting point.
The validation conditions were then examined and negated
individually, working backwards through the successful path.

Each new input preserves the preceding conditions so that
the intended validation decision can be reached.

## Initial Concrete Input

| Variable | Input |
|---|---|
| Name | Alex |
| Age | 25 |
| Annual income | 30000 |
| Monthly expenses | 1000 |
| Savings | 5000 |
| Experience | beginner |

Expected result: Successful investor profile creation.

## Execution Trace

Each execution starts from the original concrete input.
Only the specified field is changed.

| Test | Path | Negated condition | New input | Expected result |
|---|---|---|---|---|
| 01 | P18 | None – valid seed | Original input | Valid profile |
| 02 | P17 | Experience is supported | expert | ValueError |
| 03 | P16 | Experience is text | 123 | ValueError |
| 04 | P15 | Savings >= 0 | -100 | ValueError |
| 05 | P14 | Savings is finite | Infinity | ValueError |
| 06 | P13 | Savings is numeric | "invalid" | ValueError |
| 07 | P12 | Expenses >= 0 | -100 | ValueError |
| 08 | P11 | Expenses are finite | Infinity | ValueError |
| 09 | P10 | Expenses are numeric | "invalid" | ValueError |
| 10 | P09 | Income >= 0 | -100 | ValueError |
| 11 | P08 | Income is finite | Infinity | ValueError |
| 12 | P07 | Income is numeric | "money" | ValueError |
| 13 | P06 | Age <= 120 | 121 | ValueError |
| 14 | P05 | Age >= 18 | 17 | ValueError |
| 15 | P04 | Age is an integer | 25.5 | ValueError |
| 16 | P03 | Trimmed name length <= 50 | 51 characters | ValueError |
| 17 | P02 | Trimmed name is non-empty | Three spaces | ValueError |
| 18 | P01 | Name is text | 123 | ValueError |

## Example of Constraint Negation

The initial execution uses an age of 25.

The original age constraints are:

- Age is an integer.
- Age >= 18.
- Age <= 120.

Negating the maximum age condition produces:

- Age is an integer.
- Age >= 18.
- Age > 120.

A concrete value of 121 satisfies these modified constraints
and reaches rejection path P06.

Negating the minimum age condition instead produces an age
below 18. A value of 17 reaches rejection path P05.

The same approach was applied to the remaining validation
conditions.

## Test Results

- Total tests: 18
- Passed: 18
- Failed: 0
- Statement coverage: 100%
- Branch coverage: 100%

## Conclusion

The test cases target all 18 validation paths identified
in the symbolic execution tree, including 17 rejection
paths and one successful profile creation path.

The test inputs were derived manually by negating
individual constraints. Automated unit tests were then
used to check the expected outcomes.
