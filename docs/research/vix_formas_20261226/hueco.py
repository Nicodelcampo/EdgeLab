"""Hueco rechazado (reglas_propias_huecos_20261225) rehecho: ¿vale en EMD, que no lo eligió, y depende del VIX? Sólo DESC. K68: excluye — empalme, la siguiente y tras un hueco."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from edgelab.sdk import fichas as F, senales as S  # noqa: E402


def uno(sym):
    M = S.cargar_con_pasado(sym); u = F._unidad(M, F.completar(dict(id="X", senal="MIEDO", mercados=[sym], ventana=["10:31", "15:55"], unidad="tr20")), None); ap = M.primera(M.O, 570, 5); ayer = M.previo(M.ultimo(960, 900)); h = (ap - ayer) / u; p = M.ultimo(631); g = (p - ap) / u; s = np.sign(h)
    e, x = M.primera(M.O, 631, 5), M.ultimo(956, 930); limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]; c = float(F.costo_puntos(F._contrato(sym, F.completar(dict(id="X", senal="MIEDO", mercados=[sym], ventana=["10:31", "15:55"]))), "base"))
    v = S._de_la_vispera(M, S._cboe()["vix_close"]); q = M.pedidas() & limpia & (np.abs(h) > .2) & (g * -s > .1) & np.isfinite(e + x + u)
    return pd.DataFrame(dict(sym=sym, f=M.ses, y=(-s * (x - e) - c) / u, vix=v, lado=-s, caro=u / e))[q]


def l(n, d): r = d.groupby("f").y.mean(); a = r.index.to_numpy() // 10000; t = lambda q: r[q].mean() / r[q].std() * q.sum() ** .5 if q.sum() > 9 else np.nan; z = a >= 2020; print(f"{n:26s} días {len(r):4d} | hasta 2019 {r[~z].mean():+.3f} (t {t(~z):.1f}) | 2020+ n {z.sum():3d} {r[z].mean():+.3f} (t {t(z):.1f}) | 2020-22 {r[z & (a < 2023)].mean():+.3f} 2023+ {r[a >= 2023].mean():+.3f}")


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as p: D = pd.concat(p.map(uno, ["NQ", "ES", "YM", "RTY", "EMD"]))
    for s in ("NQ", "ES", "YM", "RTY", "EMD"): l(s, D[D.sym == s])
    N = D[D.sym == "NQ"]; l("NQ con VIX > 22", N[N.vix > 22]); l("NQ con VIX <= 22", N[N.vix <= 22]); l("NQ compras", N[N.lado > 0]); l("NQ ventas", N[N.lado < 0]); m = N.caro.median(); l("NQ rango ancho/precio", N[N.caro > m]); l("NQ rango angosto", N[N.caro <= m])
    E = D[(D.sym == "EMD") & ~D.f.isin(N.f)]; l("EMD, días sin NQ", E)
    P = S.cargar_con_pasado; S.cargar_con_pasado = S.cargar; V = uno("NQ"); S.cargar_con_pasado = P; l("NQ, historial cortado", V); n = N.set_index("f"); v = V.set_index("f"); k = n.index.intersection(v.index); l("NQ, en los dos", n.loc[k].reset_index()); l("NQ, sólo con historial entero", n.drop(k).reset_index()); l("NQ, sólo con el cortado", v.drop(k).reset_index())
