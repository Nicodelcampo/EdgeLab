"""Tamaño por cantidad de avisos en ocho reglas que compran índices de noche. Uso: medir.py → FORMAS.csv, DOSIS.csv, SIN_UNA.csv, DIAS_ES.csv. Sólo DESC.

K68: excluye — ni la sesión de empalme ni la siguiente a un hueco se operan."""
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR.parents[2]))
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import estrategias as E, fichas as F, senales as S  # noqa: E402

RAZON = dict(IBS_SESION="caida", PANICO="caida", SKEW25="opciones", PCR30="opciones", PRIMA_QQQ="opciones", TESTIMONIO="calendario", PRE_FOMC="calendario", C2VZ="volatilidad"); CHICO = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K"}; HOY, PPAL = "hoy: un contrato por aviso", "sólo con dos o más"


def panel(s):
    C = E.catalogo(); M = S.cargar_con_pasado(s, ("DESC",)); at = np.asarray(S.ancho_sesion(M), float); a, z = M.primera(M.O, -330, 9), M.primera(M.O, 955, 9); ok = M.pedidas() & ~M.empalme & M.contigua & np.isfinite(at + a + z) & (M.ses >= 20110101); assert all(a5_bloque(int(d)) == "DESC" for d in M.ses[ok]); ch = CHICO[s]; f = costos.friccion_rt_puntos(ch, "base") / a[ok][-1] * a
    X = pd.DataFrame(dict(r=(z - a - f) / at, atr_pct=at / a), index=M.ses)[ok]; X["vix"] = S._de_la_vispera(M, S._cboe()["vix_close"])[ok]
    for k in RAZON: o = F.operar(M, C[k]["ficha"]); X[k] = X.index.isin(o[o.clase == "EVENTO"].fecha).astype(int)
    return s, X


def tamanos(X, reglas):
    n = X[list(reglas)].sum(axis=1); ra = sum((X[[k for k in reglas if RAZON[k] == q]].sum(axis=1) > 0).astype(int) for q in sorted({RAZON[k] for k in reglas})); return {HOY: n, "uno solo": (n > 0) * 1, PPAL: (n >= 2) * 1, "uno y dos": n.clip(upper=2), "tope tres": n.clip(upper=3), "dos razones o más": (ra >= 2) * 1}, n


def sh(x): return x.mean() / x.std() * 252 ** .5 if x.std() > 0 else np.nan


def bloques(n, G, N=2000, b=20): return ((G.integers(0, n, (N, n // b + 1))[:, :, None] + np.arange(b)) % n).reshape(N, -1)[:, :n]


def main() -> None:
    with Pool(4) as p: P = dict(p.map(panel, CHICO, chunksize=1))
    G = np.random.default_rng(4); f, dz, q1 = [], [], []
    for s, X in P.items():
        T, n = tamanos(X, RAZON); y = X.index // 10000; J = bloques(len(X), G); h = (T[HOY] * X.r).to_numpy(); hm, hs = h[J].mean(1), h[J].std(1); ev = np.flatnonzero(n > 0)
        for k, w in T.items():
            x = w * X.r; v = x.to_numpy(); d = v[J].mean(1) / v[J].std(1) - hm / hs; c = (x / x.std() * .10 / 252 ** .5).cumsum(); az = []
            for _ in range(1000): u = w.to_numpy().astype(float).copy(); u[ev] = G.permutation(u[ev]); az.append(sh(pd.Series(u * X.r.to_numpy())))
            f.append(dict(mercado=s, forma=k, dias_mes=(w > 0).mean() * 21, neto_por_contrato=x.sum() / w.sum(), sharpe=sh(x), anual_10=sh(x) * 10, peor_caida=(c.cummax().clip(lower=0) - c).max() * 100, anios=f"{(x.groupby(y).sum() > 0).sum()}/{y.nunique()}", par=sh(x[y % 2 == 0]), impar=sh(x[y % 2 == 1]), antes_2018=sh(x[y < 2018]), desde_2018=sh(x[y >= 2018]), p_gana_a_hoy=(d > 0).mean(), p_azar=(np.array(az) >= sh(x)).mean()))
        for nom, m in {"todo": X.r == X.r, "VIX bajo 18": X.vix < 18, "VIX 18 o más": X.vix >= 18, "desde 2018": y >= 2018}.items():
            for j, l in ((0, "0"), (1, "1"), (2, "2"), (3, "3 o más")): z = X.r[m & ((n == j) if j < 3 else (n >= 3))]; dz.append(dict(mercado=s, corte=nom, avisos=l, dias=len(z), neto=z.mean(), t=z.mean() / z.std() * len(z) ** .5, desvio=z.std()))
        for k in RAZON:
            t, _ = tamanos(X, [r for r in RAZON if r != k]); solo, con = X.r[(X[k] > 0) & (n == 1)], X.r[(X[k] > 0) & (n > 1)]; q1.append(dict(mercado=s, regla=k, primera=int(X.index[X[k] > 0].min()), dias=int(X[k].sum()), sola=len(solo), neto_sola=solo.mean(), t_sola=solo.mean() / solo.std() * len(solo) ** .5, neto_acompanada=con.mean(), sharpe_hoy_sin=sh(t[HOY] * X.r), sharpe_ppal_sin=sh(t[PPAL] * X.r)))
    P["ES"].assign(avisos=tamanos(P["ES"], RAZON)[1]).round(5).to_csv(DIR / "DIAS_ES.csv", lineterminator="\n"); pd.set_option("display.width", 260)
    for L, a in ((f, "FORMAS"), (dz, "DOSIS"), (q1, "SIN_UNA")): L = pd.DataFrame(L).round(3); L.to_csv(DIR / f"{a}.csv", index=False, lineterminator="\n"); print((L if a != "DOSIS" else L[L.mercado.isin(["ES", "NQ"])]).to_string())


if __name__ == "__main__": main()
