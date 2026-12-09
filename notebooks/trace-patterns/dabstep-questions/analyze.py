from common import *
import difflib, statistics as st, sys
AGG=re.compile(r'\b(count|sum|avg|mean|min|max|string_agg|list|array_agg|median|quantile\w*|stddev\w*|bool_or|bool_and|arg_max|arg_min|argmax|argmin|group_concat|histogram|mode)\s*\(|\bgroup\s+by\b', re.I)
SCHEMA=re.compile(r'^\s*(describe|show|pragma|summarize)\b|information_schema|duckdb_(columns|tables|views|functions)|sqlite_master', re.I)
def norm(q):
    q=q.strip().rstrip(';').lower()
    q=re.sub(r'\bmain\.','',q)
    return ' '.join(q.split())
def classify(q):
    n=norm(q)
    if SCHEMA.search(n): return 'schema'
    agg=bool(AGG.search(n))
    if re.match(r'^\s*select\s+distinct\b',n) and not agg: return 'distinct'
    if not agg and re.search(r'\blimit\s+\d+\s*$',n): return 'sample'
    if not agg and re.match(r'^select\s+\*\s+from\s+\w+\s*$',n): return 'sample'
    if agg: return 'aggregate'
    return 'lookup'
def errkind(e):
    e=e or ''
    if 'Parser Error' in e: return 'syntax'
    if 'is_intracountry' in e: return 'column not found (is_intracountry)'
    if re.search(r'does not have a column named|not found in FROM clause|Referenced column|Referenced table|was not found because',e): return 'column/table not found'
    if 'Ambiguous reference' in e: return 'ambiguous column'
    if re.search(r'Scalar Function with name|does not exist',e): return 'function does not exist'
    if re.search(r'No function matches|Conversion Error|Cannot compare values|Cannot extract|UNNEST\(\) can only',e): return 'type mismatch'
    if re.search(r'GROUP BY|aggregate|DISTINCT aggregate|cannot be nested|WHERE clause cannot',e): return 'grouping/aggregate misuse'
    return 'other'
LAYER_FEE={'payment_fees','fee_candidates','payment_context'}
def runinfo(f,r):
    tr=trace(f,r)
    sqls=[]; errs=[]; describes=[]; squery=[]; brain_raw=[]; stopped=None; final=None; answer=None
    for s in tr:
        if s['kind']=='tool':
            if s['name']=='sql':
                q=s['args'].get('query','')
                sqls.append(q)
                if not s['ok']: errs.append(errkind(s.get('error')))
            elif s['name']=='semantic_query': squery.append(s)
        elif s['kind']=='brain':
            if s['action']=='describe': describes.append(s)
            elif s['action']=='raw_sql': brain_raw.append(s)
            elif s['action'] in('query','refused'): pass
        elif s['kind']=='node' and s.get('event')=='end':
            stopped=s.get('stopped'); final=s.get('final'); answer=s.get('answer')
    cls=[classify(q) for q in sqls]
    first_agg=next((i for i,c in enumerate(cls) if c=='aggregate'),None)
    exact=near=0; seen=[]
    for q in sqls:
        n=norm(q)
        if n in seen: exact+=1
        elif any(difflib.SequenceMatcher(None,n,p).ratio()>=0.9 for p in seen): near+=1
        seen.append(n)
    layer_ds=set()
    for b in brain_raw: layer_ds|=set(b.get('layer_datasets') or [])
    for b in squery: pass
    return dict(n_sql=len(sqls), cls=cls, first_agg=first_agg, exact=exact, near=near, errs=errs, n_desc=len(describes), describes=describes,
                n_squery=len(squery), layer_ds=layer_ds, stopped=stopped, final=final, answer=answer, sqls=sqls)
def all_runs():
    out={}
    for f,fn in FOLDERS:
        for (s,t),r in load(f,fn).items():
            out[(f,s,t)]=(r,runinfo(f,r))
    return out
