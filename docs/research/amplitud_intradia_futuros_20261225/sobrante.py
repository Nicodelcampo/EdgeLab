"""¿La amplitud agrega algo sobre el índice? Curva por hora de la amplitud sobrante, azar por barajado de días y acuerdo con ORB. Uso: python sobrante.py <panel.npz>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comun_amp import SYMS, Fut, t_dia  # noqa: E402

AQUI = Path(__file__).parent; SAL = 385
z = np.load(sys.argv[1]); o = np.argsort(z["fe"]); fe, M = z["fe"][o], z["M"][o].astype(float); C = {k: i for i, k in enumerate(z["cols"])}; f = {s: Fut(s, fe) for s in SYMS}; an = fe // 10000
MED = ("ap_ig", "ap_dv", "tw_ig", "tw_dv", "med_ig", "ay_dv", "u30_ig"); KS = list(range(3, 67, 3))


def sobra(x, a, b, q):
    """Amplitud menos lo que explica el índice (recorrido desde la apertura y desde ayer, lineal y saturado), en desvíos."""
    X = np.column_stack([np.ones(q.sum()), a[q], b[q], np.tanh(2 * a[q]), np.tanh(2 * b[q])]); r = np.full(len(x), np.nan); r[q] = x[q] - X @ np.linalg.lstsq(X, x[q], rcond=None)[0]; return r / np.nanstd(r)


def limpia(y, a, b, q):
    X = np.column_stack([np.ones(q.sum()), a[q], b[q]]); r = np.full(len(y), np.nan); r[q] = y[q] - X @ np.linalg.lstsq(X, y[q], rcond=None)[0]; return r


E, Y, YC = {}, {}, {}
for s in SYMS:
    F = f[s]
    for k in KS:
        a, b = F.ap(5 * k), F.ayer(5 * k); y = (F.px(SAL) - F.px(5 * k + 1)) / F.atr; q = F.ok & np.isfinite(a) & np.isfinite(b) & np.isfinite(y); Y[s, k] = np.where(q, y, np.nan); YC[s, k] = limpia(y, a, b, q)
        for m in MED: E[s, k, m] = sobra(M[:, C[m], k], a, b, q)
hh = lambda k: f"{(570 + 5 * k) // 60:02d}:{(570 + 5 * k) % 60:02d}"


def tes(perm=None):
    """t de (sobrante x resto del día), promediando los índices del día."""
    T = np.zeros((len(MED), len(KS)))
    for i, m in enumerate(MED):
        for j, k in enumerate(KS):
            p = np.nanmean([(E[s, k, m] if perm is None else E[s, k, m][perm]) * YC[s, k] for s in SYMS], axis=0); p = p[np.isfinite(p)]; T[i, j] = p.mean() / p.std() * len(p) ** .5
    return T


import warnings; warnings.simplefilter("ignore")
T = tes(); D = pd.DataFrame(T.T, index=[hh(k) for k in KS], columns=MED).round(2); D.to_csv(AQUI / "T3_CURVA_POR_HORA.csv"); print(D.T.to_string())
rng = np.random.default_rng(7); Z = np.array([[(t := tes(rng.permutation(len(fe)))).mean(), t.max(), np.abs(t).max()] for _ in range(200)])
print("media de t", T.mean().round(3), "azar p", ((Z[:, 0] >= T.mean()).mean()), "| máximo", T.max().round(2), "azar p", (Z[:, 1] >= T.max()).mean(), "mediana del azar", np.median(Z[:, 1]).round(2))
# señal compuesta: media de las sobrantes a la hora k; operar el signo cuando pasa u
fil = []
for k in KS:
    for s in SYMS + ("4",):
        ss = SYMS if s == "4" else (s,)
        for u in (0, .5, 1):
            g, d, c = [], [], []
            for w in ss:
                e = np.nanmean([E[w, k, m] for m in MED[:5]], axis=0); e /= np.nanstd(e); l = np.where(e > u, 1, np.where(e < -u, -1, 0)); q = np.isfinite(Y[w, k]) & np.isfinite(e) & (l != 0); g += list(l[q] * Y[w, k][q]); d += list(fe[q]); c += list(f[w].costo / f[w].atr[q])
            g, d, c = map(np.array, (g, d, c)); r = d >= 20180000
            fil.append(dict(hora=hh(k), ind=s, u=u, n=len(g), bruto=g.mean(), neto=(g - c).mean(), t=t_dia(g, d), t_neto=t_dia(g - c, d), b10_17=g[~r].mean(), b18=g[r].mean(), n18=(g - c)[r].mean(), tn18=t_dia((g - c)[r], d[r])))
S = pd.DataFrame(fil).round(4); S.to_csv(AQUI / "T4_COMPUESTA_ELECCION.csv", index=False); print(S[(S.u == .5) & S.ind.isin(["4", "NQ"])].to_string(index=False))
# ORB de NQ con contexto: acuerdo con la amplitud en la última lectura antes de entrar
O = pd.read_csv(AQUI.parent / "orb_contexto_nq_rep_20261223/OPS.csv.gz"); O = O[O.bloque == "DESC"]; ix = {int(d): i for i, d in enumerate(fe)}; O = O[O.fecha.isin(ix)].copy(); O["i"] = O.fecha.map(ix); O["k"] = ((O.minuto + 1 - 930 - 1) // 5).clip(1, 77); print(O.groupby("clase").R.agg(["size", "mean"]).round(3))
for m in ("ap_ig", "ap_dv", "ay_ig", "tw_ig"):
    O["a"] = [(M[i, C[m], k] - .5) * 2 * l for i, k, l in zip(O.i, O.k, O.lado)]; O["ter"] = pd.qcut(O.a, 3, labels=["en contra", "medio", "a favor"]); print(m, "corr R", O[["a", "R"]].corr().iloc[0, 1].round(3), O.groupby(["clase", "ter"], observed=True).R.agg(["size", "mean"]).round(3).unstack(0).to_string().replace("\n", " / "))
    I = np.array([f["NQ"].ap(5 * int(k))[i] * l for i, k, l in zip(O.i, O.k, O.lado)]); g = np.isfinite(I); X = np.column_stack([np.ones(g.sum()), (O.a[g] - O.a[g].mean()) / O.a[g].std(), I[g]]); b = np.linalg.lstsq(X, O.R[g], rcond=None)[0]; e = O.R[g] - X @ b; se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * e.var()); print("   con el índice: coef", b[1].round(4), "t", (b[1] / se[1]).round(2))
