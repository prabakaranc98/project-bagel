from analyze import *
exec(open('q2b.py').read().split('for f in')[0])
runs=all_runs()
def get(f,s): return {t:(r,i) for (ff,ss,t),(r,i) in runs.items() if ff==f and ss==s}
v2=get('dabstep-dev-layer-v2','read/gpt-6-luna')
T=[t for t,(r,i) in v2.items() if touched(i,r,'dabstep-dev-layer-v2')]
U=[t for t,(r,i) in v2.items() if not touched(i,r,'dabstep-dev-layer-v2')]
for name,(f,s) in {'none v0':('dabstep-dev-v1','none/gpt-6-luna'),'read v0':('dabstep-dev-v1','read/gpt-6-luna'),'read v1':('dabstep-dev-layer-v1','read/gpt-6-luna'),'read v2':('dabstep-dev-layer-v2','read/gpt-6-luna'),'compiled v2':('dabstep-dev-layer-v2','compiled/gpt-6-luna')}.items():
    D=get(f,s)
    print(name,'on the',len(T),'questions where v2-read used fee datasets: right',sum(D[t][0]['verdict']['passed'] for t in T),
          '| sql mean',round(st.mean(D[t][1]['n_sql'] for t in T),1), '| model calls mean',round(st.mean(D[t][0]['cost']['model_calls'] for t in T),1),
          '|| other',len(U),'right',sum(D[t][0]['verdict']['passed'] for t in U))
print(sorted(T))
