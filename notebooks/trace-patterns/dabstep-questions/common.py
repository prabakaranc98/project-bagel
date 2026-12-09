import json, os, re, collections
R=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "runs")
FOLDERS=[("dabstep-dev-v1","records.rejudged.jsonl"),("dabstep-dev-layer-v1","records.jsonl"),("dabstep-dev-layer-v2","records.jsonl"),("dabstep-dev-models-v3","records.jsonl")]
BAD=re.compile(r'test|heldout|learn|harbor')
def load(folder,fname):
    assert not BAD.search(folder)
    out={}
    for line in open(os.path.join(R,folder,fname)):
        r=json.loads(line)
        out[(r['setting']['name'], r['task']['id'])]=r
    return out
def trace(folder, r):
    p=os.path.join(R,folder,r['trace_path'])
    if not os.path.exists(p): return None
    return [json.loads(l) for l in open(p)]
