"""Las finalistas juntas, todas en su versión base y con el mismo peso, sin elegir. Uso: canasta.py V2.pkl"""
import pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import base as B
FIN = ("STOPS_FRESCOS", "ACUERDO_FRESCO", "NOCHE_ATRAPADA_FRESCA", "CIERRE_CONFIRMADO", "SQUEEZE_FRESCO", "IMAN_DE_STOPS")


def linea(n, d, meses):
    d = d.sort_index(); x = d.to_numpy(); c = np.r_[0, x.cumsum()]; y = d.groupby(d.index // 10000).sum(); return dict(canasta=n, dias=len(x), por_mes=len(x) / meses, media=x.mean(), t=x.mean() / x.std(ddof=1) * len(x) ** .5, gana=(x > 0).mean(), peor=x.min(), max_dd=(np.maximum.accumulate(c) - c).max(), total=x.sum(), anios=f"{(y > 0).sum()}/{len(y)}", sin10=np.sort(x)[:-10].sum())


if __name__ == "__main__":
    A = pickle.load(open(sys.argv[1], "rb")); G = {n: (lambda T: T[(T.celda == 0) & (T.clase == 1)])(A[n]) for n in FIN}; F = []
    # una unidad de riesgo por regla y día: se reparte entre los mercados que avisan ese día
    for col in ("costo", "hoy"):
        P = {n: (T.bruto - T[col]).groupby(T.fecha).mean() for n, T in G.items()}
        for nom, L in (("las seis", FIN), *((f"sin {n}", [k for k in FIN if k != n]) for n in FIN)):
            for desde in (20060101, 20180101, 20200101): d = pd.concat([P[n] for n in L]).groupby(level=0).sum(); d = d[d.index >= desde]; me = len(np.unique(np.concatenate([t.fecha.to_numpy() // 100 for t in G.values()])[np.concatenate([t.fecha.to_numpy() for t in G.values()]) >= desde])); F.append(dict(col=col, desde=desde // 10000, **linea(nom, d, me)))
    pd.set_option("display.width", 250); F = pd.DataFrame(F); print(F[(F.canasta == "las seis") | (F.desde == 2006)].to_string(index=False, float_format="%.3f")); d = pd.concat(P.values()).groupby(level=0).sum(); print(d.groupby(d.index // 10000).agg(["sum", "size"]).T.round(1).to_string()); d.to_csv(Path(__file__).parent / "SERIE_CANASTA.csv", header=["neto_atr"], float_format="%.4f")
