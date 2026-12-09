from analyze import *
runs=all_runs()
import pickle
groups=collections.defaultdict(list)
for (f,s,t),(r,i) in runs.items(): groups[(f,s)].append((t,r,i))
def med(x): return st.median(x) if x else float('nan')
print("cond | n | pass | sql med/mean | explore% (schema/distinct/sample) | lookup% | agg% | before-first-agg med/mean (no agg) | exact rep | near rep | err (rate) | sem_desc | sem_query | stopped | model_calls med | usd mean")
for (f,s),L in sorted(groups.items()):
    n=len(L); p=sum(r['verdict']['passed'] for t,r,i in L)
    ns=[i['n_sql'] for t,r,i in L]; tot=sum(ns)
    cc=collections.Counter(c for t,r,i in L for c in i['cls'])
    expl=cc['schema']+cc['distinct']+cc['sample']
    fa=[i['first_agg'] for t,r,i in L if i['first_agg'] is not None]; noagg=sum(1 for t,r,i in L if i['first_agg'] is None)
    ex=sum(i['exact'] for t,r,i in L); nr=sum(i['near'] for t,r,i in L)
    er=sum(len(i['errs']) for t,r,i in L)
    sd=sum(i['n_desc'] for t,r,i in L); sq=sum(i['n_squery'] for t,r,i in L)
    stp=sum(1 for t,r,i in L if i['stopped'])
    mc=[r['cost']['model_calls'] for t,r,i in L]; usd=[r['cost']['usd'] for t,r,i in L]
    print(f"{f[7:]}:{s} | {n} | {p} | {med(ns)}/{tot/n:.1f} | {100*expl/tot:.0f}% ({cc['schema']}/{cc['distinct']}/{cc['sample']}) | {100*cc['lookup']/tot:.0f}% | {100*cc['aggregate']/tot:.0f}% | {med(fa)}/{st.mean(fa):.2f} ({noagg}) | {ex} | {nr} | {er} ({100*er/tot:.1f}%) | {sd} | {sq} | {stp} | {med(mc)} | {st.mean(usd):.4f}")
print()
for (f,s),L in sorted(groups.items()):
    ec=collections.Counter(e for t,r,i in L for e in i['errs'])
    print(f"{f[7:]}:{s}", dict(ec.most_common()))
