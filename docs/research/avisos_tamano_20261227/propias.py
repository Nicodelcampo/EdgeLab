"""Cada regla con su entrada, salida y stop de catálogo: operar todas, o sólo las noches con dos avisos o más. Uso: propias.py → PROPIAS.csv, PROPIAS_REGLAS.csv. Sólo DESC.

K68: excluye — lo hace `fichas.operar`."""
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR.parents[2])); sys.path.insert(0, str(DIR))
from medir import CHICO, RAZON, E, F, S, a5_bloque, bloques, costos, sh  # noqa: E402


def una(s):
    C = E.catalogo(); M = S.cargar_con_pasado(s, ("DESC",)); at = pd.Series(np.asarray(S.ancho_sesion(M), float), index=M.ses); ok = M.pedidas() & ~M.empalme & M.contigua & (M.ses >= 20110101); ch = CHICO[s]; L = []; px = M.S.c16.to_numpy(float)[M.pedidas()]; hoy = px[np.isfinite(px)][-1]; pv, co = costos.tick_value_usd(ch) / costos.tick_size(ch), costos.friccion_rt_usd(ch, "base")
    for k in RAZON:
        o = F.operar(M, C[k]["ficha"], detalle=True); o = o[(o.clase == "EVENTO") & (o.fecha >= 20110101)]; assert all(a5_bloque(int(d)) == "DESC" for d in o.fecha); g = o.lado * (o.p_sal - o.p_ent); L.append(pd.DataFrame(dict(mercado=s, regla=k, fecha=o.fecha, neto=((g - co / pv * o.p_ent / hoy) / o.fecha.map(at).to_numpy()), usd=g / o.p_ent * hoy * pv - co, sal=o.m_sal)))
    return pd.concat(L), pd.Index(M.ses[ok])


def main() -> None:
    with Pool(4) as p: R = p.map(una, CHICO, chunksize=1)
    G = np.random.default_rng(8); f, q = [], []
    for T, dias in R:
        s = T.mercado.iloc[0]; n = T.groupby("fecha").regla.transform("nunique"); T = T.assign(n=n); V = {}
        for nom, W in {"hoy: todas": T, "sólo con dos o más": T[T.n >= 2], "sólo cuando avisa una": T[T.n == 1], "todas menos C2VZ sola": T[~((T.n == 1) & (T.regla == "C2VZ"))]}.items(): V[nom] = (W.groupby("fecha").neto.sum().reindex(dias).fillna(0.0), W)
        J = bloques(len(dias), G); h = V["hoy: todas"][0].to_numpy(); hb = h[J].mean(1) / h[J].std(1); y = dias // 10000
        for nom, (x, W) in V.items():
            v = x.to_numpy(); u = W.groupby("fecha").usd.sum().reindex(dias).fillna(0.0); c = u.cumsum(); a = len(dias) / 252; f.append(dict(mercado=s, forma=nom, ops=len(W), noches_mes=(v != 0).mean() * 21, ops_mes=len(W) / len(dias) * 21, neto_op=W.neto.mean(), sharpe=sh(x), antes_2018=sh(x[y < 2018]), desde_2018=sh(x[y >= 2018]), desde_2020=sh(x[y >= 2020]), p_gana_a_hoy=(v[J].mean(1) / v[J].std(1) > hb).mean(), usd_anio=u.sum() / a, peor_noche=u.min(), peor_caida=(c.cummax().clip(lower=0) - c).max(), anios=f"{(x.groupby(y).sum() > 0).sum()}/{len(np.unique(y))}"))
        for k, w in T.groupby("regla"):
            t = lambda z: z.mean() / z.std() * len(z) ** .5; a, b = w.neto[w.n == 1], w.neto[w.n >= 2]; q.append(dict(mercado=s, regla=k, sola=len(a), neto_sola=a.mean(), t_sola=t(a), acompanada=len(b), neto_acompanada=b.mean(), t_acompanada=t(b)))
    pd.set_option("display.width", 260)
    for L, a in ((f, "PROPIAS"), (q, "PROPIAS_REGLAS")): L = pd.DataFrame(L).round(3); L.to_csv(DIR / f"{a}.csv", index=False, lineterminator="\n"); print((L if a == "PROPIAS" else L[L.mercado.isin(["ES", "NQ"])]).to_string())


if __name__ == "__main__": main()
