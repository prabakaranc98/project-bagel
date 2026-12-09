from analyze import *
runs=all_runs()
def get(f,s): return {t:(r,i) for (ff,ss,t),(r,i) in runs.items() if ff==f and ss==s}
LUNA={'none':get('dabstep-dev-v1','none/gpt-6-luna'),'read':get('dabstep-dev-layer-v2','read/gpt-6-luna')}
models=sorted({s.split('/',1)[1] for (f,s,t) in runs if f=='dabstep-dev-models-v3'})
def summ(D,T):
    L=[D[t] for t in T]
    ns=[i['n_sql'] for r,i in L]; tot=sum(ns) or 1
    cc=collections.Counter(c for r,i in L for c in i['cls'])
    fa=[i['first_agg'] for r,i in L if i['first_agg'] is not None]
    return dict(n=len(L), right=sum(r['verdict']['passed'] for r,i in L), sql_med=st.median(ns), sql_mean=round(st.mean(ns),1),
        explore=round(100*(cc['schema']+cc['distinct']+cc['sample'])/tot), first_agg=round(st.mean(fa),2) if fa else None,
        near=sum(i['near'] for r,i in L), err=sum(len(i['errs']) for r,i in L), err_rate=round(100*sum(len(i['errs']) for r,i in L)/tot,1),
        stopped=sum(1 for r,i in L if i['stopped']), mc_med=st.median([r['cost']['model_calls'] for r,i in L]),
        tok_in_med=int(st.median([r['cost']['tokens_in'] for r,i in L])), desc=sum(1 for r,i in L if i['n_desc']))
for m in models:
    for cond in ['none','read']:
        S=get('dabstep-dev-models-v3',f'{cond}/{m}')
        if not S: continue
        T=sorted(set(S)&set(LUNA[cond]))
        a=summ(S,T); b=summ(LUNA[cond],T)
        both=sum(1 for t in T if S[t][0]['verdict']['passed'] and LUNA[cond][t][0]['verdict']['passed'])
        only_s=[t for t in T if S[t][0]['verdict']['passed'] and not LUNA[cond][t][0]['verdict']['passed']]
        only_l=[t for t in T if not S[t][0]['verdict']['passed'] and LUNA[cond][t][0]['verdict']['passed']]
        print(f"== {cond} {m} vs gpt-6-luna ({'v1 none' if cond=='none' else 'v2 read'}) on {len(T)} questions")
        print("  small:",a); print("  luna: ",b)
        print("  both right",both,"| only small right",only_s,"| only luna right",only_l)
        if cond=='read':
            stops=[(t,S[t][1]['stopped']) for t in T if S[t][1]['stopped']]
            print("  small stopped:",stops)
