"""¿Picos o mercado trabado? Duelo y ventanas. Uso: trabado.py <panel> <matrices> <divisas> <salida>."""
# K68: ajusta — series diarias de las matrices con el salto de contrato quitado.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import fenomeno as E, panel as G
VEN = (5, 10, 15, 20, 30, 40, 60)


def diario(a):
    """Por sesión, con las sesiones anteriores solamente: rango/ATR, eficiencia, desplazamiento y tamaño de los días."""
    s, d, dv = a
    if s in G.FUT: M = G.B.Mkt(s, Path(d)); ses, H, L, C, u, ct = M.ses, *(np.asarray(z, float) for z in (M.H, M.L, M.C)), M.u, M.cont
    else: ses, _, H, L, C, u, _, ct = G.divisa(s, dv)
    with np.errstate(all="ignore"): h, l = np.nanmax(H, 1), np.nanmin(L, 1)
    c = pd.DataFrame(C).ffill(axis=1).to_numpy()[:, -1]; g = np.cumsum(~ct); f = lambda x: pd.Series(x).groupby(g); D = dict(dia=ses, sym=s); dc = f(c).diff().abs().to_numpy()
    for n in VEN:
        mx = f(h).transform(lambda y: y.rolling(n).max().shift(1)).to_numpy(); mn = f(l).transform(lambda y: y.rolling(n).min().shift(1)).to_numpy(); ca = f(dc).transform(lambda y: y.rolling(n).sum().shift(1)).to_numpy(); ne = f(c).transform(lambda y: y.shift(1) - y.shift(n + 1)).to_numpy(); D[f"rango{n}"] = (mx - mn) / u; D[f"efic{n}"] = np.abs(ne) / ca; D[f"desp{n}"] = ne / u
    r = f(h - l); D["dias5"] = r.transform(lambda y: y.rolling(5).mean().shift(1)).to_numpy() / u; D["volu"] = u / f(u).transform(lambda y: y.rolling(120, min_periods=60).mean()).to_numpy(); return pd.DataFrame(D)


def duelo(L, z, T, k, a, b):
    """t por día de `a` sacándole `b` (recta por activo y hora sobre los lugares)."""
    k = k & L[a].notna().to_numpy() & L[b].notna().to_numpy(); q = L.loc[k, [a, b]]; r = [T.sym[k], T.hora[k]]; bb = q[b] - q[b].groupby(r, observed=True).transform("mean"); aa = q[a] - q[a].groupby(r, observed=True).transform("mean"); be = (aa * bb).groupby(r, observed=True).transform("mean") / (bb * bb).groupby(r, observed=True).transform("mean"); return E.t((((aa - be * bb) * z[k]).groupby(T.dia[k]).mean()))


if __name__ == "__main__":
    pd.set_option("display.width", 230); pd.set_option("display.max_rows", 200)
    with Pool(4) as p: X = pd.concat(p.map(diario, [(s, *sys.argv[2:4]) for s in (*G.FUT, *G.DIV)]), ignore_index=True)
    X[X.columns.difference(["dia", "sym"])] = X[X.columns.difference(["dia", "sym"])].astype("float32"); X.to_parquet(sys.argv[4]); T = pd.read_parquet(sys.argv[1]); T["sym"] = T.sym.astype(str); T = T[(T.noche != 0) & (T.hora <= 12)].reset_index(drop=True); s = np.sign(T.noche).to_numpy(); V = E.orientar(T, s); Y = T[["dia", "sym"]].merge(X, on=["dia", "sym"], how="left")
    for n in VEN: V[f"rango {n}s"] = Y[f"rango{n}"]; V[f"eficiencia {n}s"] = Y[f"efic{n}"]; V[f"venía a favor {n}s"] = Y[f"desp{n}"] * s
    V["días recientes chicos (5/20)"] = Y.dias5; V["volatilidad contra 120 días"] = Y.volu; L = E.lugar(V, T); sd = T.groupby(["sym", "hora"]).y.transform("std"); z = (T.y * s / sd).astype("float32"); R = []; im = T.dia // 10000 % 2 == 1
    PI = ["stops del 6a15 cerca", "stops atrás 6a15 cerca", "stops atrás 6a15 lejos", "doble (mínimo de los dos)", "tiempo cerca atrás", "tiempo lejos atrás", "días distintos del"]
    for g, l in E.GR.items():
        k = T.sym.isin(l).to_numpy(); W = L[k].mul(z[k], axis=0).groupby(T.dia[k]).mean(); a = W.index // 10000 % 2 == 1
        for c in V.columns[V.columns.str.contains(r"\ds$|recientes|volatilidad")]: R.append(dict(grupo=g, medida=c, t=E.t(W[c]), impar=E.t(W[c][a]), par=E.t(W[c][~a])))
        print("\nDuelo en", g); print(pd.DataFrame([dict(pico=c, solo=E.t(W[c]), pico_sin_trabado=duelo(L, z, T, k, c, "rango 15s"), trabado_sin_pico=duelo(L, z, T, k, "rango 15s", c)) for c in PI]).round(1).to_string(index=False))
    R = pd.DataFrame(R); R.round(3).to_csv(AQ / "VENTANAS.csv", index=False) if (AQ := E.AQ) else None; print(R.pivot(index="medida", columns="grupo", values=["t", "impar", "par"]).round(1).to_string())
