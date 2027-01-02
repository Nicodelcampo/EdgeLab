"""Uso: rotar.py <temporal>, después de modulos.py. Rota cuentas con cada vez más módulos, con el mínimo del día minuto a minuto. Sólo DESC."""
# K68: excluye — sólo operaciones que abren y cierran en la misma sesión; el resultado sale de los precios del módulo.
import sys,itertools,numpy as np,pandas as pd; S=sys.argv[1]; sys.path.insert(0,"docs/research/canon_props_intradia_20261225")
from rotacion import *
from edgelab.holdout import a5_bloque
from edgelab.costos import friccion_rt_puntos
cal=[x for x in (int(d.strftime("%Y%m%d")) for d in pd.bdate_range("2019-06-03","2026-09-30")) if a5_bloque(x)=="DESC"]; ix=pd.Index(cal); n=len(cal); fr=friccion_rt_puntos("MNQ"); X={}
for k in "R T Z V A20 O N E F W S P C".split():
    d=pd.read_pickle(f"{S}/mod/{k}.pkl"); f=lambda c:(pd.to_datetime(d[c],unit="ns",utc=True).dt.tz_convert("America/Chicago")+pd.Timedelta("7h")).dt.strftime("%Y%m%d").astype(int)
    d["f"]=f("entry_time_utc"); d=d[(d.f==f("exit_time_utc"))&d.f.isin(ix)]; noche=0
    X[k]=d
REF=float(X["W"].exit_price.iloc[-1]); out={}
for k,d in X.items():
    e=REF/d.entry_price; pv=(d.pnl_usd/d.pnl_pts/d.qty).replace([np.inf,-np.inf],np.nan).median(); p=(d.pnl_pts*e-fr)*2; mae=(d.mae_usd.abs()/d.qty/pv*e+fr)*2; lo=-np.maximum(mae,np.maximum(-p,0))
    g=lambda v:v.groupby(d.f).sum().reindex(ix,fill_value=0.).to_numpy(); out[k]=(g(p),g(lo)); q=out[k][0]; print(f"{k:4s} ops/mes {len(d)/n*21:5.1f} neto USD/op {p.mean():7.2f} Sharpe {q.mean()/q.std()*252**.5:5.2f} peor día {q.min():6.0f}")
N,H=1200,504; J=indices(N,H,n,11); PLANES["c50"]=lflex(3000,2000,1200,150,2000,97.6,cons_e=.5,dmin=2); PLANES["c150"]=PLANES["Lucid Flex 150K"]
CJ={"T+R+Z":["TRZ"],"R+Z":["RZ"],"T+R+Z+V":[["T","R","Z","V"]],"T+R+Z+V+A20":[["T","R","Z","V","A20"]],"+N":[["T","R","Z","V","A20","N"]],"los que ganan (sin O)":[["T","R","Z","V","A20","N","E","F","W","S","P","C"]],"2 cuentas: T+R+Z | V+A20+N":["TRZ",["V","A20","N"]],"2 cuentas iguales T+R+Z":["TRZ","TRZ"]}
from edgelab.sdk import senales as Q
M=Q.cargar("NQ"); pos=pd.Index(M.ses).get_indexer(cal); W=M.H.shape[1]; hi=np.where((pos>=0)[:,None],M.H[pos],np.nan).astype("f4"); lw=np.where((pos>=0)[:,None],M.L[pos],np.nan).astype("f4"); ab=(pd.to_datetime(pd.Series(cal).astype(str))-pd.Timedelta("6h")).dt.tz_localize("America/New_York").astype("datetime64[ns, America/New_York]").astype("int64").to_numpy(); CAM={}
for k,d in X.items():
    A=np.zeros((n,W),"f4")
    for r in d.itertuples():
        i=ix.get_loc(r.f); e=REF/r.entry_price; j0=min(max(int((r.entry_time_utc-ab[i])//60_000_000_000) if not hasattr(r.entry_time_utc,"value") else int((r.entry_time_utc.value-ab[i])//60_000_000_000),0),W-1); j1=min(max(int(((r.exit_time_utc.value if hasattr(r.exit_time_utc,"value") else r.exit_time_utc)-ab[i])//60_000_000_000),j0+1),W); g=r.side
        z=((lw if g>0 else hi)[i,j0:j1]-r.entry_price)*g; z=np.maximum(np.nan_to_num(z),-abs(r.mae_usd)/r.qty/20 if abs(r.mae_usd)>0 else min(r.pnl_pts,0)); A[i,j0:j1]+=(z*e-fr)*2; A[i,j1:]+=(r.pnl_pts*e-fr)*2
    assert np.allclose(A[:,-1],out[k][0],atol=1) or print("difiere",k); CAM[k]=A
print("valor de mae_usd/pts:",round(float((X["T"].pnl_usd/X["T"].pnl_pts/X["T"].qty).median()),2))
def ser(ks,f,peor):
    p=sum(out[k][0] for k in ks); C=sum(CAM[k] for k in ks); a=p!=0; m=p.sum()/a.sum()*(1-f); p2=np.where(a,p-m,0); lo=C.min(1); return p2,np.minimum(np.where(a,lo-m,0),np.minimum(p2,0))
print(f"\n{'cartera':28s} plan  min  ops/mes Sharpe | "+" | ".join(f"{v}: neto12 mediana pierde quem cobran gastado" for v in("medida","mitad","cero")))
for nom,ks in CJ.items():
    if nom=="los que ganan (sin O)": ks=[[k for k in ks[0] if out[k][0].sum()>0]]; print("   incluye",ks[0])
    for plan,peor in (("c50",1),("c150",1)):
        if plan=="c150" and len(ks)>1: continue
        L=[]; al=[x for k in ks for x in k]; tot=sum(out[x][0] for x in set(al)); o=sum(len(X[x]) for x in al)/n*21
        for f in(1.,.5,0.):
            s=[ser(k,f,peor) for k in ks]; K=len(ks); u=np.ones(K); b=500.*K*(2.6 if plan=="c150" else 1)
            R=rotar(J,np.stack([a[0] for a in s]),np.stack([a[1] for a in s]),np.stack([PLANES[plan]]*K),np.arange(K),u,u,b,1.,1,10,10,0,1e18,0,0.,0.,0.,-1,10,0); x=R[:,0]
            L.append(f"{x.mean():7.0f} {np.median(x):6.0f} {(x<0).mean():.2f} {R[:,4].mean():5.1f} {R[:,9].mean():4.1f} {R[:,10].mean():6.0f}")
        print(f"{nom:28s} {plan:4s} {'peor' if peor else 'cierre'} {o:6.0f} {tot.mean()/tot.std()*252**.5:5.2f} | "+" | ".join(L),flush=True)
