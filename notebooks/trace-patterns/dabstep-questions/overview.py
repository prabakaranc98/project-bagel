import json, collections, sys, os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "runs")
def load(folder, fname):
    out={}
    for line in open(os.path.join(R,folder,fname)):
        r=json.loads(line)
        out[(r['setting']['name'], r['task']['id'])]=r  # keep last
    return out
for folder,fname in [("dabstep-dev-v1","records.rejudged.jsonl"),("dabstep-dev-layer-v1","records.jsonl"),("dabstep-dev-layer-v2","records.jsonl"),("dabstep-dev-models-v3","records.jsonl")]:
    recs=load(folder,fname)
    raw=sum(1 for _ in open(os.path.join(R,folder,fname)))
    print("==",folder,"raw lines",raw,"unique",len(recs))
    c=collections.Counter(); p=collections.Counter()
    for (s,t),r in recs.items():
        c[s]+=1; p[s]+=r['verdict']['passed']
    for s in sorted(c): print("  ",s,c[s],"passed",p[s])
    r=next(iter(recs.values()))
    print("  keys", list(r.keys()), list(r['verdict']['details'].keys()))
    print("  brain", r['setting'].get('brain'), r['setting'].get('brain_use'))
