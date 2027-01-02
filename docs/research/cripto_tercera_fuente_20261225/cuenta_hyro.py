"""Pasa COMBO+RUPTURA con y sin la pata nueva por la rotación existente (canon_swing_20261225/corre.py): HyroTrader un paso 10K, 500 USD, 24 meses.
Uso: INTA=<carpeta con series.pkl> python cuenta_hyro.py <carpeta temporal>. El mínimo del día de la suma es la suma de los mínimos (peor caso)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent; sys.path.insert(0, str(A.parent / "canon_swing_20261225"))
import corre as K  # noqa: E402

T = Path(sys.argv[1]); C = K.SERIES["c"]; SER = pd.read_pickle(T / "ser.pkl"); ix = pd.to_datetime(C.index); s0 = C.C2R1.std(); PL = .002 * .885 * 2 / 3 / C.COMBO.std()


def pata(k): x = SER[k].reindex(ix).fillna(0.0); f = .5 * s0 / x.neto.std(); return x.neto.to_numpy() * f, np.minimum(x.minimo.to_numpy(), 0) * f


def pon(n, g, l): sd = np.std(g, ddof=1) * 365 ** .5; K.CAR[n] = (g / sd, l / sd, 365, PL / sd)


F = []; EM, TE = pata("B EMISION 7d LF"), pata("E TENDENCIA 20d LF"); g0, l0 = C.C2R1.to_numpy(), C.C2R1_min.to_numpy()
for caso, f in (("medida", 1.0), ("mitad", .5), ("cero", 0.0)):
    b = K.Z.nivel(g0, l0, f)
    for nom, partes in (("COMBO+RUPTURA", ()), ("+ EMISION 7d", ((EM, f),)), ("+ TENDENCIA 20d", ((TE, f),)), ("+ EMISION 7d, pero sin ventaja", ((EM, 0.0),))):
        if caso == "cero" and "sin ventaja" in nom: continue
        g, l = b[0].copy(), b[1].copy()
        for p, h in partes: z = K.Z.nivel(p[0], p[1], h); g, l = g + z[0], l + z[1]
        K.CAR["C2XX"] = None; pon("C2XX", g, l); R = []
        for sem in (5, 105, 205):
            K.SEMILLA[0] = sem; K.M.clear(); R.append(K.corre("C2XX", "HYRO_1P", 10, 500, vE=.15, f=1.0))   # el nivel ya está aplicado parte por parte
        r = pd.DataFrame(R)[["neto12", "med12", "neto24", "med24", "pierde12", "pierde24", "quemadas", "cobran", "mes_primer_cobro"]].astype(float); m = r.mean().round(2).to_dict()
        F.append(dict(ventaja=caso, cartera=nom, sharpe=round(float(g.mean() / g.std() * 365 ** .5), 2)) | m | dict(med24_min=r.med24.min(), med24_max=r.med24.max())); print(F[-1], flush=True)
pd.DataFrame(F).to_csv(A / "CUENTA_HYRO.csv", index=False); print(pd.DataFrame(F).to_string(index=False))
