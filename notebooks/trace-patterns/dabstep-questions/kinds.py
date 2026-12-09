from common import *
kc=collections.Counter(); bc=collections.Counter(); tc=collections.Counter(); keys=collections.defaultdict(set)
for f,fn in FOLDERS:
    recs=load(f,fn)
    miss=0
    for k,r in recs.items():
        tr=trace(f,r)
        if tr is None: miss+=1; continue
        for s in tr:
            kc[(f,s['kind'])]+=1
            keys[(s['kind'],s.get('name') if s['kind'] in('tool','brain','note') else '')]|=set(s.keys())
            if s['kind']=='brain': bc[(f,s.get('action'))]+=1
            if s['kind']=='tool': tc[(f,s.get('name'))]+=1
    print(f,"missing traces",miss)
for k,v in sorted(kc.items()): print(k,v)
for k,v in sorted(bc.items(),key=str): print(k,v)
for k,v in sorted(tc.items(),key=str): print(k,v)
for k,v in keys.items(): print(k, sorted(v))
