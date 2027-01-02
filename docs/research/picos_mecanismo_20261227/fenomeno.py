"""Vuelta 1: qué medida ordena lo que sigue. Uso: fenomeno.py <panel.parquet>. Cada medida va como lugar (0 a 1) dentro de su activo y hora."""
# K68: no aplica — usa el panel ya ajustado.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; ED = ("hoy", "1a5", "6a15", "16a40"); MET = ("GC", "SI")
FUT = ("ES", "NQ", "YM", "RTY", "EMD", "NKD", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J"); GR = {"14 futuros (decide)": FUT, "oro y plata": MET, "divisas contado": ("eurusd", "gbpusd", "usdjpy", "audusd", "nzdusd", "usdcad", "usdchf", "eurjpy", "eurgbp")}


def t(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return x.mean() / x.std() * len(x) ** .5 if len(x) > 15 else np.nan


def orientar(T, s):
    """Pone todo mirando hacia el lado s: `del` es adelante."""
    up = s > 0; e = lambda a, b: np.where(up, T[a], T[b]).astype("float32"); D = {}
    for k in ED:
        for d in ("cerca", "lejos"): D[f"stops del {k} {d}"] = e(f"techo_arr_{k}_{d}", f"piso_aba_{k}_{d}"); D[f"stops atrás {k} {d}"] = e(f"piso_aba_{k}_{d}", f"techo_arr_{k}_{d}"); D[f"rol del {k} {d}"] = e(f"piso_arr_{k}_{d}", f"techo_aba_{k}_{d}")
    for n, a, b in (("días distintos", "dias_arr", "dias_aba"), ("tiempo cerca", "tiempo_arr", "tiempo_aba"), ("tiempo lejos", "tiempo2_arr", "tiempo2_aba"), ("falta al extremo 5", "max5", "min5"), ("falta al extremo 15", "max15", "min15"), ("falta al extremo 40", "max40", "min40")): D[f"{n} del"] = e(a, b); D[f"{n} atrás"] = e(b, a)
    D["stops del 1 a 15"] = D["stops del 1a5 cerca"] + D["stops del 6a15 cerca"]; D["doble (mínimo de los dos)"] = np.minimum(D["stops del 1a5 cerca"], D["stops del 6a15 cerca"]); D["aire: cerca menos lejos"] = D["stops del 1 a 15"] - .5 * (D["stops del 1a5 lejos"] + D["stops del 6a15 lejos"])
    for k in ("noche", "h1", "h3", "ayer"): D[f"{k} a favor"] = (T[k] * s).astype("float32")
    for k in ("r1", "r5", "r15"): D[f"rango {k[1:]}"] = T[k].to_numpy()
    return pd.DataFrame(D, index=T.index)


def lugar(X, T): return X.groupby([T.sym, T.hora], observed=True).rank(pct=True).astype("float32") - .5


if __name__ == "__main__":
    pd.set_option("display.width", 230); pd.set_option("display.max_rows", 300); T = pd.read_parquet(sys.argv[1]); T = T[T.noche != 0].reset_index(drop=True); s = np.sign(T.noche).to_numpy(); X = orientar(T, s); L = lugar(X, T); sd = T.groupby(["sym", "hora"], observed=True).y.transform("std"); z = (T.y * s / sd).astype("float32"); T["yy"] = T.y * s; imp = T.dia // 10000 % 2 == 1; madr = T.hora <= 12; R = []
    for g, l in GR.items():
        for tr, q in (("19 a 07", madr), ("08 a 14", ~madr)):
            k = (T.sym.isin(l) & q).to_numpy(); d = T.dia[k]; W = L[k].mul(z[k], axis=0).groupby(d).mean() * 12; a = W.index // 10000 % 2 == 1; b = pd.Series(z[k]).groupby(d).mean(); R.append(dict(grupo=g, tramo=tr, medida="(seguir sin filtro)", t=t(b), impar=t(b[b.index // 10000 % 2 == 1]), par=t(b[b.index // 10000 % 2 == 0])))
            for c in W: R.append(dict(grupo=g, tramo=tr, medida=c, t=t(W[c]), impar=t(W[c][a]), par=t(W[c][~a])))
    R = pd.DataFrame(R); R.round(3).to_csv(AQ / "MEDIDAS.csv", index=False); P = R.pivot(index="medida", columns=["grupo", "tramo"], values="t"); i = R[(R.grupo == "14 futuros (decide)")].pivot(index="medida", columns="tramo", values=["impar", "par"]); P.columns = [f"{a[:6]} {b}" for a, b in P.columns]; i.columns = [f"14 {a} {b}" for a, b in i.columns]; print(P.join(i).round(1).sort_values("14 fut 19 a 07").to_string())
