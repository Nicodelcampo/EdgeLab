"""Paso 1: tabla chica por mercado y sesión (sólo DESC): precios a horas fijas, extremos hasta 15:55, ATR previo. K68: marca empalmes."""
import gc, sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import senales as SE
AQUI = Path(__file__).parent
MARCAS = ["18:30", "03:00", "08:20", "09:30", "10:00", "12:00", "13:55", "15:55"]
out = []
for s in ("ZN", "ZB", "GC", "SI", "HG", "CL", "ES", "NQ", "RTY", "YM"):
    M = SE.cargar(s, ("DESC",)); assert set(M.bloque) == {"DESC"} and M.ses.max() < 20261001
    n = len(M.ses); d = dict(fecha=M.ses, mercado=s, contigua=M.contigua, empalme=M.empalme)
    for h in MARCAS: d["p" + h.replace(":", "")] = M.primera(M.O, SE.minuto(h), 15)
    for h in ("18:30", "08:20", "09:30"):
        hi, lo = M.rango(SE.minuto(h), 955); d["hi" + h.replace(":", "")] = hi; d["lo" + h.replace(":", "")] = lo
    hi, lo = M.rango(570, 956); d["atr"] = pd.Series(np.where(hi > lo, hi - lo, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    d["c_adj"] = M.S.c16.to_numpy(float)
    if s in SE.INDICES: d["ibs10"] = SE.ibs(M)["activa"]
    out.append(pd.DataFrame(d)); print(s, n, flush=True); del M; gc.collect()
pd.concat(out, ignore_index=True).to_parquet(AQUI / "sesiones_desc.parquet")
