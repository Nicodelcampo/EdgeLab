"""K68: excluye — operaciones sin empalmes, de `optimizar_intradia_20261228/base.py`. Mirada posterior: ¿la curva del VIX agrega algo al nivel del VIX, que ya se midió? Uso: curva.py TABLAS_LOCALES INDICES -> CURVA.csv (sólo agregados)"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ), str(AQ.parent / "optimizar_intradia_20261228")]
from base import tablas
import miedos as Q
N = ["curva", "VIX", "suba5"]


def mco(y, X, dia):
    """Mínimos cuadrados con error agrupado por día."""
    X = np.c_[np.ones(len(y)), X]; A = np.linalg.inv(X.T @ X); b = A @ X.T @ y; u = pd.DataFrame(X * (y - X @ b)[:, None]).groupby(dia).sum().to_numpy(); e = np.sqrt(np.diag(A @ (u.T @ u) @ A)); return b[1:], (b / e)[1:]


def main():
    X = Q.cierres(sys.argv[2]); H = Q.medidas(X); H["VIX"] = Q.percentil(X.VIX); H["suba5"] = Q.percentil(np.log(X.VIX).diff(5)); T = []
    for n, s, M, x in tablas(Path(sys.argv[1])): T.append(pd.DataFrame(dict(regla=n, fecha=x.fecha, r=(x.b - x.costo).to_numpy())))
    T = pd.concat(T, ignore_index=True); f = pd.to_datetime(T.fecha.astype(str)); G = []
    for c in H: T[c] = Q.vispera(H[c], f)
    for cu in ("VIX/VIX3M", "VIX3M/VIX1Y"):
        T["curva"] = T[cu]
        for n, g in [("SEGUIDORAS", T[~T.regla.isin(["O", "Z"])]), *((k, T[T.regla == k]) for k in ("ORB_NQ", "T", "RUPTURA_PREVIA", "N", "FRANKLIN", "R", "SOM"))]:
            for e, h in (("todo", g), ("antes de 2018", g[g.fecha < 20180101]), ("desde 2018", g[g.fecha >= 20180101])):
                h = h.dropna(subset=["r", *N])
                if len(h) < 150: continue
                a, ta = mco(h.r.to_numpy(), h[["curva"]].to_numpy(), h.fecha.to_numpy()); b, tb = mco(h.r.to_numpy(), h[N].to_numpy(), h.fecha.to_numpy()); k = h.curva > .5
                G.append(dict(medida=cu, regla=n, epoca=e, n=len(h), sola=a[0], t_sola=ta[0], con_VIX=b[0], t_con_VIX=tb[0], VIX=b[1], t_VIX=tb[1], neto_arriba=h.r[k].mean(), neto_abajo=h.r[~k].mean(), suma_arriba=h.r[k].sum(), suma_abajo=h.r[~k].sum()))
    G = pd.DataFrame(G); G.round(4).to_csv(AQ / "CURVA.csv", index=False); print(T[["VIX/VIX3M", "VIX3M/VIX1Y", "VIX", "suba5"]].corr().round(2).to_string()); print(G.round(3).to_string(index=False))


if __name__ == "__main__": main()
