"""Réplica independiente en M1 con el motor de fichas (sólo DESC) del candidato POSCIERRE y sus vecinas de salida/stop; y BH sobre TODAS las variantes miradas."""
import json, numpy as np
from pathlib import Path
from edgelab.sdk import fichas as FI, senales as SE
from edgelab.sdk.stats import bh_fdr
def poscierre(M, u=0.12, desde="15:55", hasta="16:45"):
    h, l = M.rango(570, 956); import pandas as pd
    atr = pd.Series(np.where(h > l, h - l, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy(); a, b = SE.minuto(desde), SE.minuto(hasta)
    x = M.previo(np.where(~M.empalme, (M.primera(M.O, b, 9) - M.primera(M.O, a, 9)) / atr, np.nan)); return SE._r(x < -u, np.isfinite(x))
SE.SENALES["POSCIERRE"] = SE.Senal(poscierre, SE.INDICES, SE.M0, "opus_nuevo_apertura_cierre_20261222")
A = Path(__file__).resolve().parent
F = [dict(id=f"POS_{b}_{e}", senal="POSCIERRE", ventana=["18:30", b], stop_atr=st) for b in ("09:25", "12:00") for e, st in (("sin", None), ("st1", 1.0))] + [dict(id="POS_EMPUJE_19:00_09:25", senal="POSCIERRE", ventana=["19:00", "09:25"])]
O = FI.operaciones(F, ("DESC",)); R = {k: FI.medir_canasta(v) for k, v in O.items()}
for k, v in R.items(): print(k, v)
# costo por hora: 18:30 con spread extra de NQ 2 ticks MNQ y YM 2, ES/RTY 1 sobre el canónico
X = O["POS_09:25_sin"]; X = X[X.clase == "EVENTO"]; ex = X.mercado.map(dict(ES=.25, NQ=.5, YM=2., RTY=.1)) * 1.0; print("neto con spread de entrada extra", round(float((X.R - ex / X.unidad).mean()), 4), "2022+", round(float((X.R - ex / X.unidad)[X.fecha >= 20220101].mean()), 4))
P = {}
for f in ("TANDA1", "TANDA2", "TANDA3", "TANDA4"):
    for k, v in json.loads((A / f"{f}.json").read_text(encoding="utf-8"))["filas"].items(): P[f + ":" + k] = (v.get("p"), v)
c = [k for k in P if P[k][0] is not None]; q = dict(zip(c, bh_fdr([P[k][0] for k in c], .10)[1])); print("total", len(P), "con p", len(c), "pasan q<=0,10:", sum(x <= .1 for x in q.values()))
for k in ("TANDA4:BASE_09:25", "TANDA4:BASE_12:00", "TANDA4:C1600_12:00"): print(k, "q global", round(float(q[k]), 3))
(A / "VERIFICACION_M1.json").write_text(json.dumps(dict(fichas=R, total_variantes=len(P) + len(F), q_global={k: float(v) for k, v in q.items() if v <= .2}), indent=1, ensure_ascii=False, default=float), encoding="utf-8")
