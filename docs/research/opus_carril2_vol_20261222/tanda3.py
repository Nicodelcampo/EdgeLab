"""Tanda 3: contraste de A (curva 9D/30D a la apertura) y B (refugio tras descompresión): épocas, mercados no mirados, entradas tardías, lados, stops."""
import numpy as np, pandas as pd
import tanda2 as T, medir as M, senales_vol as Z
from edgelab.sdk.stats import bh_fdr
a = T.a; X1 = T.X0; X2 = pd.read_parquet(T.AQ / "R_SESIONES2.parquet"); T.X0 = pd.concat([X1.astype({"m": str, "v": str}), X2[~((X2.v == "R") & (X2.st != .5) & (X2.m != "EMD"))]], ignore_index=True); T._c.clear()
M.CAN.update({"EMD": ["EMD"], "IDX5": ["ES", "NQ", "YM", "RTY", "EMD"], "ES+NQ": ["ES", "NQ"], "SI": ["SI"], "6J": ["6J"], "6E": ["6E"], "HG": ["HG"], **{s: [s] for s in ("ES", "NQ", "YM", "RTY", "ZN", "ZB")}})
F = []
def add(nom, can, v, s, eras=(None,), **k):
    for e in eras:
        z = s if e is None else s[(s.index >= e[0] * 10000) & (s.index < e[1] * 10000)]; o = None if z is None else T.regla(can, v, z, **k)
        if o: F.append(dict(nom=nom + (f"_st{k['st']}" if "st" in k else ""), era="todo" if e is None else f"{e[0]}-{e[1]-1}", can=can, v=v, **o))
ER = (None, (2011, 2014), (2014, 2018), (2018, 2022), (2022, 2027)); sh = T.sh
ro = np.log(a.vix9d_open / a.vix_open); rc = sh(np.log(a.vix9d_close / a.vix_close), 1); d = Z.rango(ro - rc)
def LS(can, v, c): q = T.ses(can, v, d, True); return ((q < c) * 1. - (q > 1 - c)).where(q.notna())
def CR(can, v): z = pd.concat([T.ses(can, v, ro, True), T.ses(can, v, rc, True)], axis=1); return (((z[0] < 0) & (z[1] >= 0)) * 1. - ((z[0] >= 0) & (z[1] < 0))).where(z.notna().all(axis=1))
if __name__ == "__main__":
    for nom, g in (("CRUCE", CR), ("9D30_.10", lambda c, v: LS(c, v, .1)), ("9D30_.15", lambda c, v: LS(c, v, .15))):
        add(nom, "IDX4", "R", g("IDX4", "R"), ER)
        for v in ("T", "T30", "T1130", "R12", "R14", "TA", "R1630"): add(nom, "IDX4", v, g("IDX4", v))
        for m in ("ES", "NQ", "YM", "RTY", "EMD"): add(nom, m, "R", g(m, "R"), (None, (2022, 2027)))
        for st in (0.5, 0.0): add(nom, "IDX4", "R", g("IDX4", "R"), st=st)
        s = g("IDX4", "R"); add(nom + "_L", "IDX4", "R", s.clip(lower=0)); add(nom + "_C", "IDX4", "R", s.clip(upper=0))
    x = a.vix9d_close / a.vix_close; q = Z.rango(x); p5 = T.mx(x, 6); D1 = ((T.mx(q, 6) > .8) & (np.log(x / p5) < -.05) & (np.log(sh(x, 1) / sh(p5, 1)) >= -.05)).astype(float).where(q.notna() & sh(p5, 1).notna())
    add("D1_9D30_.05", "REFUGIO", "S", T.ses("REFUGIO", "S", D1, False), ER)
    for m in ("GC", "ZN", "ZB", "SI", "6J", "6E", "HG"): add("D1_9D30_.05", m, "S", T.ses(m, "S", D1, False))
    for v in ("G", "R", "L"): add("D1_9D30_.05", "REFUGIO", v, T.ses("REFUGIO", v, D1, False))
    # control B: caída fuerte del VIX sin mirar la curva, y subida del índice (¿es sólo el rebote?)
    dv = Z.rango(np.log(a.vix_close / sh(a.vix_close, 1))); y = ((dv < .1).astype(float)).where(dv.notna()); add("CTRL_VIX_cae10", "REFUGIO", "S", T.ses("REFUGIO", "S", y, False))
    dv = Z.rango(np.log(x / sh(x, 1))); y = ((dv < .1).astype(float)).where(dv.notna()); add("CTRL_9D30_cae10", "REFUGIO", "S", T.ses("REFUGIO", "S", y, False))
    D = pd.DataFrame(F); D.round(4).to_csv(T.AQ / "TANDA3.csv", index=False); pd.set_option("display.width", 250); print(len(D)); print(D.round(3).to_string())
    o = a[["vix9d_open", "vix9d_close", "vix_open"]]; print("9D open==prev close", (a.vix9d_open == sh(a.vix9d_close, 1)).groupby(a.index.year).mean().round(3).to_dict()); print("9D open==hi/lo", ((a.vix9d_open == a.vix9d_high) | (a.vix9d_open == a.vix9d_low)).groupby(a.index.year).mean().round(2).to_dict(), "open==close", (a.vix9d_open == a.vix9d_close).groupby(a.index.year).mean().round(2).to_dict())
