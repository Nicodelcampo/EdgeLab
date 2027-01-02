"""K68: excluye — operaciones base. Punto 6 de IDEAS.md: qué cuesta ponerle stop a R y a Z y cuánto achica el peor día, solas y al lado de T en Lucid Flex 50K; sólo DESC desde 2020. Uso: stop_rz.py CARPETA_LOCAL"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from base import AQUI, tablas  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.sdk import en_cuenta as E, senales as S, variantes as V  # noqa: E402

STOPS = (0.0, .8, .6, .5, .4, .3, .25, .2, .15)


def peor_y_final(M, x, stop):
    """Resultado y peor momento en USD de un micro a precio de hoy, con costo."""
    ci = M.ultimo(960); hoy = ci[np.isfinite(ci) & M.pedidas()][-1]; f = hoy / x.e.to_numpy() * 2; c = costos.friccion_rt_usd("MNQ", "base"); U, P = np.empty(len(x)), np.empty(len(x))
    for n, (r, m, y, l, e, a, b) in enumerate(x[["i", "m0", "y0", "lado", "e", "a", "b"]].itertuples(index=False)):
        r, m, y = int(r), int(m), int(y); h = max(y, m + 1); g = V.camino(M.H, M.L, M.O, r, m, h, l, e, a, stop, 0.0, b); z = l * ((M.L if l > 0 else M.H)[r, m:h] - e) / a; U[n] = g * a * f[n] - c; P[n] = (max(-np.nanmin(np.r_[0.0, z]), 0) if stop == 0 else min(max(-np.nanmin(np.r_[0.0, z]), 0), max(stop, -g))) * a * f[n] + c
    return U, np.maximum(P, -U)


def main(local):
    T = {n: (M, x) for n, s, M, x in tablas(local) if n in ("T", "R", "Z")}; M = T["T"][0]; ses = M.ses[M.pedidas() & (M.ses >= 20200101)]; F = []; B = {}
    for n in "TRZ": M_, x = T[n]; x = x[x.fecha >= 20200101].reset_index(drop=True); B[n] = x
    dia = lambda n, s: (lambda U, P: (pd.Series(U).groupby(B[n].fecha).sum().reindex(ses, fill_value=0.0), pd.Series(P).groupby(B[n].fecha).max().reindex(ses, fill_value=0.0)))(*peor_y_final(M, B[n], s)); t0 = dia("T", 0.0)
    for n in ("R", "Z", "RZ"):
        for s in STOPS:
            d = [dia(k, s) for k in n] if n != "RZ" else [dia("R", s), dia("Z", s)]; u, p = sum(v[0] for v in d), sum(v[1] for v in d); q = u[u != 0]; eq = u.cumsum(); f = dict(regla=n, stop=s, mes=u.mean() * 21, t=q.mean() / q.std() * len(q) ** .5, acierto=(q > 0).mean(), peor_dia=u.min(), peor_momento=p.max(), caida=(eq.cummax() - eq).max())
            if n == "RZ": v, w = u + t0[0], p + t0[1]; j = E.cuenta((v - v.mean() * .5).to_numpy(), -(w + v.mean() * .5).to_numpy()); e2 = v.cumsum(); f |= dict(con_T_mes=v.mean() * 21, con_T_t=v.mean() / v.std() * (v != 0).sum() ** .5, con_T_peor=v.min(), con_T_caida=(e2.cummax() - e2).max(), cuenta_mitad=j["neto"], pierde=j["pierde"])
            F.append(f)
    F = pd.DataFrame(F); F.round(3).to_csv(AQUI / "STOP_RZ.csv", index=False); pd.set_option("display.width", 240); print(F.round(2).to_string())


if __name__ == "__main__": main(Path(sys.argv[1]))
