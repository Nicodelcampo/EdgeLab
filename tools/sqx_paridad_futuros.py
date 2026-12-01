import pandas as pd, numpy as np, glob, os, sys, json
sys.path.insert(0,'.')
from edgelab.research.embudo_runners import friccion
from edgelab.holdout import a5_bloque
CFD={"NQ":["F02","F19","T3_NQ"],}
def carga(f):
    d=pd.read_csv(f)
    if not len(d): return d
    d['ot']=pd.to_datetime(d.openTime); d['dia']=(d.ot-pd.Timedelta(hours=7)+pd.Timedelta(hours=7)).dt.strftime('%Y%m%d').astype(int)  # fecha de sesión en reloj NY+7
    sg=np.where(d.type.str.contains('Long|Buy',case=False),1,-1); d['pts']=(d.closePrice-d.openPrice)*sg
    d['bloque']=[a5_bloque(int(x)) for x in d.dia]
    return d
out={}
for inst in ["NQ","ES","YM","RTY"]:
    fr=friccion(inst)[0]
    for f in sorted(glob.glob(f'sqx/fabrica/PARIDAD_FUT_{inst}/trades/*.csv')):
        e=os.path.basename(f)[:-4]; fam=e.split('__')[0]
        cf=[g for g in glob.glob(f'sqx/fabrica/*/trades/{e}.csv') if 'PARIDAD' not in g and 'nulo' not in g]
        F=carga(f); C=carga(cf[0]) if cf else pd.DataFrame()
        F=F[F.bloque.isin(['DESC','REP'])]; C=C[C.bloque.isin(['DESC','REP'])] if len(C) else C
        d0=max(C.dia.min(),F.dia.min()) if len(C) else None
        Fo=F[F.dia>=d0]; Fa=F[F.dia<d0]
        m=Fo.merge(C,on='dia',suffixes=('_f','_c'))
        out[e]=dict(n_cfd=len(C),n_fut_solape=len(Fo),dias_comunes=len(m),frac_dias_comunes=round(len(m)/max(len(Fo),1),2),
            mismo_lado=round(float((np.sign(m.pts_f)==np.sign(m.pts_c)).mean()),2) if len(m) else None,
            corr_pts=round(float(np.corrcoef(m.pts_f,m.pts_c)[0,1]),2) if len(m)>5 else None,
            neto_pts_cfd=round(float((C.pts-fr).mean()),2), neto_pts_fut_solape=round(float((Fo.pts-fr).mean()),2),
            t_fut_solape=round(float((Fo.pts-fr).mean()/((Fo.pts-fr).std()/np.sqrt(len(Fo)))),2) if len(Fo)>2 else None,
            n_fut_antes=len(Fa), neto_pts_fut_antes=round(float((Fa.pts-fr).mean()),2) if len(Fa) else None,
            t_fut_antes=round(float((Fa.pts-fr).mean()/((Fa.pts-fr).std()/np.sqrt(len(Fa)))),2) if len(Fa)>2 else None)
for k,v in out.items(): print(k, v)
json.dump(out,open(sys.argv[1],'w'),indent=1)
