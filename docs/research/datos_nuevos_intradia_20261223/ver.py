import pandas as pd,numpy as np,sys; from ideas import ID,tt,junta,AQ
A={**pd.read_pickle(AQ+'/acu_0.pkl'),**pd.read_pickle(AQ+'/acu_1.pkl')}; R=[]; Y={}
def T(d,f=None):
    if d is None: return np.nan
    y=(d.g-d.c) if f is None else d.g; return tt(y.groupby(d.s).sum())
for q in ID:
    for v,p in enumerate(q['ps']):
        ms=[m for m in q['mk'] if (q['n'],v,m) in A]
        for g in ['*']+ms:
            u=ms if g=='*' else [g]; 
            if g=='*' and len(ms)<2: continue
            d=junta([A[(q['n'],v,m)][0] for m in u])
            if d is None or len(d)<60: continue
            pl=[T(junta([A[(q['n'],v,m)][k] for m in u]),1) for k in range(1,17)]; a=d.s//10000; R.append((q['fam'],q['n'],v,g,q['nombre'][:60],str(p),len(d),d.s.nunique(),d.g.mean(),d.c.mean(),(d.g-d.c).mean(),T(d),T(d,1),(T(d,1)-np.nanmean(pl))/np.nanstd(pl),T(d[a<=2020]),T(d[a>=2021]))); Y[(q['n'],v,g)]=(d.g-d.c).groupby(d.s).sum()
r=pd.DataFrame(R,columns='fam n v mk nombre var ops dias bruto costo neto t tb zpl t_a20 t_21'.split()); r.to_pickle(AQ+'/res.pkl'); pd.to_pickle(Y,AQ+'/dia.pkl'); pd.set_option('display.width',260)
c=r[r.mk=='*']; m=r[r.mk!='*']; print('ideas',len(ID),'variantes',sum(len(q['ps']) for q in ID),'celdas',len(m),'| canastas bruto z>2:',(c.zpl>2).sum(),'de',len(c),'| celdas z>2:',(m.zpl>2).sum(),'esperable',round(.023*len(m)),'| neto t>2',(m.t>2).sum())
f=['n','v','mk','nombre','var','ops','bruto','costo','neto','t','tb','zpl','t_a20','t_21']; print(c.sort_values('t',ascending=False)[f].head(22).round(3).to_string(index=False)); print(m.sort_values('t',ascending=False)[f].head(35).round(3).to_string(index=False))
