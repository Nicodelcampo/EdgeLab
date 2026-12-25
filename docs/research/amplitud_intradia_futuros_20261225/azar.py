"""(1) Cuánto da el mejor de N al azar: se invierte el signo del resto del día, igual para los cuatro índices, y se repiten las 3.584 reglas.
(2) Todas las medidas juntas (ridge, dejando afuera un bloque de meses por vez): ¿predicen algo más que el índice solo?  Uso: python azar.py <eleccion.npz>"""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).parent; sys.path.insert(0, str(AQUI)); COL = []
src = (AQUI / "medir_amplitud.py").read_text().replace("Path(__file__)", f"Path('{AQUI / 'medir_amplitud.py'}')").split("T = pd.DataFrame(fila)")[0]
src = src.replace("    b = lado[q] * y[q]; g", "    COL.append((np.flatnonzero(q), lado[q] * y[q])); b = lado[q] * y[q]; g").replace('R.to_csv(AQUI / "T1_REGRESIONES_ELECCION.csv", index=False)', "")
with contextlib.redirect_stdout(io.StringIO()): exec(src)
nd = len(fe); B = np.zeros((len(COL), nd), np.float32); W = np.zeros_like(B)
for i, (j, b) in enumerate(COL): B[i, j] = b; W[i, j] = 1
n = W.sum(1); rng = np.random.default_rng(3)


def ts(sg): X = B * sg; m = X.sum(1) / n; return m / (np.sqrt((((X - m[:, None]) * W) ** 2).sum(1)) / n)


t = ts(np.ones(nd, np.float32)); Z = np.array([[(x := ts(rng.choice([-1, 1], nd).astype(np.float32))).max(), (x > 2).mean()] for _ in range(300)])
print("reglas", len(t), "mejor t", t.max().round(2), "| mejor al azar: mediana", np.median(Z[:, 0]).round(2), "p95", np.quantile(Z[:, 0], .95).round(2), "p", (Z[:, 0] >= t.max()).mean(), "| t>2:", (t > 2).mean().round(4), "azar", Z[:, 1].mean().round(4), "p", (Z[:, 1] >= (t > 2).mean()).mean())
fam = np.array([x["fam"] for x in fila if "bruto" in x]); cor = np.array([x["cortos"] == x["n"] for x in fila if "bruto" in x])
print("sólo cortos:", cor.sum(), "bruto medio", np.mean([x["bruto"] for x in fila if "bruto" in x and x["cortos"] == x["n"]]).round(4), "t>2", (t[cor] > 2).mean().round(4)); print("mejor por familia", {k: round(float(t[fam == k].max()), 2) for k in np.unique(fam)})
blo = z["bloque"][o]; out = []
for h in ("10:00", "10:30", "11:30", "13:00", "14:30"):
    k = k5(h); A = np.column_stack([M[:, C[a], k] for a in AMP + ("r_ig", "r_dv", "med_ig", "disp", "conc10", "top10", "resto", "u30_ig", "chicas", "grandes", "fuerte_mas", "fuerte_menos")] + [FI] + ([M[:, C["corr"], k]] if k >= 6 else []))
    A = np.nan_to_num((A - np.nanmean(A, 0)) / np.nanstd(A, 0)).clip(-4, 4)
    for s in SYMS:
        a, b = f[s].ap(5 * k), f[s].ayer(5 * k); y = sigue(s, h, SAL); q = np.flatnonzero(f[s].ok & np.isfinite(a) & np.isfinite(b) & np.isfinite(y)); I = np.column_stack([a, b, np.tanh(2 * a), np.tanh(2 * b)])[q]; I = (I - I.mean(0)) / I.std(0); r = dict(hora=h, ind=s, n=len(q))
        for nom, X in (("indice", I), ("amplitud", A[q]), ("los dos", np.column_stack([I, A[q]]))):
            p = np.zeros(len(q))
            for g in np.unique(blo[q]):
                te = blo[q] == g; X1, y1 = X[~te], y[q][~te]; mu = y1.mean(); p[te] = np.linalg.solve(X1.T @ X1 + 300 * np.eye(X.shape[1]), X1.T @ (y1 - mu)) @ X[te].T
            r["corr " + nom] = np.corrcoef(p, y[q])[0, 1]; w = np.abs(p) > np.median(np.abs(p)); r["neto " + nom] = (np.sign(p[w]) * y[q][w] - f[s].costo / f[s].atr[q][w]).mean()
        out.append(r)
D = pd.DataFrame(out).round(4); D.to_csv(AQUI / "T7_CONJUNTA_ELECCION.csv", index=False); print(D.to_string(index=False)); print(D.drop(columns=["hora", "ind"]).mean().round(4).to_dict())
