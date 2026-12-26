"""¿Qué hacen los otros mercados mientras dura la operación de los índices? Señal: la mitad o más de los índices avisan. Entra 18:05 y sale 15:55 de la sesión en que sale el ES. Sólo DESC.
Uso: otros.py. K68: excluye — sin empalme dentro del tope en el mercado operado ni en el ES."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import medir as A
from analizar import US4, res
from segunda import base


def cargar(s):
    m = A.Mdo(s); m.x_hoy = A.S.ibs_al(m.M, 955); a, b = m.cabe(5); return s, pd.DataFrame(dict(ent=np.r_[m.ent[1:], np.nan], cabe=a, sal=m.sal, u=m.u["NOCHE"], ibs=A.senal(m, "IBS"), noche=A.senal(m, "NOCHE"), si=m.salidas(.7, 5), sig=np.r_[m.M.ses[1:], 0], ses=m.M.ses), index=m.M.ses), m.c


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: X = {s: (d, c) for s, d, c in ex.map(cargar, US4 + list(A.OTROS))}
    E = X["ES"][0]; out = []
    for r in ("ibs", "noche"):
        p = pd.concat([X[s][0][r].astype(float) for s in US4], axis=1).mean(axis=1); q = E[(p.reindex(E.index) >= .5) & E.cabe & (E.si >= 0)]; libre = 0; L = []
        for f, z in q.iterrows():
            if f < libre: continue
            libre = E.ses.iloc[int(z.si)] ; L.append((f, libre))
        for s in ["ES"] + list(A.OTROS):
            d, c = X[s]; o = [(d.sig[a], (d.sal[b] - d.ent[a]) / d.u[a], c / d.u[a]) for a, b in L if a in d.index and b in d.index and d.cabe[a]]; o = pd.DataFrame(o, columns=["fecha", "g", "k"]).dropna()
            for lado, sg in (("compra", 1), ("vende", -1)): x = pd.DataFrame(dict(fecha=o.fecha, bruto=sg * o.g, R=sg * o.g - o.k)); out.append(dict(senal=r, mercado=s, lado=lado, **res(x)))
    T = pd.DataFrame(out); T = T[["senal", "mercado", "lado", "dias", "bruto", "neto", "t", "pares", "impares", "desde2020"]].round(3); print(T[T.bruto > 0].to_string(index=False)); T.to_csv(Path(__file__).parent / "OTROS_CON_SENAL_DE_INDICES.csv", index=False, lineterminator="\n")
