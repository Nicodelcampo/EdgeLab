"""K68: sin futuros. Junta los meses de bajar.py en matrices día x acción, corrige divisiones y calcula la desviación contra la media de 25. Uso: panel.py CARPETA nasdaqtraded.txt SALIDA.npz"""
import glob, sys
import numpy as np, pandas as pd
from edgelab.holdout import a5_bloque
RAT = np.array([1.5, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 100])
def mes(a, etf, elegidas=None):
    z = np.load(a); d = pd.DataFrame({x: z[x] for x in ("tk", "dia", "o", "h", "l", "c", "dv", "n")}); d["e"] = np.float32(np.nan); d["s"] = np.float32(np.nan); d.loc[z["fila"], "e"] = z["P"][:, 1]; d.loc[z["fila"], "s"] = z["P"][:, 8]          # 09:35 y 15:55
    return d[d.dv > 1.5e7][["tk", "dia", "n"]] if elegidas is None else d[d.tk.isin(elegidas) & (d.dv > 5e5)]
def matrices(carpeta, etf):
    A = sorted(glob.glob(carpeta + "/20????.npz")); T = pd.concat([mes(a, etf).assign(tk=lambda d: d.tk.astype(str)) for a in A]); spy = T[(T.tk == "SPY") & (T.n >= 380)]; dias = np.sort(spy.dia.unique()); q = T.groupby("tk").size(); nom = pd.Index(q.index[q >= 20]); nom = nom[(~nom.isin(etf) & ~nom.str.contains(r"^Z.{1,2}Z|TEST|\.T$")) | (nom == "SPY")].sort_values(); del T
    M = {x: np.full((len(dias), len(nom)), np.nan, np.float32) for x in ("o", "h", "l", "c", "dv", "e", "s")}
    for a in A:
        d = mes(a, etf, nom); d = d[d.dia.isin(dias)]; i, k = np.searchsorted(dias, d.dia), nom.get_indexer(d.tk)
        for x in M: M[x][i, k] = d[x]
    return dias, np.array(nom), M
def roll(x, n, minimo, tramo, f="mean"):
    y = np.full(x.shape, np.nan, np.float32)
    for t in np.unique(tramo): q = tramo == t; y[q] = getattr(pd.DataFrame(x[q]).rolling(n, min_periods=minimo), f)().to_numpy(np.float32)
    return y
def main():
    n = pd.read_csv(sys.argv[2], sep="|", dtype=str, keep_default_na=False); etf = set(n[n["ETF"] == "Y"]["Symbol"]) - {"SPY"}; dias, nom, M = matrices(sys.argv[1], etf); f = pd.to_datetime(pd.Series(dias).astype(str)); tramo = np.r_[0, np.cumsum(f.diff().dt.days.to_numpy()[1:] > 6)]; o, c, dv = M["o"], M["c"], M["dv"]
    with np.errstate(all="ignore"):
        ant = np.vstack([np.full((1, len(nom)), np.nan), c[:-1]]); malo = (abs(np.log(o / c)) > .5) & (abs(np.log(o / ant)) > .5) & (abs(np.log(c / ant)) < .25); o[malo] = ant[malo]; nuevo = np.r_[True, tramo[1:] != tramo[:-1]]; ant[nuevo] = np.nan; dvm = roll(dv, 25, 20, tramo); dvp = np.vstack([dvm[:1] * np.nan, dvm[:-1]]); dvp[nuevo] = np.nan; r = o / ant; g = np.fmax(r, 1 / r); cerca = np.zeros(r.shape, bool)
        for x in RAT: cerca |= abs(g / x - 1) < (.015 if x < 2 else .035)
        div = (abs(np.log(r)) > .35) & np.where(cerca, dv < 6 * dvp, dv < 3 * dvp); aj = np.where(div, np.log(r), 0.0); aj = np.nan_to_num(np.cumsum(aj, 0)); nmal = int(malo.sum()); del r, g, cerca, malo, dvm; lc = np.log(c) - aj; ca = np.exp(lc); med = roll(ca, 25, 25, tramo); dev = ca / med - 1
        ret = np.diff(lc, axis=0, prepend=np.nan); ret[nuevo] = np.nan; del ca, lc, med; vol = roll(ret, 60, 25, tramo, "std"); vp = np.vstack([np.full((5, len(nom)), np.nan), vol[:-5]]); vp[np.r_[[False] * 5, tramo[5:] != tramo[:-5]]] = np.nan; z = dev / (vp * 2.8)          # 2,8: desvío de (precio contra media de 25) por unidad de vol. diaria en un paseo al azar
        pm = roll(c, 25, 20, tramo); pmp = np.vstack([pm[:1] * np.nan, pm[:-1]]); uni = (dvp > 1e7) & (pmp > 5) & (c > 2) & np.isfinite(dev); uni[:, nom == "SPY"] = False
    desc = np.array([a5_bloque(int(d)) == "DESC" for d in dias]); print("aperturas malas", nmal, "dias", len(dias), "DESC", desc.sum(), "acciones", len(nom), "tramos", tramo[-1] + 1, "divisiones", int(div.sum()), "universo medio", uni.sum(1)[uni.any(1)].mean().round(0)); print("acciones por anio", pd.Series(uni.sum(1), dias // 10000).groupby(level=0).mean().round(0).to_dict())
    np.savez(sys.argv[3], dias=dias, nom=nom.astype("<U12"), tramo=tramo, desc=desc, uni=uni, dev=dev, z=z.astype(np.float32), aj=aj.astype(np.float32), dvp=dvp, div=div, **M)
if __name__ == "__main__": main()
