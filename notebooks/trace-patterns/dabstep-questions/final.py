from analyze import *
exec(open('repeats.py').read().split('runs=all_runs()')[0].split('from analyze import *')[1])
runs=all_runs()
groups=collections.defaultdict(list)
for (f,s,t),(r,i) in runs.items(): groups[(f,s)].append((t,r,i))
for (f,s),L in sorted(groups.items()):
    n=len(L); p=sum(r['verdict']['passed'] for t,r,i in L)
    ns=[i['n_sql'] for t,r,i in L]; tot=sum(ns)
    cc=collections.Counter(c for t,r,i in L for c in i['cls'])
    expl=cc['schema']+cc['distinct']+cc['sample']
    fa=[i['first_agg'] for t,r,i in L if i['first_agg'] is not None]
    rep=collections.Counter()
    for t,r,i in L:
        prev=[]; tr=trace(f,r); preverr=False
        for st_ in [x for x in tr if x['kind']=='tool' and x['name']=='sql']:
            nn=norm(st_['args'].get('query',''))
            if prev:
                if nn in prev or any(strip_page(nn)==strip_page(q) for q in prev) or any(shape(nn)==shape(q) for q in prev): rep['page/const']+=1
                elif preverr and difflib.SequenceMatcher(None,nn,prev[-1]).ratio()>=0.6: rep['fix']+=1
                elif any(difflib.SequenceMatcher(None,nn,q).ratio()>=0.9 for q in prev): rep['near']+=1
            preverr=not st_['ok']; prev.append(nn)
    er=sum(len(i['errs']) for t,r,i in L)
    ec=collections.Counter(e for t,r,i in L for e in i['errs'])
    stp=sum(1 for t,r,i in L if i['stopped'])
    print(f"{f[13:]:9} {s:42} n={n:2} right={p:2} sql med {st.median(ns):4} mean {tot/n:4.1f} | explore {100*expl/tot:3.0f}% agg {100*cc['aggregate']/tot:3.0f}% | pre-agg mean {st.mean(fa):.2f} med {st.median(fa)} noagg {n-len(fa)} | page/const {rep['page/const']} fix {rep['fix']} near {rep['near']} | err {er} ({100*er/tot:.1f}%) stopped {stp} | mc mean {st.mean(r['cost']['model_calls'] for t,r,i in L):.1f}")
    print("      errors:",dict(ec.most_common(4)))
