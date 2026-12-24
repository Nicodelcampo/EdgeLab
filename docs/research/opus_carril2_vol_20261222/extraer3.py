"""Paso 1c: refugios (GC, ZN, ZB, 6J, 6E) con más stops y salidas, y el retorno propio de la víspera (09:30-15:55 y cierre a cierre)."""
import gc
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos, holdout
from edgelab.sdk import fichas as F, senales as S
AQUI = Path(__file__).parent; EX = {"GC": .6, "ZN": .1, "ZB": .2, "6J": .1, "6E": .1}; out = []; pv = []
for sym in EX:
    M = S.cargar(sym, ("DESC",)); ins = S.MICRO.get(sym, sym); k = 1 + EX[sym] * costos.tick_size(ins) / costos.friccion_rt_puntos(ins, "base")
    for v, w, st in (("S", ["18:30", "15:55"], .5), ("S", ["18:30", "15:55"], .75), ("S", ["18:30", "15:55"], 1.0), ("S", ["18:30", "15:55"], 1.5), ("S", ["18:30", "15:55"], None), ("G", ["18:30", "09:25"], 1.0), ("G1", ["18:30", "03:00"], 1.0), ("G12", ["18:30", "12:00"], 1.0), ("S1630", ["18:30", "16:30"], 1.0), ("L", ["03:00", "15:55"], 1.0), ("S20", ["20:00", "15:55"], 1.0)):
        for lado in (1, -1):
            o = F.operar(M, dict(id="x", senal="SIEMPRE", parametros={"lado": lado}, mercados=[sym], ventana=w, stop_atr=st))
            out.append(pd.DataFrame(dict(fecha=o.fecha, m=sym, v=v, st=st or 0.0, lado=lado, bruto=o.bruto.astype("f4"), R=(o.bruto - o.costo * (k if w[0] == "18:30" else 1)).astype("f4"), adv=(o.R_adv - o.costo * (k - 1)).astype("f4"), mae=o.mae.astype("f4"), stop=o.stop)))
    x = np.log(M.primera(M.O, 955, 5) / M.primera(M.O, -330, 10)); pv.append(pd.DataFrame(dict(fecha=M.ses, m=sym, prev=M.previo(x)))); print(sym, len(M.ses), flush=True); del M; gc.collect()
X = pd.concat(out); assert all(holdout.a5_bloque(int(f)) == "DESC" for f in X.fecha.unique()); X.to_parquet(AQUI / "R_SESIONES3.parquet"); pd.concat(pv).to_parquet(AQUI / "_prev_refugio.parquet")
