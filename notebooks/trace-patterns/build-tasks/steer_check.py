"""Re-run the no-layer scheme-steering agent's visible matching conditions (trace step 6) on the local DB, read-only."""
import sys, duckdb
root = sys.argv[1]
con = duckdb.connect(root + "/data/dabstep/dabstep.duckdb", read_only=True)
print("fees MCC null / empty / total:", con.execute("select count(*) filter (where merchant_category_code is null), count(*) filter (where len(merchant_category_code)=0), count(*) from fees").fetchone())
print("fees account_type null / empty:", con.execute("select count(*) filter (where account_type is null), count(*) filter (where len(account_type)=0) from fees").fetchone())
print("fees aci null / empty:", con.execute("select count(*) filter (where aci is null), count(*) filter (where len(aci)=0) from fees").fetchone())
base = """
WITH p AS (
SELECT p.*, m.account_type,m.capture_delay,m.merchant_category_code,
 date_part('month', date '2023-01-01' + (p.day_of_year-1)*interval '1 day')::int AS mo,
 sum(p.eur_amount) over(partition by p.merchant,date_part('month', date '2023-01-01' + (p.day_of_year-1)*interval '1 day')) vol,
 sum(case when p.has_fraudulent_dispute then p.eur_amount else 0 end) over(partition by p.merchant,date_part('month', date '2023-01-01' + (p.day_of_year-1)*interval '1 day')) fraud
FROM payments p join merchants m using(merchant))
SELECT sum(f.fixed_amount + f.rate*p.eur_amount/10000.0), count(*) FROM p JOIN fees f ON f.card_scheme=p.card_scheme
AND (len(f.account_type)=0 OR list_contains(f.account_type,p.account_type))
AND (f.capture_delay is null OR f.capture_delay=p.capture_delay)
AND (MCC_COND)
AND (f.is_credit is null OR f.is_credit=p.is_credit)
AND (len(f.aci)=0 OR list_contains(f.aci,p.aci))
AND (f.intracountry is null OR f.intracountry=(p.issuing_country=p.acquirer_country))
AND (f.monthly_volume is null OR (f.monthly_volume='<100k' AND p.vol<100000) OR (f.monthly_volume='100k-1m' AND p.vol>=100000 AND p.vol<1000000) OR (f.monthly_volume='1m-5m' AND p.vol>=1000000 AND p.vol<=5000000) OR (f.monthly_volume='>5m' AND p.vol>5000000))
AND (f.monthly_fraud_level is null OR (f.monthly_fraud_level='<7.2%' AND p.fraud/p.vol<.072) OR (f.monthly_fraud_level='7.2%-7.7%' AND p.fraud/p.vol>=.072 AND p.fraud/p.vol<.077) OR (f.monthly_fraud_level='7.7%-8.3%' AND p.fraud/p.vol>=.077 AND p.fraud/p.vol<.083) OR (f.monthly_fraud_level='>8.3%' AND p.fraud/p.vol>.083))
WHERE p.merchant='Belles_cookbook_store' AND p.mo=1"""
print("agent's MCC test (is null):", con.execute(base.replace("MCC_COND", "f.merchant_category_code is null OR list_contains(f.merchant_category_code,p.merchant_category_code)")).fetchone())
print("empty list counts as any:  ", con.execute(base.replace("MCC_COND", "coalesce(len(f.merchant_category_code),0)=0 OR list_contains(f.merchant_category_code,p.merchant_category_code)")).fetchone())
print("capture_delay raw values:", con.execute("select distinct capture_delay from merchants").fetchall())
