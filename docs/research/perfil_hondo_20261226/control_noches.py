"""¿La señal de opciones agrega algo a comprar cualquier noche con el precio bajo la mitad del rango de ayer? Uso: control_noches.py <carpeta T_*>"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from edgelab.sdk import senales as Q
from edgelab.sdk.senales import ancho_sesion

if __name__ == "__main__":
    f = []
    for s in ("ES", "NQ", "YM", "RTY", "EMD"):
        T = pd.read_parquet(f"{sys.argv[1]}/T_{s}.parquet"); M = Q.cargar(s); u = ancho_sesion(M); ay = lambda x: np.where(M.empalme, np.nan, M.previo(x)); V = (M.H + M.L + M.C) / 3; mid = ay((np.nanmax(V, 1) + np.nanmin(V, 1)) / 2)
        for r in ("PRIMA_QQQ", "SKEW25"):
            t = T[T.regla == r]
            if t.empty: continue
            m = int(t.m_ent.mode()[0]); p = M.primera(M.O, m, 5); z = M.primera(M.O, 955, 5); b = (z - p) / u; costo = np.nanmedian(t.costo * t.u) / u; ok = M.contigua & ~M.empalme & np.isfinite(b) & np.isfinite(mid); av = np.isin(M.ses, t.ses); j = t.merge(pd.DataFrame(dict(ses=M.ses, b=b)), on="ses"); print(s, r, "entrada", m, "| correlación con la operación registrada", round(j.bruto.corr(j.b), 3))
            f.append(pd.DataFrame(dict(regla=r, ses=M.ses, neto=b - costo, abajo=p < mid, aviso=av))[ok & (M.ses >= t.ses.min())])
    D = pd.concat(f)
    for r, H in D.groupby("regla"):
        for n0, n1 in ((0, 99999999), (0, 20191231), (20200101, 99999999)):
            h = H[H.ses.between(n0, n1)].groupby("ses").agg(neto=("neto", "mean"), abajo=("abajo", "mean"), aviso=("aviso", "max")); h["abajo"] = h.abajo > 0.5; q = lambda a, w: h.neto[(h.abajo == a) & (h.aviso == w)]; e = lambda x: f"{x.mean():+.3f} (t {x.mean() / x.std() * np.sqrt(len(x)):+.1f}, {len(x)})"; A, B, C, E = q(True, True), q(True, False), q(False, True), q(False, False); dif = lambda x, y: (x.mean() - y.mean()) / np.sqrt(x.var() / len(x) + y.var() / len(y))
            print(r, n0, "abajo+aviso", e(A), "| abajo sin aviso", e(B), "| arriba+aviso", e(C), "| arriba sin aviso", e(E), f"| la señal agrega, abajo: t {dif(A, B):+.1f}; la mitad agrega, con aviso: t {dif(A, C):+.1f}")
