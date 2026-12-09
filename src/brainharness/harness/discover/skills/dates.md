# Dates: coverage, gaps and "today"

1. Find each table's date or timestamp columns, and their range: `min`, `max`, and the number of distinct days.
2. Count missing days in the range. A report that needs a row for every day must take its days from a date spine, not from the dates present in the data.
3. Note the time zone and type: DATE, TIMESTAMP, or a date kept as text. Note any column whose text needs a cast.
4. "Today" or "current" means the run date, `current_date`. Write ages and durations from a stated date, and name it.

Evidence: the query that shows the range and the gaps.
