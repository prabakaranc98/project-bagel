# Measures: additive, cumulative or a snapshot

A number column is one of three kinds.

- **Additive.** Summing rows gives a true total, like amounts per payment or points per race.
- **Cumulative.** Each row already holds a running total, like season standings after each race or a balance to date. Summing such rows counts the same thing many times. The total is the value on the last row of each group.
- **Snapshot.** A level at a moment, like stock on hand or a rank. It is never summed over time.

Test for cumulative: within a group (driver, season), ordered by time or sequence, the value never goes down and grows across the group. `select count(*) filter (where v < lag_v) ...` gives zero.

Write the kind of every measure that matters into a note on the field, with the test query as evidence.
