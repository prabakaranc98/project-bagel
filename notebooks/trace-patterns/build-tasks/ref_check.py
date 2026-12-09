"""Compare no-layer agents' fee totals with the layer's definition on the local DABstep database (read-only)."""
import sys
import duckdb
sys.dont_write_bytecode = True
root = sys.argv[1]
sys.path.insert(0, root + "/src")
from brainharness.brain.semantic import load_model, view_statements
con = duckdb.connect(root + "/data/dabstep/dabstep.duckdb", read_only=True)
for s in view_statements(load_model(root + "/brains/dabstep/semantic_model.yaml")):
    con.execute(s)
q = """
with per as (select psp_reference, merchant, month, count(*) n, sum(fee) s, avg(fee) a,
                    arg_min(fee, fee_id) lo, arg_max(fee, fee_id) hi, min(fee) mn, max(fee) mx
             from payment_fees group by 1,2,3)
select merchant, month, sum(s) ref_sum, sum(a) avg_per_payment, sum(lo) lowest_id, sum(hi) highest_id, sum(mn) cheapest, sum(mx) dearest,
       count(*) priced_payments, sum(n) rule_rows
from per where merchant in ('Belles_cookbook_store','Crossfit_Hanna','Rafa_AI') and month in (1,2,12) group by 1,2 order by 1,2"""
for r in con.execute(q).fetchall():
    print(r)
print("payments", con.execute("select count(*) from payments").fetchone(),
      "priced", con.execute("select count(distinct psp_reference) from payment_fees").fetchone())
