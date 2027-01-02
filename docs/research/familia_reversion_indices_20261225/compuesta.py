"""Solapamiento, las 12 variantes, elección en años impares, prueba en pares, placebo y comparación con la mejor pieza. python compuesta.py <T.pkl>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; VOTOS = ["IBS", "PANICO", "VIX", "CIERRE", "NOCHE", "ID08"]; SY = ["NQ", "ES", "YM", "RTY"]; COSTO = "micro"
rng = np.random.default_rng(20261225)


class Datos:
    def __init__(s, T):
        s.T = T; pv = lambda c: T.pivot(index="f", columns="sym", values=c).reindex(columns=SY); s.hay = pv("b_ses").notna(); s.f = s.hay.index.to_numpy(); s.nh = s.hay.sum(axis=1).to_numpy(); s.H = s.hay.to_numpy(); s.anio = s.f // 10000; s.mes = s.f // 100; s.meses = np.unique(s.mes)
        s.V = {v: pv(v).to_numpy(float) == 1 for v in VOTOS + ["AMPLIO", "IBS20"]}; s.b = {n: pv(f"b_{n}").to_numpy(float) for n in ("ses", "dia")}; s.c = {(n, k): pv(f"{k}_{n}_{COSTO}").to_numpy(float) for n in ("ses", "dia") for k in ("c", "ch")}
        s.propia = sum(s.V[v].astype(int) for v in VOTOS); s.V2 = {v: ((s.V[v].sum(1) * 2 >= s.nh)[:, None] & s.H) for v in VOTOS}; s.comun = sum(s.V2[v].astype(int) for v in VOTOS)

    def pesos(s, nivel, forma):
        n = getattr(s, nivel); return {"A": (n >= 1) * 1.0, "B": (n >= 2) * 1.0, "C": np.minimum(n, 3) / 3}[forma] * s.H

    def serie(s, w, h, k="c"):
        """Ganancia neta del día en ATR, promedio de los índices disponibles. k: 'c' costo fijo en puntos; 'ch' costo de hoy en proporción al precio; None bruto."""
        r = s.b[h] - (s.c[(h, k)] if k else 0); return np.nansum(w * np.where(s.H, r, 0), 1) / s.nh


def sharpe(x, mes, meses): m = np.bincount(np.searchsorted(meses, mes), x, len(meses)); return m.mean() / m.std(ddof=1) * 12 ** .5


def fila(D, w, h, y=None, k="c"):
    y = np.ones(len(D.f), bool) if y is None else y; e = w.sum(1) > 0; x, g = D.serie(w, h, k), D.serie(w, h, None); u = (w / D.nh[:, None]).sum(1); q = y & e; ms = np.unique(D.mes[y]); d = np.sort(x[q])
    return dict(ops=int((w[y] > 0).sum()), dias=int(q.sum()), dias_mes=round(q.sum() / len(ms), 2), bruto=round(g[q].sum() / u[q].sum(), 3), neto=round(x[q].sum() / u[q].sum(), 3), t=round(x[q].mean() / x[q].std(ddof=1) * q.sum() ** .5, 2), sharpe=round(sharpe(x[y], D.mes[y], ms), 2), sin10=round(d[:-10].sum() / u[q].sum(), 3), suma_mes=round(x[y].sum() / len(ms), 3))


def azar(D, L, h, y, reps=2000):
    """Pesos de cada variante en días al azar del mismo año (misma permutación para todas). Devuelve Sharpe [reps, variantes] y neto por unidad."""
    r = np.where(D.H, D.b[h] - D.c[(h, "c")], 0); G = [np.flatnonzero(D.anio == a) for a in np.unique(D.anio[y])]; ms = np.unique(D.mes[y]); im = np.searchsorted(ms, D.mes[y]); Sh, Ne = np.zeros((reps, len(L))), np.zeros((reps, len(L)))
    for i in range(reps):
        p = np.arange(len(D.f))
        for g in G: p[g] = rng.permutation(g)
        for j, w in enumerate(L):
            q = w[p] * D.H; x = ((q * r).sum(1) / D.nh)[y]; m = np.bincount(im, x, len(ms)); Sh[i, j] = m.mean() / m.std(ddof=1) * 12 ** .5; Ne[i, j] = x.sum() / (q.sum(1) / D.nh)[y].sum()
    return Sh, Ne


def dif(D, a, b, y, reps=4000):
    """Diferencia de Sharpe mensual a-b, remuestreando meses."""
    ms = np.unique(D.mes[y]); im = np.searchsorted(ms, D.mes[y]); A, C = (np.bincount(im, z[y], len(ms)) for z in (a, b)); f = lambda m: m.mean(-1) / m.std(-1, ddof=1) * 12 ** .5; i = rng.integers(0, len(ms), (reps, len(ms))); d = f(A[i]) - f(C[i])
    return round(f(A) - f(C), 2), [round(float(q), 2) for q in np.quantile(d, [.05, .95])], round(float((d <= 0).mean()), 3), round(float(np.corrcoef(A, C)[0, 1]), 2)


def solape(D):
    d = {v: D.V[v].any(1) for v in VOTOS}; M = pd.DataFrame({v: {u: round((d[u] & d[v]).sum() / d[u].sum(), 2) for u in VOTOS} for v in VOTOS}); M["dias"] = [int(d[u].sum()) for u in VOTOS]; M["sola_dias"] = [int((d[u] & ~np.any([d[v] for v in VOTOS if v != u], axis=0)).sum()) for u in VOTOS]; M.to_csv(AQUI / "SOLAPAMIENTO.csv"); print(M.to_string())
    F = []
    for h in ("ses", "dia"):
        r = np.where(D.H, D.b[h] - D.c[(h, "c")], np.nan); i, j = np.nonzero(D.H); X = np.c_[np.ones(len(i)), np.array([D.V[v][i, j] for v in VOTOS]).T.astype(float)]; y = r[i, j]; I = np.linalg.inv(X.T @ X); b = I @ X.T @ y; e = (y - X @ b)[:, None] * X; g = pd.DataFrame(e).groupby(D.f[i]).sum().to_numpy(); se = np.sqrt(np.diag(I @ g.T @ g @ I)); tot = D.propia[i, j]
        for k, v in enumerate(VOTOS):
            w, so = D.V[v] * 1.0, (D.V[v] & (D.propia == 1)) * 1.0; a, s0 = fila(D, w, h), fila(D, so, h); F.append(dict(horario=h, voto=v, ops=a["ops"], neto=a["neto"], t=a["t"], agrega=round(b[k + 1], 3), t_agrega=round(b[k + 1] / se[k + 1], 2), ops_unico_voto=s0["ops"], neto_unico=s0["neto"], t_unico=s0["t"]))
        for n in range(5): w = ((D.propia == n) if n < 4 else (D.propia >= 4)) * D.H * 1.0; F.append(dict(horario=h, voto=f"votos={n}{'+' if n == 4 else ''}", **{q: fila(D, w, h)[q] for q in ("ops", "neto", "t")}))
    F = pd.DataFrame(F); F.to_csv(AQUI / "APORTE.csv", index=False); print(F.to_string())


def main():
    D = Datos(pd.read_pickle(sys.argv[1])); pd.set_option("display.width", 230); solape(D); imp, par = D.anio % 2 == 1, D.anio % 2 == 0; todo = np.ones(len(D.f), bool); R = []; P = {}
    for h in ("ses", "dia"):
        X = {f"{n}-{f}": D.pesos(n, f) for n in ("propia", "comun") for f in "ABC"}; Z = {v: D.V[v] * 1.0 for v in VOTOS}; Z["REVERSION"] = ((D.V["IBS"] | D.V["AMPLIO"]) & D.V["CIERRE"]) * 1.0; Z["siempre"] = D.H * 1.0
        for k, w in {**X, **Z}.items():
            for e, y in (("impar", imp), ("par", par), ("todo", todo)): R.append(dict(horario=h, regla=k, corte=e, **fila(D, w, h, y)))
        sh = {k: sharpe(D.serie(w, h)[imp], D.mes[imp], np.unique(D.mes[imp])) for k, w in {**X, **Z}.items()}; el = max(X, key=sh.get); pz = max([k for k in Z if k != "siempre"], key=sh.get); P[h] = (el, pz); print("\nELEGIDA", h, el, "| mejor pieza", pz)
        for e, y in (("impar", imp), ("par", par), ("todo", todo)):
            Sh, Ne = azar(D, list(X.values()), h, y); j = list(X).index(el); f = fila(D, X[el], h, y); print(e, f, "| azar neto", round(Ne[:, j].mean(), 3), "p neto", round((1 + (Ne[:, j] >= f["neto"]).sum()) / 2001, 4), "p Sharpe", round((1 + (Sh[:, j] >= f["sharpe"]).sum()) / 2001, 4), "p mejor de 6", round((1 + (Sh.max(1) >= f["sharpe"]).sum()) / 2001, 4))
            for q in (pz, "REVERSION", "IBS", "PANICO", "CIERRE", "siempre"): print("   Sharpe menos", q, dif(D, D.serie(X[el], h), D.serie(Z[q], h), y))
    R = pd.DataFrame(R); R.to_csv(AQUI / "TABLA_VARIANTES.csv", index=False); print(R.pivot(index=["horario", "regla"], columns="corte", values=["dias_mes", "neto", "t", "sharpe", "sin10"]).to_string())


if __name__ == "__main__": main()
