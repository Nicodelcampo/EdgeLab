#!/usr/bin/env python3
"""Seis pruebas de IDEAS.md: días parecidos (euclídea y DTW), distancia de Wasserstein como apagador y el día que manda en la volatilidad. Sólo DESC.
K68: retornos con `retorno16`, que no lleva el salto del cambio de contrato; no opera la sesión del empalme. Uso: python medir.py"""
import concurrent.futures as cf
import json
import sys
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; ROOT = AQUI.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab import costos  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402
from edgelab.sdk.tanda import exigir_subido  # noqa: E402

VECINOS, SORTEOS = 50, 500


@nb.njit(cache=False)
def _dtw(a, b, w):
    n = len(a); D = np.full((n + 1, n + 1), 1e18); D[0, 0] = 0.
    for i in range(1, n + 1):
        for j in range(max(1, i - w), min(n, i + w) + 1): D[i, j] = (a[i - 1] - b[j - 1]) ** 2 + min(D[i - 1, j], D[i, j - 1], D[i - 1, j - 1])
    return D[n, n]


@nb.njit(cache=False)
def _pronostico(F, y, q, k, w, sorteos, semilla):
    """Media de los k días pasados más cercanos (q: días que se pueden usar y operar) y la de k días pasados al azar."""
    np.random.seed(semilla); m = len(q); P = np.full(m, np.nan); A = np.full((m, sorteos), np.nan)
    for i in range(4 * k, m):
        d = np.empty(i)
        for j in range(i): d[j] = _dtw(F[q[i]], F[q[j]], w) if w else ((F[q[i]] - F[q[j]]) ** 2).sum()
        P[i] = y[q[np.argsort(d)[:k]]].mean()
        for s in range(sorteos):
            t = 0.
            for _ in range(k): t += y[q[np.random.randint(0, i)]]
            A[i, s] = t / k
    return P, A


def _lado(p):
    """Lado del pronóstico si supera la mediana de los anteriores."""
    a = pd.DataFrame(np.abs(p)); return np.where(a > a.expanding(50).median().shift(1), np.sign(p), 0.)


def mercado(sym):
    M = S.cargar_con_pasado(sym); u = M.previo(M.S.atr.to_numpy(float)); r = S.retorno16(M.S); b, a = M.ultimo(S.minuto("15:55"), S.minuto("09:31")), M.primera(M.O, S.minuto("09:31"), 15); y = (b - a) / u; R = pd.Series(r); z = (R / R.rolling(20).std()).to_numpy(); R42 = R.to_numpy(); n = len(r); L = {}
    c = costos.friccion_rt_puntos(S.MICRO.get(sym, sym), "base") / u; des = M.pedidas() & ~M.empalme & np.isfinite(y) & np.isfinite(c)
    for nom, largo, w in (("PARECIDO_3", 3, 0), ("PARECIDO_10", 10, 0), ("DEFORMADO_10", 10, 2)):
        F = np.column_stack([np.r_[np.full(i, np.nan), z[:-i]] for i in range(largo, 0, -1)]); F = F.cumsum(1) if w else F; q = np.flatnonzero(des & np.isfinite(F).all(1)); p, A = _pronostico(F, y, q, VECINOS, w, SORTEOS, 7); l = _lado(p[:, None])[:, 0]; lA = _lado(A); d = M.ses[q] >= 20100101
        L[nom] = dict(ses=M.ses[q][d], l=l[d], y=y[q][d], c=c[q][d], azar=(lA[d] * y[q][d][:, None]).sum(0), n_azar=(lA[d] != 0).sum(0))
    W = np.full(n, np.nan); raz = W.copy(); v42 = W.copy(); vrec = W.copy()          # todo con retornos hasta la víspera
    for i in range(85, n):
        x, x0 = R42[i - 42:i], R42[i - 84:i - 42]
        if np.isfinite(x).all() and np.isfinite(x0).all(): W[i] = np.abs(np.sort(x) - np.sort(x0)).mean() / x0.std(); raz[i] = abs(np.log(x.std() / x0.std())); o = np.sort(np.abs(x)); v42[i] = (x ** 2).mean(); vrec[i] = ((x ** 2).sum() - o[-1] ** 2 + o[-2] ** 2) / 42
    T = pd.DataFrame(dict(mercado=sym, ses=M.ses, W=W, raz=raz, v20=R.rolling(20).std().shift(1).to_numpy()))
    k = des & np.isfinite(v42) & np.isfinite(r) & (M.ses >= 20100101); err = {}
    for nom, v in (("igual", v42), ("recortada", vrec)): h = r[k] ** 2 / v[k]; e = v[k] * h.mean(); err[nom] = float((np.log(e) + r[k] ** 2 / e).mean())
    return sym, L, T, err


def regimen(T, grupo, az):
    X = []
    for f in sorted((ROOT / "docs/estrategias").glob("*.csv.gz")):
        if f.name != "YA_LEIDAS.csv.gz": x = pd.read_csv(f); x = x.assign(regla=f.name[:-7], neto=x.R_bruto - x.costo); X.append(x[["mercado", "sesion", "regla", "neto"]])
    X = pd.concat(X); X = X[X.mercado.isin(S.INDICES) == grupo]; X = X[X.sesion >= 20100101]; X["v"] = X.groupby("regla").neto.transform(lambda s: (s - s.mean()) / s.std()); P = T.copy(); por = P.groupby("mercado")
    for c in ("W", "raz", "v20"): P[c + "r"] = por[c].transform(lambda s: s.rolling(500, min_periods=250).rank(pct=True))
    P = P.reset_index(drop=True); P["fila"] = P.index; J = X.merge(P, left_on=["mercado", "sesion"], right_on=["mercado", "ses"]).dropna(subset=["Wr", "razr", "v20r"]); v, fila = J.v.to_numpy(), J.fila.to_numpy(); bloques = [g.index.to_numpy() for _, g in P.groupby("mercado")]; C = np.column_stack([np.ones(len(J)), J.razr, J.v20r]); res = lambda q: q - C @ np.linalg.lstsq(C, q, rcond=None)[0]; vr = res(v)
    def cuenta(w):
        h = (w[fila] > 2 / 3).astype(float); hr = res(h); return v[h > 0].mean() - v[h == 0].mean(), (hr @ vr) / (hr @ hr)
    W = P.Wr.fillna(.5).to_numpy(); real = cuenta(W); N = []
    for _ in range(1000):
        f = az.uniform(.05, .95); w = W.copy()
        for b in bloques: w[b] = np.roll(W[b], int(f * len(b)))
        N.append(cuenta(w))
    N = np.array(N); alto = J.Wr > 2 / 3; m = J.groupby(J.sesion // 100).v.mean()
    return dict(ops=len(J), reglas=int(J.regla.nunique()), meses=len(m), neto_alto=float(J.neto[alto].mean()), neto_resto=float(J.neto[~alto].mean()), diferencia_en_desvios=real[0], p=float((1 + (N[:, 0] <= real[0]).sum()) / 1001), descontando_volatilidad=real[1], p_descontando=float((1 + (N[:, 1] <= real[1]).sum()) / 1001), parecido_con_cambio_de_volatilidad=float(P.Wr.corr(P.razr)))


def main():
    exigir_subido(AQUI); az = np.random.default_rng(7); J = {}
    with cf.ProcessPoolExecutor(3) as ex: Q = list(ex.map(mercado, S.FUTUROS_16))
    for nom in ("PARECIDO_3", "PARECIDO_10", "DEFORMADO_10"):
        o = pd.concat([pd.DataFrame({k: L[nom][k] for k in ("ses", "l", "y", "c")}).assign(s=s) for s, L, _, _ in Q]); o = o[o.l != 0]; o["bruto"] = o.l * o.y; o["neto"] = o.bruto - o.c; azar = sum(L[nom]["azar"] for _, L, _, _ in Q) / sum(L[nom]["n_azar"] for _, L, _, _ in Q); e = o.neto - o.neto.mean(); se = (e.groupby(o.ses).sum() ** 2).sum() ** .5 / len(o)
        J[nom] = dict(ops=len(o), bruto=o.bruto.mean(), costo=o.c.mean(), neto=o.neto.mean(), t=o.neto.mean() / se, mercados_a_favor=int((o.groupby("s").neto.mean() > 0).sum()), azar=azar.mean(), p_azar=(1 + (azar >= o.bruto.mean()).sum()) / (SORTEOS + 1), desde_2022=o.neto[o.ses >= 20220101].mean())
    T = pd.concat([t for _, _, t, _ in Q]); J["REGIMEN_INDICES"] = regimen(T, True, az); J["REGIMEN_RESTO"] = regimen(T, False, az)
    E = pd.DataFrame({s: e for s, _, _, e in Q}).T; J["UN_DIA_MANDA"] = dict(error_igual=E.igual.mean(), error_recortada=E.recortada.mean(), mercados_mejor_recortada=int((E.recortada < E.igual).sum()))
    J = {k: {a: round(float(b), 4) for a, b in v.items()} for k, v in J.items()}; [print(k, v) for k, v in J.items()]; (AQUI / "RESULTADOS.json").write_text(json.dumps(J, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__": main()
