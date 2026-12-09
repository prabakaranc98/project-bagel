from common import *
import sys
f=sys.argv[1]; setting=sys.argv[2]; tasks=sys.argv[3].split(','); W=int(sys.argv[4]) if len(sys.argv)>4 else 600
fn='records.rejudged.jsonl' if f=='dabstep-dev-v1' else 'records.jsonl'
recs=load(f,fn)
for t in tasks:
    r=recs[(setting,t)]
    print("#####",t,r['task']['tags']['level'],"passed",r['verdict']['passed'],"answer",r['verdict']['details'].get('answer'), r['verdict']['details'].get('answer_source'))
    print("Q:",r['task']['statement'][:700])
    for s in trace(f,r):
        k=s['kind']
        if k=='model':
            if s.get('text'): print("  M:",s['text'][:W].replace('\n',' / '))
        elif k=='tool':
            a=s['args'].get('query') if s['name']=='sql' else json.dumps(s['args'])
            print("  T[%s]%s:"%(s['name'],'' if s['ok'] else ' ERR'),' '.join(str(a).split())[:W])
            print("     ->",(s.get('result') or s.get('error') or '')[:W//2].replace('\n',' / '))
        elif k=='node' and s.get('event')=='end':
            print("  END stopped=",s.get('stopped'),"final:",(s.get('final') or '')[:W].replace('\n',' / '))
