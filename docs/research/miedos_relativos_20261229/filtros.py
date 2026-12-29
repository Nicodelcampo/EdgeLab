"""K68: excluye — operaciones sin empalmes, de `optimizar_intradia_20261228/base.py`. Parte B de IDEAS.md: ocho medidas de miedo relativo sobre las reglas que ya existen. Uso: filtros.py TABLAS_LOCALES INDICES -> FILTROS.csv (sólo agregados)"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ), str(AQ.parent / "optimizar_intradia_20261228")]
from base import tablas
import miedos as Q
from edgelab.holdout import a5_bloque
from edgelab.research.a5 import exigir_sorteos
REPS = 3000  # con 300 el p mínimo (0,0033) no llega a lo que pide la corrección sobre 210 cruces: la prueba no podía aprobar nada


def dif(r, x):
    a, b = r[x > 2 / 3], r[x <= 1 / 3]; return (np.nan, np.nan) if min(len(a), len(b)) < 25 else (a.mean() - b.mean(), (a.mean() - b.mean()) / (a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)) ** .5)


def main():
    L = Path(sys.argv[1]); X = Q.cierres(sys.argv[2]); X = X[X.index >= "2007-01-01"]; H = Q.medidas(X); sig = pd.read_pickle(L / "TODO.pkl").groupby("regla").sigue.mean() > .5; Ts, az = [], np.random.default_rng(12)
    for n, s, M, x in tablas(L): Ts.append(pd.DataFrame(dict(regla=n, fecha=x.fecha, r=(x.b - x.costo).to_numpy(), sigue=bool(sig.get(n, True)))))
    T = pd.concat(Ts, ignore_index=True).dropna(subset=["r"]); assert all(a5_bloque(pd.Timestamp(str(d))) == "DESC" for d in np.unique(T.fecha)); f = pd.to_datetime(T.fecha.astype(str)); print(T.groupby("regla").agg(n=("r", "size"), sigue=("sigue", "first"), neto=("r", "mean")).T.round(3).to_string()); G = []
    exigir_sorteos(REPS, len(H.columns) * (T.regla.nunique() + 2), .1)
    for m in H:
        h = H[m].dropna(); v = Q.vispera(h, f); P = [Q.vispera(pd.Series(np.roll(h.to_numpy(), k), h.index), f) for k in az.integers(250, len(h) - 250, REPS)]
        for n, q in [(n, (T.regla == n).to_numpy()) for n in T.regla.unique()] + [("SEGUIDORAS", T.sigue.to_numpy()), ("CONTRARIAS", ~T.sigue.to_numpy())]:
            r = T.r.to_numpy()[q]; d, t = dif(r, v[q])
            if not np.isfinite(t): continue
            pl = np.array([dif(r, p[q])[1] for p in P]); y = T.fecha.to_numpy()[q] >= 20180101; w = v[q]; G.append(dict(medida=m, regla=n, n=int(np.isfinite(w).sum()), bajo=r[w <= 1 / 3].mean(), alto=r[w > 2 / 3].mean(), dif=d, t=t, p=(1 + np.nansum(np.abs(pl) >= abs(t))) / (1 + np.isfinite(pl).sum()), dif_antes18=dif(r[~y], w[~y])[0], dif_desde18=dif(r[y], w[y])[0]))
    G = pd.DataFrame(G).sort_values("p").reset_index(drop=True); u = (G.index + 1) / len(G) * .1; G["pasa"] = (G.p <= max([p for p, k in zip(G.p, u) if p <= k], default=-1)) & (np.sign(G.dif_antes18) == np.sign(G.dif_desde18)); G.round(4).to_csv(AQ / "FILTROS.csv", index=False)
    print(len(G), "cruces; con p < 0,05:", int((G.p < .05).sum()), "esperables", round(.05 * len(G), 1)); print(G.head(16).round(3).to_string(index=False)); print(G[G.regla.isin(["SEGUIDORAS", "CONTRARIAS"])].round(3).to_string(index=False)); print(G[G.regla.isin(["T", "ORB_NQ"])].round(3).to_string(index=False))


if __name__ == "__main__": main()
