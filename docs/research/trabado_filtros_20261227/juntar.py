"""Cuatro condiciones juntas: futuros, divisas al contado que no eligieron nada, y azar. Uso: juntar.py <fac.parquet> <reg.parquet> <panel> <divisas> <cot leg.csv> <salida>."""
# K68: no aplica — futuros ya calculados; divisas al contado no tienen empalme.
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
import factores as K, tablero as TB
from factores import AQ, G, E, SIGNO
import regla as RG
GRU = {"sale del rango": ("más allá del medio de ayer", "fuera del rango de ayer", "falta al extremo de 15"), "empuje propio": ("se mueve más que los demás", "eficiencia de la noche", "3 horas a favor"), "sin miedo nuevo": ("cambio del VIX",), "lugar para entrar": ("especuladores cargados",)}
FX = {"eurusd": ("099741", 1), "gbpusd": ("096742", 1), "usdjpy": ("097741", -1), "audusd": ("232741", 1), "nzdusd": ("112741", 1), "usdcad": ("090741", -1), "usdchf": ("092741", -1), "eurjpy": (None, 1), "eurgbp": (None, 1)}


def ts(x, c="v"): s = x[c].groupby(x.dia).sum(); return s.sum() / np.sqrt((s ** 2).sum()) if len(s) > 15 else np.nan


def condiciones(q, minimo=40):
    """Cada grupo: promedio de lugares causales de sus factores, y 1 si supera la mediana de lo anterior del mismo activo."""
    q = q.sort_values(["sym", "dia"]).reset_index(drop=True)
    for g, l in GRU.items():
        p = np.full(len(q), np.nan)
        for _, i in q.groupby("sym").groups.items(): p[i] = np.mean([RG.previo(q.loc[i, c] * SIGNO[c], minimo) for c in l], axis=0)
        q["p " + g] = p; q[g] = 0.
        for _, i in q.groupby("sym").groups.items(): z = pd.Series(p[i]); m = z.expanding(minimo).median().shift(1); q.loc[i, g] = np.where(z.isna() | m.isna(), np.nan, (z >= m) * 1.)
    q["n"] = q[list(GRU)].sum(axis=1, min_count=4); return q


def divisa(a):
    s, q, pan, dv = a; q = q.reset_index(drop=True); ses, O, H, L, C, u, _, ct = G.divisa(s, dv); f = np.searchsorted(ses, q.dia); g = q.g.to_numpy(float); F = pd.DataFrame(C).ffill(axis=1).to_numpy(); b = G.HOR[q.hora]; px = F[f, b - 1]; T = pd.read_parquet(pan, filters=[("sym", "==", s)]); T["sym"] = s; T = q[["dia", "hora"]].merge(T, on=["dia", "hora"], how="left"); dh, dl = np.nanmax(H, 1), np.nanmin(L, 1); y = f - 1; U = u[f]; ef = np.full(len(q), np.nan)
    for t in range(len(q)): z = np.r_[F[f[t], 1:b[t]][::15], px[t]]; ef[t] = abs(z[-1] - z[0]) / np.nansum(np.abs(np.diff(z)))
    q["eficiencia de la noche"] = ef; q["3 horas a favor"] = (T.h3 * g).to_numpy(); q["más allá del medio de ayer"] = g * (px - (dh + dl)[y] / 2) / U; q["fuera del rango de ayer"] = g * (px - np.where(g > 0, dh[y], dl[y])) / U; q["falta al extremo de 15"] = np.where(g > 0, T.max15, T.min15); return q


def resumen(q, c, tit):
    q = q[q.n.notna()].assign(v=lambda z: z[c]); im = q.dia // 10000 % 2 == 1; R = [dict(caso=k, ops=len(x), media=x.v.mean(), t=ts(x), impar=x.v[im[x.index]].mean(), par=x.v[~im[x.index]].mean(), desde2020=x.v[x.dia > 20200101].mean()) for k, x in [("todas", q), *[(f"{i} condiciones", q[q.n == i]) for i in range(5)], ("0 a 2", q[q.n <= 2]), ("2 o más", q[q.n >= 2]), ("3 o 4", q[q.n >= 3])]]; e = q.v - q.groupby("sym").v.transform("mean"); w = q.assign(v=e * (q.n - q.groupby("sym").n.transform("mean"))); print(f"\n{tit}: pendiente por condición t {ts(w):.2f}"); print(pd.DataFrame(R).round(4).to_string(index=False)); return R


if __name__ == "__main__":
    pd.set_option("display.width", 230); Q = pd.read_parquet(sys.argv[1]).sort_values(["sym", "dia", "h"]); un = lambda a, m, p: Q[(Q.trabp <= a) & (Q.mov >= 1 - m) & (Q.amp >= 1 - p)].drop_duplicates(["sym", "dia"]); T = []
    R = pd.read_parquet(sys.argv[2]); R = R[R.sym.isin(FX) & R.h.between(0, 8) & R.trab.notna() & R.mov.notna() & R.ampl.notna()].sort_values(["sym", "dia", "h"]).reset_index(drop=True)
    for _, i in R.groupby("sym").groups.items(): x = R.loc[i]; u = x.groupby("dia").trab.first(); R.loc[i, "trabp"] = x.dia.map(pd.Series(RG.previo(u), u.index)).to_numpy()
    for _, i in R.groupby(["sym", "h"]).groups.items(): R.loc[i, "amp"] = RG.previo(R.ampl[i])
    fu = R; R = R[(R.trabp <= .5) & (R.mov >= .33) & (R.amp >= .33)].copy(); R["se mueve más que los demás"] = R.mov - R.ampl
    with Pool(4) as p: R = pd.concat(p.map(divisa, [(s, q, sys.argv[3], sys.argv[4]) for s, q in R.groupby("sym")]), ignore_index=True)
    K.COD.update({s: c for s, (c, _) in FX.items() if c}); d, k = K.externos(R, sys.argv[5]); R = R.merge(d[["dia", "f", "cambio del VIX"]], on="dia", how="left"); R["f"] = R.f.astype("datetime64[ns]"); R = pd.merge_asof(R.sort_values("f"), k.sort_values("f"), on="f", by="sym", tolerance=pd.Timedelta(days=21)); R["especuladores cargados"] = (R.cot * R.g * R.sym.map({s: v for s, (_, v) in FX.items()})).fillna(0.); R = R.sort_values(["sym", "dia", "h"])
    for tit, x, c in (("DIVISAS AL CONTADO, amplia, bruto (decide)", R[(R.trabp <= .33) & (R.mov >= .33) & (R.amp >= .5)].drop_duplicates(["sym", "dia"]), "bruto"), ("DIVISAS AL CONTADO, base, bruto", R[(R.trabp <= .25) & (R.mov >= .5) & (R.amp >= .67)].drop_duplicates(["sym", "dia"]), "bruto"), ("FUTUROS, amplia, neto", un(.33, .67, .5), "n0.5"), ("FUTUROS, base, neto", un(.25, .5, .33), "n0.5"), ("FUTUROS, muy amplia (50/67/67), neto", un(.5, .67, .67), "n0.5")):
        x = condiciones(x); T += [dict(muestra=tit, **r) for r in resumen(x, c, tit)]; x["v"] = x[c] - x.groupby("sym")[c].transform("mean"); print("cada una:", {g: (round(x.v[x[g] == 1].mean() - x.v[x[g] == 0].mean(), 3), round(ts(x.assign(v=x.v * (x[g] - .5))), 1)) for g in GRU}, "| 3 o 4 sin ella (2 de 3 o más):", {g: round(x[c][x[[h for h in GRU if h != g]].sum(axis=1, min_count=3) >= 2].mean(), 3) for g in GRU})
        if tit.startswith("FUTUROS, base"): x.to_parquet(sys.argv[6]);
        if tit.startswith("FUTUROS, amplia"): x.to_parquet(sys.argv[6] + ".amplia")
    pd.DataFrame(T).round(4).to_csv(AQ / "CONDICIONES.csv", index=False)
