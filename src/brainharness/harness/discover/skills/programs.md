# Programs: learn by scripting, not by probing

Write a program with `python` when a question covers many tables, columns or groups. One program replaces dozens of single queries.

1. Open the database read-only: `con = duckdb.connect('/data/db.duckdb', read_only=True)`. The dbt project is in /project.
2. Profile in one pass: for every table, its rows, and for each column its type, nulls, distinct values, min and max. Print a compact table.
3. Test a hypothesis across every group at once, and count the exceptions. For example, a measure is cumulative when it never decreases within each group, ordered by time.
4. Keep useful programs in /work with a clear `name`, and run them again after a change. Read a program's output before you trust it.
5. Turn what a program shows into parts. Each note's evidence is one SELECT that shows the rule; the program is how you found it.

Never write to the database. Print less than 8,000 characters.
