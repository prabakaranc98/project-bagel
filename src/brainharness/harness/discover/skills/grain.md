# Grain: what one row stands for

1. Find the columns that together are unique and never null: `select count(*), count(distinct (a, b)) from t`.
2. Name the grain in words: "one row per order line", "one row per driver per race".
3. Check whether a join to another table keeps or multiplies rows. Compare `count(*)` before and after the join. A join that multiplies rows is fan-out: sums over it count things twice.
4. Write the grain into the dataset's description. Add a note for every join that fans out, naming the key to aggregate on first.

Evidence: the query that shows the columns are unique, or that a join multiplies rows.
