"""IBS10 (compra indice que cerro en el 10 % bajo) segun lo que hicieron OTROS mercados la vispera / la noche; y que indice comprar. Contraste: diferencia si/no, permutando la condicion entre dias de IBS."""
import json, numpy as np, pandas as pd
from base import *
from edgelab.sdk.stats import bh_fdr
IX = ("ES", "NQ", "YM", "RTY"); A = {s: leer(s) for s in (*IX, "ZN", "ZB", "6J", "HG", "CL", "GC", "6E", "NKD")}; rng = np.random.default_rng(9); RES = {}; me = np.unique(MES)
def dia(s): m = A[s]; c = m.L[:, g("15:45")]; d = np.where(m.limpia, c - previo(m, c), np.nan); return previo(m, d / desvio(d))
def noche(s): m = A[s]; d = np.where(m.limpia, r(m, "18:15", "09:15"), np.nan); return d / desvio(d)
def pata(a, b):
    R, E, R0 = [], [], []
    for s in IX:
        m = A[s]; pr = previo(m, m.P[:, g("15:45")]); y = (m.P[:, g(b)] - m.P[:, g(a)]) / m.atr; c = m.costo * m.P[:, g("12:00")] / m.atr * (1.4 if a == "18:30" else 1); x = previo(m, m.ibs); ok = m.limpia & np.isfinite(y) & np.isfinite(x); R.append(np.where(ok, y - c, np.nan)); E.append(ok & (x < .10)); R0.append(x)
    return np.array(R), np.array(E), np.array(R0)
for a, b in (("18:30", "15:45"), ("09:30", "15:45")):
    R, E, X = pata(a, b); act = E.any(0); d = np.where(E, np.nan_to_num(R), 0).sum(0) / 4; pod = np.where(act, d * 4 / np.maximum(E.sum(0), 1), np.nan)
    base = medir(d, act, True); RES[f"{a} IBS10 base"] = base
    cond = {f"{s} {n}": (z > 0) if q else (z < 0) for s in ("ZN", "ZB", "6J", "HG", "CL", "GC", "6E") for n, q in (("vispera arriba", 1), ("vispera abajo", 0)) for z in (dia(s),)}
    if a == "09:30": cond |= {f"{s} noche {n}": (z > 0) if q else (z < 0) for s in ("ZN", "6J", "HG", "CL", "NKD") for n, q in (("arriba", 1), ("abajo", 0)) for z in (noche(s),)}
    cond["bono arriba y yen arriba"] = (dia("ZN") > 0) & (dia("6J") > 0); cond["bono abajo y dolar arriba"] = (dia("ZN") < 0) & (dia("6E") < 0); cond["1-2 indices con IBS"] = E.sum(0) <= 2; cond["3-4 indices con IBS"] = E.sum(0) >= 3
    for k, c in cond.items():
        if k.startswith("ZB") : c = c & np.isfinite(dia("ZB"))
        s = act & c; x = medir(d, s, True); v = pod[act]; cc = c[act]; dif = np.nanmean(v[cc]) - np.nanmean(v[~cc]); pl = np.array([np.nanmean(v[w]) - np.nanmean(v[~w]) for w in (rng.permutation(cc) for _ in range(1000))]); x["dif"] = round(float(dif), 3); x["p_dif"] = round(float((1 + (np.abs(pl) >= abs(dif)).sum()) / 1001), 3); RES[f"{a} {k}"] = x
    # que indice: el mas debil/fuerte entre los que dan senal, riesgo entero en uno
    W = np.where(E, X, np.nan)
    for k, f in (("solo el de IBS mas bajo", np.nanargmin), ("solo el de IBS menos bajo", np.nanargmax)):
        i = np.zeros(N, int); i[act] = f(W[:, act], axis=0); p1 = np.where(act, np.nan_to_num(R)[i, np.arange(N)], 0); RES[f"{a} {k}"] = medir(p1, act, True)
    u = np.where(act, np.nan_to_num(pod), 0); RES[f"{a} repartido entre los activos"] = medir(u, act, True)
    noib = ~act & np.isfinite(R).any(0); 
    for k, z in (("bono arriba", dia("ZN") > 0), ("bono abajo", dia("ZN") < 0)): RES[f"{a} SIN IBS, {k}"] = medir(np.nanmean(np.where(np.isfinite(R), R, np.nan), 0), noib & z, True)
K = [k for k in RES if "p_dif" in RES[k]]; 
for k, q in zip(K, bh_fdr([RES[k]["p_dif"] for k in K])[1]): RES[k]["q_dif"] = round(float(q), 2)
json.dump(RES, open(AQUI / "ibs_cruzado.json", "w"), indent=0); pd.set_option("display.width", 220); print(len(RES)); print(pd.DataFrame(RES).T.to_string())
