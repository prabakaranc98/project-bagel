from analyze import *
def strip_page(n): return re.sub(r'\s+limit\s+\d+(\s+offset\s+\d+)?\s*$','',re.sub(r'\s+offset\s+\d+\s*$','',n))
def shape(n): return re.sub(r"'[^']*'",'?',re.sub(r'\b\d+(\.\d+)?\b','#',n))
runs=all_runs()
g=collections.defaultdict(collections.Counter)
for (f,s,t),(r,i) in runs.items():
    k=(f[13:],s)
    prev=[]; tr=trace(f,r)
    steps=[st for st in tr if st['kind']=='tool' and st['name']=='sql']
    preverr=False
    for st in steps:
        n=norm(st['args'].get('query',''))
        if prev:
            if n in prev: g[k]['exact']+=1
            elif any(strip_page(n)==strip_page(p) for p in prev): g[k]['paging']+=1
            elif any(shape(n)==shape(p) for p in prev): g[k]['same shape, new constants']+=1
            elif preverr and difflib.SequenceMatcher(None,n,prev[-1]).ratio()>=0.6: g[k]['fix after error']+=1
            elif any(difflib.SequenceMatcher(None,n,p).ratio()>=0.9 for p in prev): g[k]['near (>=0.9 similar)']+=1
        g[k]['queries']+=1
        preverr=not st['ok']
        prev.append(n)
for k,v in sorted(g.items()): print(k,dict(v))
print()
for (f,s,t),(r,i) in runs.items():
    if f!='dabstep-dev-layer-v2' or s!='read/gpt-6-luna': continue
    prev=[]; c=collections.Counter()
    for q in i['sqls']:
        n=norm(q)
        if prev and n not in prev and not any(strip_page(n)==strip_page(p) for p in prev) and any(shape(n)==shape(p) for p in prev): c['shape']+=1; ex=n[:250]
        if prev and any(strip_page(n)==strip_page(p) for p in prev): c['paging']+=1
        prev.append(n)
    if c: print(t,dict(c),i['n_sql'], ex if c['shape'] else '')
