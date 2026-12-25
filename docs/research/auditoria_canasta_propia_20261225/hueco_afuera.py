import sys,warnings; warnings.filterwarnings("ignore")
A="docs/research/pistas_datos_no_vistos_20261225"; sys.path.insert(0,A); sim=sys.argv[1]; sys.argv=["x",sys.argv[2]]
import numpy as np,pandas as pd
import indices as I
p=I.Externo(sim); a,b,co=p.opera(); i=np.arange(p.n); ini=p.ini.astype(int); C=p.Cf.astype(float); k=lambda m:(m-1080)%1440
prev=p.prev(C[:,I.c("16:00")-1]); o=p.O[i,k(ini)].astype(float)
for q in (1,2,3): o=np.where(np.isfinite(o),o,p.O[i,k(ini+q)])
h1=C[i,k(ini+59)]; e=p.O[i,k(ini+61)].astype(float); e=np.where(np.isfinite(e),e,p.O[i,k(ini+62)]); u=p.atr; gap=(o-prev)/u; mv=(h1-o)/u; R=[]
for s,r in ((.2,.1),(.3,.15)):
    l=np.where((abs(gap)>s)&(mv*np.sign(gap)<-r),np.sign(mv),0.); z=pd.DataFrame(dict(f=p.fe,l=l,g=l*(b-e)/u,c=co/u))[lambda d:(d.l!=0)].dropna(); z["sym"]=sim; z["v"]=s; R.append(z)
pd.concat(R).to_csv(f"{sys.argv[1]}/hr_{sim}.csv",index=False); print(sim,p.n)
