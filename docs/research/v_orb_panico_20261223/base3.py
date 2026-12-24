"""Medidas comunes para iterar V, ORB y PANICO. Epocas: vieja (2008-2017), taller y examen (2018 en adelante)."""
import sys; sys.path[:0]=['E:/EdgeLab-turnos/flujo_20261222/transfer']
import pan5; from pan5 import *
AP.update({'D_DEUIDXEUR':'0300','D_FRAIDXEUR':'0300','D_GBRIDXGBP':'0300'})
EU=['D_DEUIDXEUR','D_FRAIDXEUR','D_GBRIDXGBP']; ROT=(47,109,151,211,307,401); C=lambda v:np.asarray(v)[:,None]
def pc(x,n=250,mn=60):  # percentil contra las n sesiones previas
    return pd.Series(np.asarray(x,float)).rolling(n,min_periods=mn).rank(pct=True).to_numpy()
def rth(z): return pd.Series(z.H[:,-1]-z.L[:,-1])
MINI={}
def cmini(m):
    from edgelab import costos
    if m not in MINI:
        try: MINI[m]=costos.friccion_rt_puntos(m,'base')
        except Exception: MINI[m]=np.nan
    return MINI[m]
def fila(o,plac=None,mini=False):
    if not len(o): return {}
    c=o.c if not mini else np.concatenate([np.full(len(q),1.)*cmini(m)/PN(m).at[q.d.to_numpy(int)] for m,q in o.groupby('m',sort=False)])
    n=o.g-c; y=o.ses//10000; f=lambda k:(round(float(n[k].mean()),3) if k.sum()>20 else np.nan); pn=dia(o.ses,n); a=pn.reindex(np.unique(np.concatenate([PN(m).X.ses[PN(m).ok] for m in o.m.unique()]))).fillna(0); sh=lambda v:v.mean()/v.std()*252**.5 if v.std()>0 else np.nan
    r=dict(ops_mes=round(len(o)/len(np.unique(a.index//100)),1),bruto=round(o.g.mean(),3),neto=round(n.mean(),3),t=round(tt(pn),2),sh=round(sh(a),2),sh18=round(sh(a[a.index>=20180101]),2),vieja=f(y<2018),taller=f((y>=2018)&~o.ex),examen=f((y>=2018)&o.ex),y23=f(y>=2023))
    pm=pn.groupby(pn.index//100).sum(); r['mes_pos']=round((pm>0).mean(),2)
    if o.m.nunique()>1: r['mercados']=' '.join(f"{m[2:5] if m[0]=='D' else m}{v:+.3f}" for m,v in n.groupby(o.m).mean().items())
    if plac is not None and len(plac): p=[q.g.mean() for q in plac if len(q)]; r['exceso']=round(o.g.mean()-np.mean(p),3); r['z']=round((o.g.mean()-np.mean(p))/(np.std(p)+o.g.std()/len(o)**.5*.7),1)
    return r
def tabla(R): pd.set_option('display.width',300); pd.set_option('display.max_colwidth',70); print(pd.DataFrame(R).T.to_string())
