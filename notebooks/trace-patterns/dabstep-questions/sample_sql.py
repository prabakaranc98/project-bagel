from common import *
import random
random.seed(0)
qs=[]
errs=[]
for f,fn in FOLDERS:
    recs=load(f,fn)
    for k,r in recs.items():
        for s in trace(f,r):
            if s['kind']=='tool' and s['name']=='sql':
                qs.append((f,k[0],s['args'].get('query','')))
                if not s['ok']: errs.append((f,k[0],s.get('error','')[:200]))
for q in random.sample(qs,40): print(q[0][-8:],q[1],'|',' '.join(q[2].split())[:300])
print(len(qs), len(errs))
for e in random.sample(errs,min(40,len(errs))): print(e)
