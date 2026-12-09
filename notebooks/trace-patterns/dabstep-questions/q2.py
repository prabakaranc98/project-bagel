from analyze import *
runs=all_runs()
groups=collections.defaultdict(list)
for (f,s,t),(r,i) in runs.items(): groups[(f,s)].append((t,r,i))
for (f,s),L in sorted(groups.items()):
    if s.startswith('none'): continue
    n=len(L)
    used=sum(1 for t,r,i in L if i['n_desc']>0)
    dc=collections.Counter(); mc=collections.Counter(); fc=collections.Counter(); args=collections.Counter()
    for t,r,i in L:
        ds=set(); ms=set(); fs=set()
        for d in i['describes']:
            ds|=set(d.get('datasets') or []); ms|=set(d.get('metrics') or []); fs|=set(d.get('fields') or [])
            if not (d.get('datasets') or d.get('metrics') or d.get('fields')): args['empty']+=1
            if d.get('unknown'): args['unknown:'+','.join(d['unknown'])]+=1
        dc.update(ds); mc.update(ms); fc.update(f_.split('.')[0]+'.*' for f_ in fs)
    lay=collections.Counter(); 
    for t,r,i in L: lay.update(i['layer_ds'])
    print(f"== {f[7:]} {s}: runs with describe {used}/{n}; describe calls {sum(i['n_desc'] for t,r,i in L)}; ")
    print("   datasets read (runs):",dict(dc.most_common()))
    print("   metrics read (runs):",dict(mc.most_common(12)))
    print("   field reads by dataset (runs):",dict(fc.most_common(8)), dict(args))
    print("   raw SQL touching layer datasets (runs):",dict(lay.most_common()))
