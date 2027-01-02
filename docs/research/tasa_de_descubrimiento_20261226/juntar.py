# K68: excluye — las fichas ya dejan afuera los empalmes.
"""Paso 1: rehace en DESC las operaciones de todas las fichas intradía del repo, una carga por mercado (90 s). Uso: juntar.py <carpeta temporal>; `ronda.pkl` sale de sinapsis_20261226/reglas_nuevas.py."""
import sys,json,pickle,time; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from edgelab.sdk import fichas as F
SC=Path(sys.argv[1])
def merc(x):
    s,fs=x; r=[]; M=F.cargar(s,("DESC",)); t=time.time()
    for f in fs:
        try: r.append((f["id"],F.operar(M,f)))
        except Exception as e: r.append((f["id"],str(e)[:80]))
    return s,[(k,d if isinstance(d,str) else d[d.clase=="EVENTO"][["fecha","mercado","bruto","costo","lado"]]) for k,d in r]
if __name__=="__main__":
    T={}; vis=set()
    for p in sorted(Path("docs/research").glob("*/FICHAS.json")):
        for f in F.expandir(json.loads(p.read_text())):
            h=F.huella(f)
            if h in vis or f.get("salida_dias"): continue
            vis.add(h); g=F.completar(f); g["id"]=h; T[h]=(p.parent.name,f,g)
    S=sorted({m for *_,g in T.values() for m in g["mercados"]}); J=[]
    for s in [k for k in S if Path(f"data/m1nt8/{k}_M1_nonadj_utc.parquet").exists()]:
        q=[g for *_,g in T.values() if s in g["mercados"]]; J.append((s,q))
    t=time.time(); D={}
    with ProcessPoolExecutor(3) as ex:
        for s,r in ex.map(merc,sorted(J,key=lambda j:-len(j[1]))):
            print(s,len(r),round(time.time()-t),flush=True)
            for k,d in r: D.setdefault(k,[]).append(d)
    R=[(l,f,pd.concat([x for x in D.get(h,[]) if not isinstance(x,str)] or [pd.DataFrame()])) for h,(l,f,_) in T.items()]; pickle.dump(R,open(SC/"fichas_todas.pkl","wb")); print("errores",sum(isinstance(x,str) for v in D.values() for x in v),[x for v in D.values() for x in v if isinstance(x,str)][:3])
