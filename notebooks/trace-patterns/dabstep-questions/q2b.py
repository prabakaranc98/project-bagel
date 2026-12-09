from analyze import *
runs=all_runs()
FEE=re.compile(r'\bfee',re.I)
LDS=['payment_fees','fee_candidates','payment_context']
def touched(i, r, f):
    # raw SQL layer_datasets, regex on SQL text, semantic_query datasets
    s=set(i['layer_ds'])
    for q in i['sqls']:
        for d in LDS:
            if re.search(r'\b'+d+r'\b',q,re.I): s.add(d)
    for st in trace(f,r):
        if st['kind']=='brain' and st.get('action')=='query':
            s|=set(st.get('datasets') or [])
    return s & set(LDS)
for f in ['dabstep-dev-layer-v2','dabstep-dev-models-v3']:
    for s in sorted({k[1] for k in runs if k[0]==f}):
        if s.startswith('none'): continue
        L=[(t,r,i) for (ff,ss,t),(r,i) in runs.items() if ff==f and ss==s]
        feeL=[(t,r,i) for t,r,i in L if FEE.search(r['task']['statement'].split('How to write')[0])]
        rows=[(t,r['verdict']['passed'],touched(i,r,f)) for t,r,i in feeL]
        used=[p for t,p,u in rows if u]; not_used=[p for t,p,u in rows if not u]
        pf=[p for t,p,u in rows if 'payment_fees' in u]
        c=collections.Counter(d for t,p,u in rows for d in u)
        print(f[7:],s,"fee questions",len(rows),"| touched any fee dataset",len(used),"right",sum(used),"| not touched",len(not_used),"right",sum(not_used),"| per dataset",dict(c), "| payment_fees right",sum(pf),"/",len(pf))
        print("   not touched, wrong:",[t for t,p,u in rows if not u and not p], " touched, wrong:",[t for t,p,u in rows if u and not p])
        print("   not touched:",[t for t,p,u in rows if not u])
        # sem query count
        print("   semantic_query calls:",sum(i['n_squery'] for t,r,i in L),"runs",sum(1 for t,r,i in L if i['n_squery']))
