"""Tablas de `medir.py`. El día es el promedio de los mercados que operan; el t agrupa por semana. Uso: analizar.py <carpeta de trabajo>."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; US4 = ["ES", "NQ", "YM", "RTY"]


def sem(f): t = pd.to_datetime(pd.Series(f).astype(str)); return ((t - pd.Timestamp("2000-01-02")).dt.days // 7).to_numpy()
def t_sem(dia):
    """t de la media diaria con errores agrupados por semana."""
    x = dia.to_numpy(float); e = pd.Series(x - x.mean()).groupby(sem(dia.index.to_numpy())).sum(); return x.mean() * len(x) / np.sqrt((e ** 2).sum()) if len(x) > 5 else np.nan
def res(x, col="R"):
    d = x.groupby("fecha")[col].mean(); a = d.index.to_numpy() // 10000; m = lambda q: d[q].mean() if q.sum() > 4 else np.nan
    return dict(ops=len(x), dias=len(d), bruto=x.groupby("fecha").bruto.mean().mean(), neto=d.mean(), t=t_sem(d), pares=m(a % 2 == 0), impares=m(a % 2 == 1), hasta2012=m(a <= 2012), a2013_19=m((a > 2012) & (a < 2020)), desde2020=m(a >= 2020), sin10=d.drop(d.nlargest(10).index).mean(), peor=x.R.min(), total=d.sum())


if __name__ == "__main__":
    T = pd.read_pickle(Path(sys.argv[1]) / "im.pkl"); pd.set_option("display.width", 250, "display.max_rows", 400, "display.max_columns", 30)
    U = T[T.mercado.isin(US4)]; R = pd.DataFrame([dict(regla=r, var=v, **res(x)) for (r, v), x in U.groupby(["regla", "var"])]); R.round(4).to_csv(DIR / "TABLA.csv", index=False, lineterminator="\n")
    E = T[T.mercado == "EMD"]; R["emd"] = [E[(E.regla == r) & (E["var"] == v)].R.mean() for r, v in zip(R.regla, R["var"])]
    for r in ("IBS", "NOCHE"):
        Q = R[R.regla == r].drop(columns="regla").round(3); print("=====", r); print(Q[Q["var"].isin(["BASE", "SIN SENAL", "ESPEJO vende"]) | Q["var"].str.startswith(("SALIDA", "VOLPROPIA", "STOP", "OBJETIVO"))].to_string(index=False))
        G = Q[Q["var"].str.startswith("SENAL")].copy(); k = G["var"].str.extract(r"=([\d.]+) \w+=([\d.]+)"); G["a"], G["b"] = k[0], k[1]
        for c in ("neto", "t", "desde2020", "dias"): print(c); print(G.pivot(index="a", columns="b", values=c).to_string())
        # entradas de a pares contra la base, con el máximo por azar cambiando el signo de semanas enteras
        X = U[(U.regla == r)]; P = X[X["var"].str.startswith(("ENTRADA", "LIMITE", "MITAD", "STOP", "OBJETIVO")) | (X["var"] == "BASE")].groupby(["fecha", "var"]).R.mean().unstack(); dif = P.drop(columns="BASE").sub(P.BASE, axis=0).fillna(0); w = pd.factorize(sem(dif.index.to_numpy()))[0]
        W = np.zeros((w.max() + 1, dif.shape[1])); np.add.at(W, w, dif.to_numpy()); se = np.sqrt((W ** 2).sum(0)) + 1e-12; t = W.sum(0) / se; rng = np.random.default_rng(1); mx = [np.nanmax(rng.choice([-1, 1], len(W)) @ W / se) for _ in range(2000)]
        a = dif.index.to_numpy() // 10000; en = X[X["var"].isin(dif.columns)].groupby("var").entro.mean() if "entro" in X else None
        K = pd.DataFrame(dict(dif=dif.mean(), t=t, pares=dif[a % 2 == 0].mean(), impares=dif[a % 2 == 1].mean(), desde2020=dif[a >= 2020].mean(), entra=en)).sort_values("t", ascending=False); print(f"ENTRADAS, STOPS Y OBJETIVOS contra la base ({len(K)}); azar 95 %: t {np.quantile(mx, .95):.2f}"); print(K.round(3).to_string()); K.round(4).to_csv(DIR / f"CONTRA_BASE_{r}.csv", lineterminator="\n")
        # contextos
        B = X[X["var"] == "BASE"]; N = X[X["var"] == "SIN SENAL"]; H = []
        for c in [c for c in X if c.startswith("X_")]:
            z = B.groupby("fecha")[[c, "R"]].mean().dropna()
            if len(z) < 60: continue
            q = z[c].quantile([1 / 3, 2 / 3]).to_numpy(); g = np.digitize(z[c], q); y = pd.factorize(z.index.to_numpy() // 100)[0]; v = z[c].rank().to_numpy(); v = (v - v.mean()) / v.std(); rr = (z.R - z.R.mean()).to_numpy(); aa = z.index.to_numpy() // 10000
            cor = lambda s: float(np.corrcoef(v[s], rr[s])[0, 1]); H.append(dict(ctx=c[2:], bajo=z.R[g == 0].mean(), medio=z.R[g == 1].mean(), alto=z.R[g == 2].mean(), corte1=q[0], corte2=q[1], t=cor(aa > 0) * len(z) ** .5, t_pares=cor(aa % 2 == 0) * (aa % 2 == 0).sum() ** .5, t_impares=cor(aa % 2 == 1) * (aa % 2 == 1).sum() ** .5))
        H = pd.DataFrame(H); print("CONTEXTOS (tercios)"); print(H.sort_values("t", key=abs, ascending=False).round(2).to_string(index=False)); H.round(4).to_csv(DIR / f"CONTEXTOS_{r}.csv", index=False, lineterminator="\n")
        print("OTROS MERCADOS (señal propia)"); O = T[(T.regla == r) & T["var"].isin(["BASE", "ESPEJO vende"] + [f"VOLPROPIA {v}" for v in (1.05, 1.1, 1.15)])]; O = pd.DataFrame([dict(mercado=m, var=v, **res(x)) for (m, v), x in O.groupby(["mercado", "var"])]); print(O[["mercado", "var", "dias", "bruto", "neto", "t", "pares", "impares", "desde2020"]].round(3).to_string(index=False)); O.round(4).to_csv(DIR / f"MERCADOS_{r}.csv", index=False, lineterminator="\n")
