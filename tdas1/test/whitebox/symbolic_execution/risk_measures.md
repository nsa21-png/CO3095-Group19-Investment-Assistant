# Risk measure paths

A rejects the wrong container, B rejects fewer than two observations,
C rejects an invalid first value and D rejects an initial zero.
E is the loop, shown as an asterisk. Each new period checks F for division by zero and G for an invalid amount.
H records a loss, I records a new peak and J records a deeper drawdown.

## Counting paths

For up to two periods, four checks can reject the series before the loop.
The first period starts above zero. It can reject the new value, finish at a
new high, finish level or finish below the peak. A second period can then
fail its quote check or take one of those three groups of decisions. After a
fall to zero, one extra path rejects the next period before division.
This gives 4 + 1 + 3 + 3 × 4 + 1 = 21 paths through the explicit conditions.
The table assumes each percentage fits the decimal rounding precision.
Boundary, statement and branch tests also exercise the exception when a
percentage is too large to round.

A recovery that stays at or below the earlier peak has the same decisions as
a flat period. The table includes a recovery from 80 to 100. A longer series
can also fall without exceeding a previous drawdown. The separate loop
tests exercise this case. The result column gives volatility and maximum
drawdown in percent. Each input also checks the worst return and loss count.

The [inputs and expected results](risk_measures.json) use zero as the first flip position.
The table counts decisions from one. Each parent shares the path up to the flip.
Read + as true and − as false. An asterisk records a loop check.
The price conversion helper has its own tests. Here its outcome is an input to the next decision.

| Run | Parent | Flip | Decisions | Expected result |
| --- | --- | --- | --- | --- |
| 1 | Seed | Seed | A+ | ValueError |
| 2 | 1 | 1 | A− B+ | ValueError |
| 3 | 2 | 2 | A− B− C+ | ValueError |
| 4 | 3 | 3 | A− B− C− D+ | ValueError |
| 5 | 4 | 4 | A− B− C− D− *+ F− G+ | ValueError |
| 6 | 5 | 7 | A− B− C− D− *+ F− G− H− I+ J− *− | 0% and 0% |
| 7 | 6 | 11 | A− B− C− D− *+ F− G− H− I+ J− *+ F− G+ | ValueError |
| 8 | 7 | 13 | A− B− C− D− *+ F− G− H− I+ J− *+ F− G− H− I+ J− *− | 0% and 0% |
| 9 | 8 | 15 | A− B− C− D− *+ F− G− H− I+ J− *+ F− G− H− I− J− *− | 10% and 0% |
| 10 | 8 | 14 | A− B− C− D− *+ F− G− H− I+ J− *+ F− G− H+ I− J+ *− | 20% and 20% |
| 11 | 6 | 9 | A− B− C− D− *+ F− G− H− I− J− *− | 0% and 0% |
| 12 | 11 | 11 | A− B− C− D− *+ F− G− H− I− J− *+ F− G+ | ValueError |
| 13 | 12 | 13 | A− B− C− D− *+ F− G− H− I− J− *+ F− G− H− I+ J− *− | 10% and 0% |
| 14 | 13 | 15 | A− B− C− D− *+ F− G− H− I− J− *+ F− G− H− I− J− *− | 0% and 0% |
| 15 | 13 | 14 | A− B− C− D− *+ F− G− H− I− J− *+ F− G− H+ I− J+ *− | 10% and 20% |
| 16 | 6 | 8 | A− B− C− D− *+ F− G− H+ I− J+ *− | 0% and 20% |
| 17 | 16 | 11 | A− B− C− D− *+ F− G− H+ I− J+ *+ F+ | ValueError |
| 18 | 17 | 12 | A− B− C− D− *+ F− G− H+ I− J+ *+ F− G+ | ValueError |
| 19 | 18 | 13 | A− B− C− D− *+ F− G− H+ I− J+ *+ F− G− H− I+ J− *− | 35% and 20% |
| 20 | 19 | 15 | A− B− C− D− *+ F− G− H+ I− J+ *+ F− G− H− I− J− *− | 22.5% and 20% |
| 21 | 19 | 14 | A− B− C− D− *+ F− G− H+ I− J+ *+ F− G− H+ I− J+ *− | 2.5% and 40% |
