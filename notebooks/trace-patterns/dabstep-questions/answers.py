from common import *
import sys
tasks=sys.argv[1].split(',')
for f,fn in FOLDERS:
    for (s,t),r in sorted(load(f,fn).items()):
        if t in tasks:
            a=str(r['verdict']['details'].get('answer'))
            print(t, f[13:], s, r['verdict']['passed'], r['verdict']['details'].get('answer_source'), a[:120])
