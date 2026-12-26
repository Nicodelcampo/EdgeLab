"""Cuánto corre cada movimiento después de entrar, en qué clase de mercado, de qué lado y con qué razones. Uso: anatomia.py MATRICES"""
# K68: ajusta — trabaja sobre las matrices de base.py, sin escalones de contrato.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import base as B, contextos as X, reglas as R
CASOS = dict(STOPS_VIEJOS=dict(n=20, edad=5), NOCHE_ATRAPADA=dict(noche=0.3, nivel="apertura"), ACUERDO_DE_CLASES=dict(minimo=0.4, votos=2), CIERRE_APALANCADOS=dict(ent="14:30", corte=0.67), COBERTURA_DIARIA=dict(ent="08:00"), SQUEEZE_COT=dict(n=20, corte=0.2), MARGEN=dict(ent="18:05", lado=0))
H = (5, 15, 30, 60, 120, 240, 420)

def una(x):
    nom, s = x; M = R.mk(s); t = R.REGLAS[nom][0](M, **CASOS[nom]).reset_index(drop=True); i = np.searchsorted(M.ses, t.fecha.to_numpy()); e = t.ent.to_numpy(int)
    for h in H: j = np.minimum(e + h, 959) - B.M0 - 1; t[f"h{h}"] = t.lado * (np.asarray(M.F[i, j], float) - t.pe) / t.u
    Z = X.razones(s, i, e, t.lado.to_numpy()); return pd.concat([t.assign(regla=nom), Z.add_prefix("z_")], axis=1)

if __name__ == "__main__":
    with Pool(4) as p: T = pd.concat(p.map(una, [(n, s) for n in CASOS for s in R.REGLAS[n][1]], chunksize=1), ignore_index=True)
    T["hoy"] = X.costo_hoy(T); T["clase_m"] = T.sym.map(lambda s: "IND" if s in B.INDICES + ("EMD", "NKD") else "MET" if s in B.METALES else "ENE" if s in B.ENERGIA else "BON" if s in B.BONOS else "FX"); pd.set_option("display.width", 250); T.to_pickle(sys.argv[2]); f = lambda x: f"{x:.3f}"
    print("Recorrido medio a favor, en ATR, según minutos desde la entrada (sin stop)"); E = T[T.clase == 1]; print(E.groupby("regla")[[f"h{h}" for h in H] + ["bruto", "costo", "hoy"]].mean().to_string(float_format=f)); print("control"); print(T[T.clase == 0].groupby("regla")[[f"h{h}" for h in H] + ["bruto"]].mean().to_string(float_format=f))
    g = E.groupby(["regla", "clase_m"]); print(pd.DataFrame(dict(n=g.size(), bruto=g.bruto.mean(), t=g.apply(lambda x: B.t_dia(x.bruto, x.fecha)), hoy=g.hoy.mean(), de18=g.apply(lambda x: x.bruto[x.fecha > 20180000].mean()))).to_string(float_format=f))
    g = E.groupby(["regla", "lado"]); print(pd.DataFrame(dict(n=g.size(), bruto=g.bruto.mean(), t=g.apply(lambda x: B.t_dia(x.bruto, x.fecha)))).unstack().to_string(float_format=f))
    K = [c for c in T if c.startswith("z_")]; print("t de la diferencia con y sin cada razón"); y = E.fecha // 10000; F = {}
    for r, d in E.groupby("regla"):
        for k in K:
            a, b = d[d[k]], d[~d[k]]; F.setdefault(k[2:], {})[r[:12]] = np.nan if min(len(a), len(b)) < 60 else (a.bruto.mean() - b.bruto.mean()) / np.hypot(a.bruto.mean() / B.t_dia(a.bruto, a.fecha), b.bruto.mean() / B.t_dia(b.bruto, b.fecha))
    print(pd.DataFrame(F).T.to_string(float_format=lambda x: f"{x:.1f}"))
