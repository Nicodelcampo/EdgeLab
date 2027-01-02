"""¿Por qué la base da casi cero en divisas al contado? Paso a paso, de los tercios de la vuelta 3 a la regla de una entrada por día. Uso: divisas.py <reg.parquet>."""
# K68: no aplica — divisas al contado no tienen empalme; los futuros ya vienen ajustados.
import sys
import numpy as np, pandas as pd
from juntar import FX, RG, ts
FUT = ("ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "6E", "6B", "6J")
if __name__ == "__main__":
    R0 = pd.read_parquet(sys.argv[1]); R0 = R0[R0.h.between(0, 8) & R0.trab.notna() & R0.mov.notna() & R0.ampl.notna()]; L = []
    for nom, l in (("9 divisas al contado", FX), ("13 futuros", FUT), ("6E, 6B y 6J", ("6E", "6B", "6J"))):
        R = R0[R0.sym.isin(l)].sort_values(["sym", "dia", "h"]).reset_index(drop=True); R["v"] = R.bruto; R["trabp"] = np.nan; R["amp"] = np.nan; R["ampt"] = R.groupby("h").ampl.rank(pct=True)
        for _, i in R.groupby("sym").groups.items(): x = R.loc[i]; u = x.groupby("dia").trab.first(); R.loc[i, "trabp"] = x.dia.map(pd.Series(RG.previo(u), u.index)).to_numpy()
        for _, i in R.groupby(["sym", "h"]).groups.items(): R.loc[i, "amp"] = RG.previo(R.ampl[i])
        a = (R.tl <= 1 / 3) & (R.mov >= .5) & (R.ampt > 2 / 3); b = (R.trabp <= .33) & (R.mov >= .5) & (R.amp >= .67); c = (R.trabp <= .25) & (R.mov >= .5) & (R.amp >= .67)
        for n, x in (("tercios, todas las horas (vuelta 3)", R[a]), ("tercios, una por día", R[a].drop_duplicates(["sym", "dia"])), ("cortes causales, todas las horas", R[b]), ("cortes causales, una por día", R[b].drop_duplicates(["sym", "dia"])), ("base (25 %), todas las horas", R[c]), ("base (25 %), una por día", R[c].drop_duplicates(["sym", "dia"])), ("base, destrabado, una por día", R[(R.trabp > .25) & (R.mov >= .5) & (R.amp >= .67)].drop_duplicates(["sym", "dia"]))): im = x.dia // 10000 % 2 == 1; L.append(dict(mercados=nom, corte=n, ops=len(x), dias=x.dia.nunique(), bruto=x.v.mean(), t=ts(x), impar=x.v[im].mean(), par=x.v[~im].mean()))
    print(pd.DataFrame(L).round(3).to_string(index=False)); pd.DataFrame(L).round(4).to_csv(__import__("factores").AQ / "DIVISAS.csv", index=False)
