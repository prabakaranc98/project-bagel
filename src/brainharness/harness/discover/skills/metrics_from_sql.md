# Metrics: read them from the project's SQL

1. Read the model files that build the tables in your slice. Find each aggregate the project computes: counts, sums, rates, firsts and lasts.
2. Write a metric only when it can be computed from one dataset: `name`, `sql` (one aggregate expression over the dataset's columns) and a description that says what it counts and over which rows.
3. A definition that depends on a filter must state the filter: "first admin response: the earliest part written by an admin, not by a bot". Put such a definition in a note, with the query that applies it.
4. Never invent a business definition the files and data do not support. If two readings are possible, write both in the note and say which the project's SQL uses.
