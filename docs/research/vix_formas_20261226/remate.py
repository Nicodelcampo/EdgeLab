"""Remate de las dos formas que quedaron: el VIX baja de 20 (todos los mercados) y tres subas seguidas (índices). Sólo DESC. K68: excluye — motor de fichas."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent)); import mapa as P  # noqa: E402
from mapa import S, t  # noqa: E402


def linea(n, y): a = y.index.year; print(f"{n:42s} días {len(y):4d} neto {y.mean():+.3f} t {t(y.to_numpy()):5.2f} | ≤2012 {y[a <= 2012].mean():+.3f} 13-19 {y[(a > 2012) & (a < 2020)].mean():+.3f} 2020+ {y[a >= 2020].mean():+.3f} | sin 5 mejores {np.sort(y)[:-5].mean():+.3f}")


def main():
    with ProcessPoolExecutor(3) as p: L = pd.concat(p.map(P.largos, sum(P.GRUPOS.values(), [])))
    L["fd"] = pd.to_datetime(L.previa.astype(int).astype(str)); L["g"] = L.sym.map({m: g for g, q in P.GRUPOS.items() for m in q}); L["y"] = L.b - L.c; v = S._cboe().vix_close.dropna(); v.index = pd.to_datetime(v.index); rng = np.random.default_rng(5)
    A = L[L.v == "todo"]; G = A.groupby(["fd", "g"]).y.mean().unstack(); C = G.drop(columns=["bonos", "yen"]).mean(axis=1); I = G["indices"]
    for u in (16, 17, 18, 19, 20, 21, 22, 24, 26): q = v.index[(v < u) & (v.shift(1) >= u)]; linea(f"baja de {u}: canasta de riesgo", C[C.index.isin(q)].dropna())
    q = v.index[(v < 20) & (v.shift(1) >= 20)]; [linea(f"baja de 20: {g}", G[g][G.index.isin(q)].dropna()) for g in G]
    r = v.pct_change(); m = v.index[(r < -.05) & (v < 25) & (v > 15) & ~v.index.isin(q)]; linea("control: baja 5 % o más sin cruzar 20", C[C.index.isin(m)].dropna())
    b = np.asarray((v < 20) & (v.shift(1) >= 20)); real = C[C.index.isin(q)].mean(); z = [C[C.index.isin(v.index[np.roll(b, int(k))])].mean() for k in rng.integers(250, len(v) - 250, 2000)]; print("p contra fechas corridas", (1 + (np.array(z) >= real).sum()) / 2001)
    for n in (2, 3, 4): q3 = v.index[pd.concat([(r.shift(k) > 0) for k in range(n)], axis=1).all(axis=1)]; linea(f"{n} subas del VIX: índices", I[I.index.isin(q3)].dropna())
    e = A[A.sym == "ES"].set_index("fd"); q3 = v.index[(r > 0) & (r.shift(1) > 0) & (r.shift(2) > 0)]; y = I[I.index.isin(q3)].dropna(); O = {}
    for i in ("PANICO", "IBS_CON_MIEDO", "NOCHE_ARRIBA_CON_MIEDO", "PRIMA_QQQ", "SKEW25"): O[i] = set(pd.read_csv(P.ROOT / f"docs/estrategias/{i}.csv.gz").sesion.astype(int))
    ses = e.f.reindex(y.index); ya = ses.isin(set().union(*O.values())).to_numpy(); print("solape con las compras de miedo", {i: round(ses.isin(s).mean(), 2) for i, s in O.items()}); linea("3 subas, ya avisadas por otra", y[ya]); linea("3 subas, sin otro aviso", y[~ya])


if __name__ == "__main__": main()
