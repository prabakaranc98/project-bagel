# Ossie: what a complete layer holds, and how to check it

A valid layer is the floor. A useful one also has, wherever it applies:

- a description on every dataset (its grain) and on the fields that matter: keys, measures, dates, codes;
- a key on every dataset, and `unique_key` for alternate keys that joins point to;
- an aggregation hint on every measure with `field`: `sum` when rows add up, `none` for running totals and levels that must not be summed, `avg` for rates, `count_distinct` for ids;
- synonyms for terms people use that differ from the column name;
- joins with their cardinality; metrics for the numbers the project computes, each with a description;
- notes for rules that no field can say.

Check as you go:

- `compile` a metric with a dimension: the SQL goes through the layer's joins and runs on the data. A number that looks wrong is a wrong join or a wrong metric.
- `validate` runs Apache Ossie's own validator. Fix every warning, for example a join whose target columns are not a key.
