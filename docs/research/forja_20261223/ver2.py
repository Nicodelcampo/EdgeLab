import json,glob,pandas as pd,numpy as np
D=pd.concat([pd.DataFrame(json.load(open(f))).assign(m=f[4:-5]) for f in glob.glob('cal_*.json')]); print(D.groupby(['m','n']).agg(bases=('fin','size'),fin=('fin','sum'),bien=('bien','sum'),seg=('seg','median')).to_string())
r=[]
for a in (0,1.2,1.5,1.8,2.1,2.4):
    for b in (0,1.8,2.2,2.6):
        x=D[(D.t1>=a)&(D.t2>=b)]; cs=1/4+1/4*(D.t1>=a).mean()+1/2*((D.t1>=a)&(D.t2>=b)).mean(); f=x[x.fin].groupby('n').size(); r.append(dict(t1=a,t2=b,trabajo=cs,p05=f.get('p05',0),p03=f.get('p03',0),nada=f.get('nada',0),por_trabajo=(f.get('p05',0)+f.get('p03',0))/cs))
R=pd.DataFrame(r); print(R.round(2).to_string())
for k in (-9,0,.5,1,1.5): f=D[D.fin&(D.padres>=k)].groupby('n').agg(n=('fin','size'),bien=('bien','mean'),examen=('ex','mean')); print('padres>=',k,f.round(3).T.to_dict())
