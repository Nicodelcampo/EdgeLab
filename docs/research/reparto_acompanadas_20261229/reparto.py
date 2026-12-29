"""K68: excluye — operaciones sin empalmes. Reparto del tamaño entre acompañadas y solas a igual desvío diario; sólo DESC. RECORRIDO: sólo mira si otra regla está abierta al entrar.
Uso: reparto.py CARPETA_GRUPO -> REPARTO.csv y CUENTA.csv"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "grupo_rupturas_20261228")]
from acompanada import dolares, estado  # noqa: E402
from grupo import CINCO, CORTE, cuenta, resumen, tablas  # noqa: E402

REPARTOS = ((1, 1), (1.25, .75), (1.5, .5), (2, .5), (1, 0)); AFUERA = {True: .0398, False: .0204}; SORTEOS = 2000


def main(D):
    T = {n: (s, M, x) for n, s, M, x in tablas(D)}; NQ = {n: v[2] for n, v in T.items() if v[0] == "NQ"}; M = T["T"][1]; ses = M.ses[M.pedidas()]; ci = M.ultimo(960); hoy = ci[np.isfinite(ci) & M.pedidas()][-1]; X = []
    for r in ("T", "ORB_NQ"):
        x = NQ[r]; w = (np.array([estado(x, NQ[n]) * x.lado.to_numpy() for n in CINCO if n != r]) > 0).any(0); u, p = dolares(M, x, "MNQ", 2); X.append(pd.DataFrame(dict(regla=r, fecha=x.fecha.to_numpy(), w=w, u=u, p=p, neto=(x.b - x.costo).to_numpy(), rango=x.a.to_numpy() * 2 * hoy / x.e.to_numpy())))
    X = pd.concat(X, ignore_index=True); X["dia"] = np.searchsorted(ses, X.fecha); ok = ses[X.dia] == X.fecha; assert ok.all(); w = X.w.to_numpy(); corre = np.where(w, AFUERA[True] - X.neto[w].mean(), AFUERA[False] - X.neto[~w].mean()) * X.rango.to_numpy(); G = {"DESC": X.u.to_numpy(), "como quedó afuera": X.u.to_numpy() + corre}; print("operaciones", len(X), "acompañadas", w.sum(), X.groupby("w").neto.mean().round(4).to_dict())
    dia, n = X.dia.to_numpy(), len(ses); suma = lambda v: np.bincount(dia, v, n); sh = lambda d: d.mean() / d.std() * 252 ** .5; et = {"todo": np.ones(n, bool), "desde 2018": ses >= CORTE, "antes": ses < CORTE}; g = pd.factorize(X.regla + (X.fecha // 10000).astype(str))[0]; orden = np.argsort(g, kind="stable"); rng = np.random.default_rng(5); W = np.empty((SORTEOS, len(X)), bool)
    for k in range(SORTEOS): W[k, orden] = w[np.lexsort((rng.random(len(X)), g))]
    F, Q = [], []; peor = X.p.to_numpy()
    for esc, u in G.items():
        base = suma(u)
        for a, b in REPARTOS:
            d = suma(u * np.where(w, a, b)); f = base[et["desde 2018"]].std() / d[et["desde 2018"]].std(); r = dict(escenario=esc, reparto=f"{a}:{b}", contratos_acompanada=a * f, contratos_sola=b * f, **{f"sharpe {k}": sh(d[q]) for k, q in et.items()}, **{f"mejora {k}": sh(d[q]) - sh(base[q]) for k, q in et.items()})
            if esc == "DESC" and a != b: A = np.array([[sh(z[q]) for q in et.values()] for z in (suma(u * np.where(v, a, b)) for v in W)]); r |= {f"p {k}": (1 + (A[:, i] >= r[f"sharpe {k}"]).sum()) / (1 + SORTEOS) for i, k in enumerate(et)}
            F.append(r); pe = -suma((peor - np.minimum(u - X.u.to_numpy(), 0)) * np.where(w, a, b)) * f; pe = np.minimum(pe, d * f); z = resumen(d * f, ses); k = cuenta(d * f, pe, ses, .5 if esc == "DESC" else 1.0); Q.append(dict(escenario=esc, reparto=f"{a}:{b}", usd_mes=z["usd_mes"], caida=z["caida"], cuenta=k["cuenta_mitad"], pierde=k["pierde"]))
    F, Q = pd.DataFrame(F), pd.DataFrame(Q); F.round(4).to_csv(AQ / "REPARTO.csv", index=False); Q.round(3).to_csv(AQ / "CUENTA.csv", index=False); print(F.round(3).to_string()); print(Q.round(2).to_string())


if __name__ == "__main__": main(Path(sys.argv[1]))
