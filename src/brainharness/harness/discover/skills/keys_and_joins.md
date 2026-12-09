# Keys and joins when names are shared

dbt projects repeat a column name through staging, intermediate and mart models, so a name alone does not say which table owns a key.

1. The owner of a key is the table whose grain it is: one row per value, with the name of the thing in the table's name.
2. For each pair that might join, check the share of child values found in the parent: `count(*) filter (where p.k is not null) / count(*)`.
3. Compare types first. A key kept as text in one table and as an integer in another needs a cast, and the note must say so.
4. Write a note on the join: which column joins, its direction (many to one), and what to do with rows that have no match.

Evidence: the match query.
