# Product recommendation paths

A and B check the catalogue and mix. C checks the budget container before
D checks the required keys. E rejects the wrong types, F rejects a negative
budget and G rejects a mix without money. These give seven early exits.
The three budget types are checked as one predicate. The condition tests
also vary individual fields.

Each catalogue entry can fail at I (code type), J (blank code), K (record)
or M (price). The input table stores catalogue entries in pairs so that
an integer code stays an integer in JSON. L skips an unsupported
category, N skips a zero quote and O skips an unaffordable unit. P records
whether a quote leaves less unspent cash. A first affordable offer always
improves the empty choice. After a choice exists, a tie or worse offer can
take the other exit.

## Counting paths

With at most two entries there are seven validation failures, one empty
catalogue, four immediate entry failures and four first entries that finish.
Each of the four can continue to four failures or four successes. The first
successful purchase also allows a worse second quote. This gives
7 + 1 + 4 + 4 + 4 × 8 + 1 = 49 paths. Longer catalogues repeat the entry
checks. The loop tests include ten entries.

A valid run below reports the fund code, whole units and pennies left over.
The other two example allocations are zero.

The [inputs and expected results](product_recommendations.json) use zero as the first flip position.
The table counts decisions from one. Each parent shares the path up to the flip.
Read + as true and − as false. An asterisk records a loop check.
The price conversion helper has its own tests. Here its outcome is an input to the next decision.

| Run | Parent | Flip | Decisions | Expected result |
| --- | --- | --- | --- | --- |
| 1 | Seed | Seed | A+ | ValueError |
| 2 | 1 | 1 | A− B+ | ValueError |
| 3 | 2 | 2 | A− B− C+ | ValueError |
| 4 | 3 | 3 | A− B− C− D+ | ValueError |
| 5 | 4 | 4 | A− B− C− D− E+ | ValueError |
| 6 | 5 | 5 | A− B− C− D− E− F+ | ValueError |
| 7 | 6 | 6 | A− B− C− D− E− F− G+ | ValueError |
| 8 | 7 | 7 | A− B− C− D− E− F− G− *− | None, 0, 100p |
| 9 | 8 | 8 | A− B− C− D− E− F− G− *+ I+ | ValueError |
| 10 | 9 | 9 | A− B− C− D− E− F− G− *+ I− J+ | ValueError |
| 11 | 10 | 10 | A− B− C− D− E− F− G− *+ I− J− K+ | ValueError |
| 12 | 11 | 11 | A− B− C− D− E− F− G− *+ I− J− K− L− M+ | ValueError |
| 13 | 12 | 12 | A− B− C− D− E− F− G− *+ I− J− K− L+ *− | None, 0, 100p |
| 14 | 13 | 13 | A− B− C− D− E− F− G− *+ I− J− K− L+ *+ I+ | ValueError |
| 15 | 14 | 14 | A− B− C− D− E− F− G− *+ I− J− K− L+ *+ I− J+ | ValueError |
| 16 | 15 | 15 | A− B− C− D− E− F− G− *+ I− J− K− L+ *+ I− J− K+ | ValueError |
| 17 | 16 | 16 | A− B− C− D− E− F− G− *+ I− J− K− L+ *+ I− J− K− L− M+ | ValueError |
| 18 | 17 | 17 | A− B− C− D− E− F− G− *+ I− J− K− L+ *+ I− J− K− L+ *− | None, 0, 100p |
| 19 | 17 | 18 | A− B− C− D− E− F− G− *+ I− J− K− L+ *+ I− J− K− L− M− N+ *− | None, 0, 100p |
| 20 | 19 | 19 | A− B− C− D− E− F− G− *+ I− J− K− L+ *+ I− J− K− L− M− N− O+ *− | None, 0, 100p |
| 21 | 20 | 20 | A− B− C− D− E− F− G− *+ I− J− K− L+ *+ I− J− K− L− M− N− O− P+ *− | B, 2, 0p |
| 22 | 12 | 13 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N+ *− | None, 0, 100p |
| 23 | 22 | 15 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N+ *+ I+ | ValueError |
| 24 | 23 | 16 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N+ *+ I− J+ | ValueError |
| 25 | 24 | 17 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N+ *+ I− J− K+ | ValueError |
| 26 | 25 | 18 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N+ *+ I− J− K− L− M+ | ValueError |
| 27 | 26 | 19 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N+ *+ I− J− K− L+ *− | None, 0, 100p |
| 28 | 26 | 20 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N+ *+ I− J− K− L− M− N+ *− | None, 0, 100p |
| 29 | 28 | 21 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N+ *+ I− J− K− L− M− N− O+ *− | None, 0, 100p |
| 30 | 29 | 22 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N+ *+ I− J− K− L− M− N− O− P+ *− | B, 2, 0p |
| 31 | 22 | 14 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O+ *− | None, 0, 100p |
| 32 | 31 | 16 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O+ *+ I+ | ValueError |
| 33 | 32 | 17 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O+ *+ I− J+ | ValueError |
| 34 | 33 | 18 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O+ *+ I− J− K+ | ValueError |
| 35 | 34 | 19 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O+ *+ I− J− K− L− M+ | ValueError |
| 36 | 35 | 20 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O+ *+ I− J− K− L+ *− | None, 0, 100p |
| 37 | 35 | 21 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O+ *+ I− J− K− L− M− N+ *− | None, 0, 100p |
| 38 | 37 | 22 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O+ *+ I− J− K− L− M− N− O+ *− | None, 0, 100p |
| 39 | 38 | 23 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O+ *+ I− J− K− L− M− N− O− P+ *− | B, 2, 0p |
| 40 | 31 | 15 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O− P+ *− | A, 1, 40p |
| 41 | 40 | 17 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O− P+ *+ I+ | ValueError |
| 42 | 41 | 18 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O− P+ *+ I− J+ | ValueError |
| 43 | 42 | 19 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O− P+ *+ I− J− K+ | ValueError |
| 44 | 43 | 20 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O− P+ *+ I− J− K− L− M+ | ValueError |
| 45 | 44 | 21 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O− P+ *+ I− J− K− L+ *− | A, 1, 40p |
| 46 | 44 | 22 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O− P+ *+ I− J− K− L− M− N+ *− | A, 1, 40p |
| 47 | 46 | 23 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O− P+ *+ I− J− K− L− M− N− O+ *− | A, 1, 40p |
| 48 | 47 | 24 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O− P+ *+ I− J− K− L− M− N− O− P− *− | A, 1, 40p |
| 49 | 48 | 25 | A− B− C− D− E− F− G− *+ I− J− K− L− M− N− O− P+ *+ I− J− K− L− M− N− O− P+ *− | B, 2, 0p |
