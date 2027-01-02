"""Agresión pegada al extremo: ¿las rupturas que entran con mucho agresor a favor en el cuarto de arriba (compras) o de abajo (ventas) del rango reciente rinden más? Sólo DESC. Uso: extremo.py <carpeta de módulos> <NQ.npz> <ES.npz>
Comparaciones: igual cantidad elegida al azar por días dentro de cada regla; la misma cuenta hecha sólo con precio y volumen; y un estimado con velas de un minuto desde 2018, período que no eligió la idea.
K68: excluye — cada operación entra y sale en la misma sesión y contrato."""
import sys

import numpy as np
import pandas as pd
from examen_tick import RUPT, cargar, t
from mejoras import estimado, operaciones, real

W = (15, 30, 60)


def extremo_velas(T, M, F, V, w):
    """Flujo a favor en el cuarto favorable del rango de los últimos w minutos menos flujo en contra en el cuarto opuesto, sobre el volumen. Velas ya cerradas."""
    r = np.full(len(T), np.nan)
    for j, (i, e, s) in enumerate(zip(T.i, T.ce, T.s)):
        a = slice(max(e - w, 0), e); h, l, f, v = M.H[i, a], M.L[i, a], F[i, a], np.nan_to_num(V[i, a]); q = np.isfinite(h) & (v > 0)
        if q.sum() < w * .6: continue
        H, L = h[q].max(), l[q].min(); m = (h + l) / 2; z = (m - L) / max(H - L, 1e-9); f = np.nan_to_num(f); ar, ab = q & (z >= .75), q & (z <= .25); r[j] = (s * np.where(f[ar if s > 0 else ab] * s > 0, f[ar if s > 0 else ab], 0).sum() + s * np.where(f[ab if s > 0 else ar] * s < 0, f[ab if s > 0 else ar], 0).sum()) / v.sum()
    return r


def comparar(x, y, g, d, rng, B=2000, parte=1 / 3):
    """Tercio alto contra el resto dentro de cada regla. p: contra días barajados dentro de la regla con el mismo recuento."""
    q = np.isfinite(x); x, y, g, d = x[q], y[q], g[q], d[q]
    if len(x) < 40: return None
    r = pd.Series(x).groupby(g).rank(pct=True).to_numpy(); a = r > 1 - parte; yc = y - pd.Series(y).groupby(g).transform("mean").to_numpy(); z = a - pd.Series(a.astype(float)).groupby(g).transform("mean").to_numpy(); s = pd.Series(yc * z).groupby(d).sum().to_numpy(); v = (z ** 2).sum(); sig = rng.choice([-1, 1], (B, len(s))); c = r - .5; s2 = pd.Series(yc * c).groupby(d).sum().to_numpy()
    return dict(n=len(x), alto=y[a].mean(), resto=y[~a].mean(), t=s.sum() / np.sqrt((s ** 2).sum()), p=np.mean(sig @ s >= s.sum()), t_rango=s2.sum() / np.sqrt((s2 ** 2).sum()), brecha=s.sum() / v)


if __name__ == "__main__":
    rng = np.random.default_rng(5); M, T, nom, X, ses = cargar(sys.argv[1], sys.argv[2]); ze = np.load(sys.argv[3]); TT = operaciones(sys.argv[1], M); A = {}; f = lambda d: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()} if d else None
    F = estimado(M); R = real("NQ", M.ses, M.O.shape[1]); T["d"] = T.ses; ke = pd.Series(range(len(ze["ses"])), ze["ses"]).reindex(T.ses).to_numpy(); s = T.s.to_numpy(); k, c = T.k.to_numpy(), T.ce.to_numpy(); L = lambda n: s * X[k, nom.index(n), c]; Le = lambda n: np.where(np.isfinite(ke), s * ze["X"][np.nan_to_num(ke).astype(int), nom.index(n), c], np.nan)
    A = {**{f"agresión en el extremo {w}m (ticks NQ)": -L(f"absorcion_{w}m") for w in (15, 60)}, **{f"agresión en el extremo {w}m (ticks ES)": -Le(f"absorcion_{w}m") for w in (15, 60)}, **{f"ídem velas con flujo real {w}m": extremo_velas(T, M, R["F"], R["V"], w) for w in W}, **{f"ídem velas con flujo estimado {w}m": extremo_velas(T, M, F, M.V, w) for w in W}, "grandes − chicas 15m": L("grandes_menos_chicas_15m"), "puntas 15m": L("puntas_15m"), "grandes + puntas": pd.Series(L("grandes_menos_chicas_15m")).rank(pct=True).to_numpy() + pd.Series(L("puntas_15m")).rank(pct=True).to_numpy(), "SÓLO PRECIO 5m": L("precio_5m") / T.U, "SÓLO PRECIO 15m": L("precio_15m") / T.U, "SÓLO PRECIO 60m": L("precio_60m") / T.U}
    g = T.regla.to_numpy(); y = T.y.to_numpy(); d = T.ses.to_numpy(); r = np.isin(g, RUPT); print("PERÍODO DE TICKS, rupturas y resto (parecido con las velas estimadas:", {w: round(float(pd.Series(A[f'ídem velas con flujo estimado {w}m'][r]).rank().corr(pd.Series(-L(f'absorcion_{w}m')[r]).rank())), 2) for w in (15, 60)}, ")")
    for n, x in A.items(): print(f"{n:<42} rupturas {f(comparar(x[r], y[r], g[r], d[r], rng))}\n{'':<42} resto    {f(comparar(x[~r], y[~r], g[~r], d[~r], rng))}")
    v = TT.ses < 20250801; T2 = TT[v].reset_index(drop=True); g, y, d = T2.regla.to_numpy(), T2.y.to_numpy(), T2.ses.to_numpy(); r = np.isin(g, RUPT); print("\n2018–25 con velas (no eligió la idea)"); C = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); i, c, s = T2.i.to_numpy(), T2.ce.to_numpy(), T2.s.to_numpy()
    B = {**{f"extremo estimado {w}m": extremo_velas(T2, M, F, M.V, w) for w in W}, **{f"SÓLO PRECIO {w}m": s * (C[i, c - 1] - C[i, c - 1 - w]) / T2.U.to_numpy() for w in (15, 60)}}
    for n, x in B.items():
        print(f"{n:<24} rupturas {f(comparar(x[r], y[r], g[r], d[r], rng))}\n{'':<24} resto    {f(comparar(x[~r], y[~r], g[~r], d[~r], rng))}")
        if "extremo" in n: print("   por regla:", {k: (lambda z: (z["n"], round(z["alto"], 3), round(z["resto"], 3), round(z["t"], 2)) if z else None)(comparar(x[g == k], y[g == k], g[g == k], d[g == k], rng, 10)) for k in np.unique(g)}, "| rupturas por año:", {a: (lambda z: round(z["brecha"], 3) if z else None)(comparar(x[r & (d // 10000 == a)], y[r & (d // 10000 == a)], g[r & (d // 10000 == a)], d[r & (d // 10000 == a)], rng, 10)) for a in range(2018, 2026)})
