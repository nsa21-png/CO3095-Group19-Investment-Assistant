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
## Step-by-Step Concolic Execution

### Step 1 – Initial concrete execution

The starting input is:

("Alex", 25, 30000, 1000, 5000, "beginner")

The symbolic variables are:

- N = Name
- A = Age
- I = Annual income
- E = Monthly expenses
- S = Savings
- X = Investment experience

### Step 2 – Record the initial path condition

The successful execution follows path P18.

The path condition is the conjunction of these constraints:

- C1: N is a string.
- C2: The trimmed name is not empty.
- C3: The trimmed name length is at most 50.
- C4: A is an integer.
- C5: A >= 18.
- C6: A <= 120.
- C7: I is numeric.
- C8: I is finite.
- C9: I >= 0.
- C10: E is numeric.
- C11: E is finite.
- C12: E >= 0.
- C13: S is numeric.
- C14: S is finite.
- C15: S >= 0.
- C16: X is a string.
- C17: The normalised X is beginner, intermediate or advanced.

Initial path condition:

PC = C1 AND C2 AND C3 AND C4 AND C5 AND C6 AND C7
AND C8 AND C9 AND C10 AND C11 AND C12 AND C13
AND C14 AND C15 AND C16 AND C17.

Result: Successful profile creation.

### Step 3 – Flip individual conditions

Starting from the successful execution, each condition
is negated in reverse order while retaining all preceding
constraints.

The notation C1..C16 means that all conditions from
C1 to C16 are true. NOT indicates a negated condition.

| Path | New path condition | Changed input | Result |
|---|---|---|---|
| P17 | C1..C16 AND NOT C17 | X = "expert" | ValueError |
| P16 | C1..C15 AND NOT C16 | X = 123 | ValueError |
| P15 | C1..C14 AND NOT C15 | S = -100 | ValueError |
| P14 | C1..C13 AND NOT C14 | S = Infinity | ValueError |
| P13 | C1..C12 AND NOT C13 | S = "invalid" | ValueError |
| P12 | C1..C11 AND NOT C12 | E = -100 | ValueError |
| P11 | C1..C10 AND NOT C11 | E = Infinity | ValueError |
| P10 | C1..C9 AND NOT C10 | E = "invalid" | ValueError |
| P09 | C1..C8 AND NOT C9 | I = -100 | ValueError |
| P08 | C1..C7 AND NOT C8 | I = Infinity | ValueError |
| P07 | C1..C6 AND NOT C7 | I = "money" | ValueError |
| P06 | C1..C5 AND NOT C6 | A = 121 | ValueError |
| P05 | C1..C4 AND NOT C5 | A = 17 | ValueError |
| P04 | C1..C3 AND NOT C4 | A = 25.5 | ValueError |
| P03 | C1..C2 AND NOT C3 | N = "A" repeated 51 times | ValueError |
| P02 | C1 AND NOT C2 | N = three spaces | ValueError |
| P01 | NOT C1 | N = 123 | ValueError |

### Step 4 – Execute the new inputs

For each alternative path, the original concrete input
is restored before changing the selected variable.

For example, negating C15 changes the savings constraint
from S >= 0 to S < 0.

New concrete input:

("Alex", 25, 30000, 1000, -100, "beginner")

Path condition:

C1..C14 AND NOT C15

Expected result: ValueError.

The earlier validation conditions remain satisfied,
allowing execution to reach the negative savings check.

### Step 5 – Verify the results

All 18 manually derived inputs were executed using
Python unittest. The successful input returned a profile,
while the 17 invalid inputs raised ValueError as expected.

The paths correspond to P01–P18 in the symbolic
execution tree.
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
