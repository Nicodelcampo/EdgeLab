"""Qué valdría «llega parejo» en T y ORB_NQ: reparto del tamaño a igual desvío y potencia de una lectura, con la diferencia entera, a la mitad y a un tercio. Sólo DESC. Uso: uso.py MATRICES CARPETA_GRUPO -> USO.csv"""
# K68: ajusta — matrices de base.py; las operaciones ya excluyen los empalmes. RECORRIDO: motivo
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
from indagar import B, medidas  # noqa: E402
from acompanada import dolares  # noqa: E402
from grupo import CORTE, cuenta, diferencia, resumen, tablas  # noqa: E402
SIEMPRE = .0329                                                # neto por operación de T y ORB_NQ en REP y HOLDOUT, ya publicado (acompanadas_rep_holdout_20261228)

if __name__ == "__main__":
    W = B.Mkt("NQ", Path(sys.argv[1])); T = {n: (M, x) for n, s, M, x in tablas(Path(sys.argv[2])) if n in ("T", "ORB_NQ")}; M = T["T"][0]; ses = M.ses[M.pedidas()]; ci = M.ultimo(960); hoy = ci[np.isfinite(ci) & M.pedidas()][-1]; X = []
    for n, (_, x) in T.items():
        r = medidas(W, x); u, p = dolares(M, x, "MNQ", 2); X.append(pd.DataFrame(dict(regla=n, fecha=x.fecha.to_numpy(), w=((r.mov > 0) & (r.g60 == 1) & (r.e60 == 1) & (r.v50 == 1)).to_numpy(), u=u, p=p, neto=(x.b - x.costo).to_numpy(), rango=x.a.to_numpy() * 2 * hoy / x.e.to_numpy())))
    X = pd.concat(X, ignore_index=True); w = X.w.to_numpy(); dia = np.searchsorted(ses, X.fecha); suma = lambda v: np.bincount(dia, v, len(ses)); d0 = X.neto[w].mean() - X.neto[~w].mean(); c = w.mean(); F = []; k = ses >= CORTE; sh = lambda d: d.mean() / d.std() * 252 ** .5
    for esc, q in (("DESC", None), ("diferencia entera", 1.0), ("la mitad", .5), ("un tercio", 1 / 3), ("nada", 0.0)):
        cor = 0.0 if q is None else (np.where(w, SIEMPRE + (1 - c) * d0 * q - X.neto[w].mean(), SIEMPRE - c * d0 * q - X.neto[~w].mean()) * X.rango).to_numpy(); u = X.u.to_numpy() + cor; base = suma(u)
        for a, b in ((1, 1), (1.25, .75), (1.5, .5), (1, 0)):
            z = suma(u * np.where(w, a, b)); f = base[k].std() / z[k].std(); pe = np.minimum(-suma((X.p.to_numpy() - np.minimum(cor, 0)) * np.where(w, a, b)) * f, z * f); r = resumen(z * f, ses); j = cuenta(z * f, pe, ses, .5 if q is None else 1.0); F.append(dict(escenario=esc, reparto=f"{a}:{b}", sharpe=sh(z), sharpe_18=sh(z[k]), dias_mes=r["dias_mes"], usd_mes=r["usd_mes"], caida=r["caida"], cuenta=j["cuenta_mitad"], pierde=j["pierde"]))
    F = pd.DataFrame(F); F.round(3).to_csv(AQ / "USO.csv", index=False); print(F.round(2).to_string()); b, t = diferencia(X.neto.to_numpy(), w, X.fecha.to_numpy(), X.regla.to_numpy()); e = b / t * (len(X) / 2620) ** .5; r = np.random.default_rng(1).normal(size=200000); print("diferencia", round(b, 4), "error en 2.620 operaciones", round(e, 4), "potencia al 5 %", {n: round(float((q * b / e + r > 1.645).mean()), 2) for n, q in (("entera", 1), ("mitad", .5), ("tercio", 1 / 3))}, "parte pareja", round(c, 2))
