"""Paso 1: R de cada sesión DESC por mercado x ventana x stop x lado, SIN señal (no mira ninguna señal). Guarda R_SESIONES.parquet.
Costos: edgelab.costos (micro, base) más medio spread extra de la entrada nocturna (docs/research/costo_1805_*; RTY supuesto)."""
import gc, sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos, holdout
from edgelab.sdk import fichas as F, senales as S
AQUI = Path(__file__).parent
EXTRA_T = {"ES": .05, "NQ": 1.8, "YM": .8, "RTY": 1.5, "GC": .6, "ZN": .1, "ZB": .2}   # ticks, sólo entradas 18:30
V = {"S": ["18:30", "15:55"], "G": ["18:30", "09:25"], "L": ["03:00", "15:55"], "R": ["09:35", "15:55"], "T": ["10:00", "15:55"]}
out = []
for sym in EXTRA_T:
    M = S.cargar(sym, ("DESC",)); ins = S.MICRO.get(sym, sym); c1 = costos.friccion_rt_puntos(ins, "base"); ex = EXTRA_T[sym] * costos.tick_size(ins) / c1
    for v, w in V.items():
        for st in (1.0, None):
            for lado in (1, -1):
                o = F.operar(M, dict(id="x", senal="SIEMPRE", parametros={"lado": lado}, mercados=[sym], ventana=w, stop_atr=st))
                assert (o.lado == lado).all()
                k = 1 + (ex if w[0] == "18:30" else 0)
                out.append(pd.DataFrame(dict(fecha=o.fecha, m=sym, v=v, st=st or 0.0, lado=lado, bruto=o.bruto.astype("f4"), R=(o.bruto - o.costo * k).astype("f4"), mae=o.mae.astype("f4"), stop=o.stop)))
    # datos de la víspera propios (sólo sesiones DESC contiguas)
    c = M.S.c16.to_numpy(float); r = np.log(c / M.previo(c)); r[M.empalme] = np.nan; ibs = S._ibs(M, "apertura_1555")
    pd.DataFrame(dict(fecha=M.ses, ret_prev=M.previo(r), ibs_prev=M.previo(ibs))).to_parquet(AQUI / f"_prev_{sym}.parquet")
    print(sym, len(M.ses), M.ses[0], M.ses[-1], flush=True); del M; gc.collect()
X = pd.concat(out); assert all(holdout.a5_bloque(int(f)) == "DESC" for f in X.fecha.unique())
for k in ("m", "v"): X[k] = X[k].astype("category")
X.to_parquet(AQUI / "R_SESIONES.parquet"); print(X.groupby(["v", "st", "lado", "m"], observed=True).R.mean().unstack().round(3).to_string())
