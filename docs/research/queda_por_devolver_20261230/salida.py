"""K68: ajusta — matrices de base.py; entra y sale en la misma sesión. Salir a los 60, 120 o 180 minutos en vez de las 15:55. Uso: salida.py MATRICES, después de medir.py y momentum.py (usa queda.pkl y momentum6.pkl). Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; _s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
PLAZOS = (0, 60, 120, 180); FIN = 955


def sharpe(x): return x.mean() / x.std(ddof=1) * (len(x) / x.index.map(lambda f: f // 10000).nunique()) ** .5


def principal(d):
    A = pd.read_pickle(d / "queda.pkl").rename(columns={"fam": "regla"}).assign(mitad="devuelven", ent=571, stop=50.); E = pd.read_pickle(d / "momentum6.pkl"); E = E[E.clase == 1].assign(mitad="siguen", stop=.5)
    X = pd.concat([A[["mitad", "regla", "sym", "fecha", "lado", "ent", "stop"]], E[["mitad", "regla", "sym", "fecha", "lado", "ent", "stop"]]], ignore_index=True); L = []
    for (s, st), x in X.groupby(["sym", "stop"]):
        M = B.Mkt(s, d); i = np.searchsorted(M.ses, x.fecha.to_numpy())
        for p in PLAZOS:
            z = np.minimum(x.ent.to_numpy(int) + p, FIN) if p else np.full(len(x), FIN); T = B.operar(M, i, x.ent.to_numpy(int), z, x.lado.to_numpy(), st); assert M.ok[i].all() and (x.fecha.to_numpy()[T.index] == T.fecha).all()
            L.append(T.assign(regla=x.regla.to_numpy()[T.index], mitad=x.mitad.to_numpy()[T.index], plazo=p))
    T = pd.concat(L, ignore_index=True); n = len(T); T["neto"] = T.bruto - T.costo; T = T[T.groupby(["regla", "sym", "fecha", "lado"]).plazo.transform("nunique") == len(PLAZOS)]; print("sin alguna de las salidas (medio horario):", n - len(T), "de", n); F = []; az = np.random.default_rng(30); print(T[T.plazo == 0].groupby("regla").neto.mean().round(4).to_dict())
    for k, x in [*((f"MITAD {m}", y.assign(q=y.regla)) for m, y in T.groupby("mitad")), *T.groupby("regla")]:
        D = x.groupby(["plazo", "regla", "fecha"]).neto.mean().groupby(["plazo", "fecha"]).mean().unstack("plazo"); a = D.index // 10000; r = dict(que=k, dias=len(D))
        for p in PLAZOS: r |= {f"neto_{p}": D[p].mean(), f"sh_{p}": sharpe(D[p])}
        if k.startswith("MITAD"):
            V = pd.concat([D.loc[a == y, max(PLAZOS, key=lambda p: B.t_dia(D.loc[a != y, p], pd.Series(D.index[a != y], D.index[a != y])))] for y in np.unique(a)]); m = D.index // 100; U = np.unique(m); J = {u: np.flatnonzero(m == u) for u in U}; v, o = V.to_numpy(), D[0].to_numpy(); f = lambda z: z.mean() / z.std()
            S = [(lambda j: f(v[j]) > f(o[j]))(np.concatenate([J[U[(c + h) % len(U)]] for c in az.integers(0, len(U), len(U) // 3) for h in range(3)])) for _ in range(2000)]; r |= dict(sh_afuera=sharpe(V), sorteos_a_favor=float(np.mean(S)))
        F.append(r)
    F = pd.DataFrame(F).round(4); F.to_csv(AQ / "TABLA_SALIDA.csv", index=False); pd.set_option("display.width", 260); print(F.round(3).to_string())


if __name__ == "__main__": principal(Path(sys.argv[1]))
