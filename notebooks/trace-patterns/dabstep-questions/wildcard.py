from analyze import *
COLS=['account_type','aci','merchant_category_code']
def nullonly(q):
    n=norm(q); bad=False
    for c in COLS:
        if re.search(r'\b'+c+r'\s+is\s+null',n):
            empty=re.search(r'(len|length|array_length|cardinality|list_count|array_size|list_length)\s*\(\s*[\w\.]*'+c+r'\s*\)|'+c+r'\s*(=|<>|!=)\s*\[\s*\]|\[\s*\]\s*=\s*[\w\.]*'+c+r'|coalesce\s*\(\s*[\w\.]*'+c,n)
            if not empty: bad=True
    return bad
runs=all_runs()
g=collections.defaultdict(lambda:[0,0,0,0])
for (f,s,t),(r,i) in runs.items():
    k=(f[13:],s)
    nq=sum(nullonly(q) for q in i['sqls'])
    g[k][0]+=1; g[k][1]+= nq>0; g[k][2]+= (nq>0 and not r['verdict']['passed']); g[k][3]+=nq
for k,v in sorted(g.items()): print(k,'runs',v[0],'runs with NULL-only wildcard test',v[1],'of which wrong',v[2],'queries',v[3])
print()
for t in ['dabstep-1475','dabstep-dev-1464']:
    for (f,s,tt),(r,i) in sorted(runs.items()):
        if tt==t: print(t,f[13:],s,r['verdict']['passed'],'desc' if i['n_desc'] else 'NO-desc', 'nullonly' if any(nullonly(q) for q in i['sqls']) else '')
