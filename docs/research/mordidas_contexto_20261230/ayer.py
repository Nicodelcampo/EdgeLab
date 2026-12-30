"""K68: ajusta — matrices de base.py, una sesión, un contrato. Lo único que asomó en cruces.py es ir contra lo que el mercado hizo ayer: ¿vale en los años sin ticks? Uso: ayer.py CARPETA_MATRICES. Sólo DESC.
RECORRIDO: máximo y mínimo sólo para el rango normal de las diez sesiones previas."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "momentum_con_motivo_20261226"))
import base as B, numpy as np, pandas as pd  # noqa: E402
L=[]
for s in ("NQ","ES","YM","RTY","GC","6E","6J","6B","ZB"):
    M=B.Mkt(s,Path(sys.argv[1])); c=pd.DataFrame(M.C[:,:1375]).ffill(axis=1).to_numpy(float); R=pd.Series(np.nanmax(M.H[:,:1375],1)-np.nanmin(M.L[:,:1375],1)).rolling(10,min_periods=5).mean().shift(1).to_numpy(float); f=c[:,1374]; ay=np.r_[np.nan,np.nan,f[1:-1]-f[:-2]]
    for t in (120,540,930,1080): y=-np.sign(ay)*(f-c[:,t-1])/R; L.append(pd.DataFrame(dict(sym=s,ses=M.ses,t=t,y=y,ok=M.ok))[lambda d:d.ok&np.isfinite(d.y)])
T=pd.concat(L); T["ind"]=T.sym.isin(["NQ","ES","YM","RTY"]); T["ep"]=np.where(T.ses<20200101,"antes",np.where(T.ses<20250701,"2020-25","ticks"))
tt=lambda d:(lambda g:round(g.sum()/np.sqrt((g**2).sum()),2))(d.groupby("ses").y.sum())
F=pd.DataFrame([dict(grupo="índices" if i else "resto",minuto=t,epoca=e,dias=g.ses.nunique(),bruto=round(g.y.mean(),4),t=tt(g)) for (i,t,e),g in T.groupby(["ind","t","ep"])]); F.to_csv(Path(__file__).resolve().parent/"AYER.csv",index=False); print(F.to_string())
