"""Tanda 4: B a fondo. Definición, vecinos, rezagos, control de reversión propia del refugio, y pata corta en índices; C por épocas."""
import numpy as np, pandas as pd
import tanda2 as T, medir as M, senales_vol as Z, tanda3 as T3
a = T.a; X3 = pd.read_parquet(T.AQ / "R_SESIONES3.parquet"); T.X0 = pd.concat([T.X0[~T.X0.m.isin(["GC", "ZN", "ZB", "6J", "6E"])], X3], ignore_index=True); T._c.clear()
M.CAN.update({"REF4": ["GC", "ZN", "ZB", "6J"], "REF3": ["GC", "ZN", "6J"], "BONJ": ["ZN", "6J"]}); sh, mx = T.sh, T.mx; F = T3.F; F.clear(); add = T3.add; ER = T3.ER
R = {"9D30": a.vix9d_close / a.vix_close, "30_3M": a.vix_close / a.VIX3M, "VIX": a.vix_close, "VVIX": a.VVIX}
def D1(k="9D30", d=.05, w=6, u=.8, n=250):
    x = R[k]; q = Z.rango(x, n); p = mx(x, w); return ((mx(q, w) > u) & (np.log(x / p) < -d) & (np.log(sh(x, 1) / sh(p, 1)) >= -d)).astype(float).where(q.notna() & sh(p, 1).notna())
if __name__ == "__main__":
    B = D1(); z = lambda c, v, x: T.ses(c, v, x, False)
    add("BASE", "REF4", "S", z("REF4", "S", B), ER); add("BASE", "REF3", "S", z("REF3", "S", B)); add("BASE", "BONJ", "S", z("BONJ", "S", B)); add("BASE", "6J", "S", z("6J", "S", B), ER)
    for d in (.03, .04, .06, .08, .10): add(f"d{d}", "REF4", "S", z("REF4", "S", D1(d=d)))
    for w in (3, 4, 8, 10): add(f"w{w}", "REF4", "S", z("REF4", "S", D1(w=w)))
    for u in (.6, .7, .9): add(f"u{u}", "REF4", "S", z("REF4", "S", D1(u=u)))
    for k, d in (("30_3M", .05), ("VIX", .10), ("VVIX", .10), ("30_3M", .03), ("VIX", .06), ("VVIX", .06)): add(f"curva_{k}_{d}", "REF4", "S", z("REF4", "S", D1(k, d)))
    al = pd.concat({k: D1(k, .05 if k in ("9D30", "30_3M") else .1) for k in R}, axis=1); AL = al.max(axis=1).where(al["VIX"].notna()); add("ALGUNA", "REF4", "S", z("REF4", "S", AL), ER); A2 = al[["9D30", "30_3M"]].max(axis=1).where(al["9D30"].notna()); add("CURVA2", "REF4", "S", z("REF4", "S", A2), ER)
    for l in (1, 2, 3): add(f"rezago{l}", "REF4", "S", z("REF4", "S", sh(B, l)))
    for st in (.5, .75, 1.5, 0.0): add("BASE", "REF4", "S", z("REF4", "S", B), st=st)
    for v in ("G", "G1", "G12", "S1630", "L", "S20"): add("BASE", "REF4", v, z("REF4", v, B))
    P = pd.read_parquet(T.AQ / "_prev_refugio.parquet").pivot(index="fecha", columns="m", values="prev"); ix = pd.concat({s: pd.read_parquet(T.AQ / f"_prev_{s}.parquet").set_index("fecha").ret_prev for s in ("ES", "NQ", "YM")}, axis=1).mean(axis=1)
    zz = (P[["GC", "ZN", "ZB", "6J"]] / P[["GC", "ZN", "ZB", "6J"]].rolling(120, min_periods=60).std().shift(1)).mean(axis=1); s = z("REF4", "S", B); zz = zz.reindex(s.index); ixs = ix.reindex(s.index); q = Z.rango(zz); qi = Z.rango(ixs)
    print("víspera en días B: refugio z medio", zz[s > 0].mean().round(3), "pct", q[s > 0].mean().round(2), "| índices ret", (ixs[s > 0].mean() * 100).round(2), "%, pct", qi[s > 0].mean().round(2))
    for c in (.1, .2, .3): add(f"CTRL_refugio_cayó{c}", "REF4", "S", (q < c).astype(float).where(q.notna() & s.notna())); add(f"CTRL_indice_subió{c}", "REF4", "S", (qi > 1 - c).astype(float).where(qi.notna() & s.notna()))
    add("CTRL_ambos.3_sin_B", "REF4", "S", ((q < .35) & (qi > .65) & (s == 0)).astype(float).where(q.notna() & qi.notna() & s.notna()))
    add("B_refugio_cayó", "REF4", "S", ((s > 0) & (q < .4)).astype(float).where(s.notna())); add("B_refugio_no_cayó", "REF4", "S", ((s > 0) & (q >= .4)).astype(float).where(s.notna()))
    i = z("IDX4", "S", B); add("BASE_corto", "IDX4", "S", -i, ER); add("BASE_corto", "IDX4", "R", -z("IDX4", "R", B)); add("BASE_corto_ALGUNA", "IDX4", "S", -z("IDX4", "S", AL))
    g = (Z.rango(a.gvz_close) > .8).astype(float).where(Z.rango(a.gvz_close).notna()); add("GVZ_.8", "IDX4", "S", z("IDX4", "S", g), (None, (2008, 2012), (2012, 2016), (2016, 2020), (2020, 2024), (2024, 2027)))
    D = pd.DataFrame(F); D.round(4).to_csv(T.AQ / "TANDA4.csv", index=False); pd.set_option("display.width", 250); print(len(D)); print(D.round(3).to_string())
