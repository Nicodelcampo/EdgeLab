"""Paso 1b: ventanas más tardías en índices y mercados no mirados (EMD para A; SI, 6J, 6E, HG para B). Mismo formato que extraer.py."""
import gc
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos, holdout
from edgelab.sdk import fichas as F, senales as S
AQUI = Path(__file__).parent
J = {**{s: {"R": ["09:35", "15:55"], "T30": ["10:30", "15:55"], "T1130": ["11:30", "15:55"], "R12": ["09:35", "12:00"], "R14": ["09:35", "14:00"], "TA": ["14:00", "15:55"], "R1630": ["09:35", "16:30"]} for s in ("ES", "NQ", "YM", "RTY", "EMD")},
     **{s: {"S": ["18:30", "15:55"]} for s in ("SI", "6J", "6E", "HG")}}
EX = {"SI": .5, "6J": .1, "6E": .1, "HG": .5}; out = []
for sym, W in J.items():
    M = S.cargar(sym, ("DESC",)); ins = S.MICRO.get(sym, sym)
    try: c1 = costos.friccion_rt_puntos(ins, "base")
    except Exception as e: print(sym, e); continue
    k = 1 + EX.get(sym, 0) * costos.tick_size(ins) / c1
    for v, w in W.items():
        for st in (1.0, 0.5, None) if v == "R" else (1.0,):
            for lado in (1, -1):
                o = F.operar(M, dict(id="x", senal="SIEMPRE", parametros={"lado": lado}, mercados=[sym], ventana=w, stop_atr=st)); u = (st or 1.0)
                out.append(pd.DataFrame(dict(fecha=o.fecha, m=sym, v=v, st=st or 0.0, lado=lado, bruto=o.bruto.astype("f4"), R=(o.bruto - o.costo * k).astype("f4"), mae=o.mae.astype("f4"), stop=o.stop)))
    print(sym, len(M.ses), flush=True); del M; gc.collect()
X = pd.concat(out); assert all(holdout.a5_bloque(int(f)) == "DESC" for f in X.fecha.unique()); X.to_parquet(AQUI / "R_SESIONES2.parquet")
