"""Segunda ronda: las dos reglas congeladas (cortos en líquidas). Uso: python -I R2_probar.py <tmp> <vistos|nuevos>
R1: corto en la ruptura del mínimo de los primeros 5 min (vela roja), stop 1 ATR, salida 15:59. R2: corto a las 09:36 si a las 09:35 cayó más
de 0,25 ATR desde la apertura, sin stop. Las dos: volumen medio >= 100 M USD, volumen relativo de 5 min >= 4, SSR (10 %) aplicada siempre.
Placebo: vender en el mismo momento todas las acciones de >= 100 M USD de ese día (cualquier volumen relativo) hasta el cierre."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detalle import ssr  # noqa: E402
from extraer import U  # noqa: E402
from medir import COL, Datos, cargar  # noqa: E402
from orb import operar  # noqa: E402
from R2_comun import costo, limite_ssr, resumen  # noqa: E402

AQUI = Path(__file__).resolve().parent


def unir(a, b):
    n0 = len(a["dia"]); return {k: (np.concatenate([a[k], b[k] + n0]) if k == "ip" else np.concatenate([a[k], b[k]])) for k in a}


def cargar_pref(tmp, pref, etf):
    """resúmenes de la segunda ronda; etf: True sólo ETF (con SPY, QQQ, IWM), False sólo acciones (SPY queda como índice)."""
    X, G, H, D, T, IP, P, n0 = [], [], [], [], [], [], [], 0
    for f in sorted(Path(tmp).glob(f"{pref}[0-9]*.npz")):
        z = np.load(f); tk = z["tk"].astype("U12"); ind = np.isin(tk, ["SPY", "QQQ", "IWM"])
        q = (z["etf"] | ind) if etf else (~z["etf"] | (tk == "SPY")); nue = np.cumsum(q) - 1 + n0; ip = z["ip"]; qi = q[ip]
        X.append(z["x"][q]); G.append(z["g"][q]); H.append(z["hh"][q]); D.append(z["dia"][q]); T.append(tk[q]); IP.append(nue[ip[qi]]); P.append(z["p"][qi]); n0 += int(q.sum())
    d = {c: v for c, v in zip(COL, np.concatenate(X).astype(np.float64).T)}
    d["g"], d["hh"], d["dia"], d["tk"], d["ip"], d["p"] = (np.concatenate(v) for v in (G, H, D, T, IP, P))
    prueba = np.array([k[:1] == "Z" and k[2:4] == "ZZ" for k in d["tk"]]); d["_indice"] = prueba if etf else prueba | (d["tk"] == "SPY")
    return d


def reglas(d, tarde=0, dvmin=100e6, rmin=4):
    D = Datos(d); base = (d["dv14"] >= dvmin) & (d["rv5"] >= rmin) & ~d["_indice"]; uni = (d["dv14"] >= 100e6) & ~d["_indice"]
    c = costo(d)[0]; r = D.ret(5, 390, 1 + tarde).astype(float)
    def media(x): v = uni & np.isfinite(x); return np.bincount(D.j[v], x[v], D.nd) / np.maximum(np.bincount(D.j[v], minlength=D.nd), 1)
    s = base & ((D.px(5) - 1) / d["atr"] < -0.25) & ~ssr(D, 5); mu = media(r)
    R2 = pd.DataFrame({"dia": d["dia"][s], "tk": d["tk"][s], "r": -r[s], "ex": -r[s] + mu[D.j[s]], "c": c[s], "dv14": d["dv14"][s], "m": 6})
    ip = d["ip"]; q = base[ip]; ip = ip[q]; p = 1 + d["p"][q].astype(np.float32) * np.float32(U)
    z = operar(p, (d["atr"] * d["ay"] / d["base"])[ip], 5, 1.0, False, tarde, 390, limite_ssr(d)[ip]); k = z[:, 0] < 0
    g5 = np.stack([media((D.px(390) / D.px(x) - 1).astype(float)) for x in range(0, 390, 5)], 1)
    m = z[k, 4].astype(int); rr = 1 - z[k, 2] / z[k, 1]; ii = ip[k]
    R1 = pd.DataFrame({"dia": d["dia"][ii], "tk": d["tk"][ii], "r": rr, "ex": rr + g5[D.j[ii], m // 5], "c": c[ii], "dv14": d["dv14"][ii], "m": m})
    prohibida = (R1.dia.between(20080919, 20081008), R2.dia.between(20080919, 20081008))       # veda de cortos en financieras
    return {"R1 corto ruptura": R1[~prohibida[0]], "R2 corto 09:36": R2[~prohibida[1]]}


def main():
    cual = sys.argv[2]
    d = unir(cargar(sys.argv[1], "eleccion", True), cargar(sys.argv[1], "reserva", True)) if cual == "vistos" else cargar_pref(sys.argv[1], "n_", False)
    F = []; print(cual, len(np.unique(d["dia"])), "días", d["dia"].min(), d["dia"].max())
    for tarde in (0, 1):
        for nom, o in reglas(d, tarde).items():
            cortes = {"todo": o.dia > 0}
            if cual == "nuevos": cortes |= {"2003-06": o.dia < 20070101, "2007-10": o.dia.between(20070101, 20100630), "2010-26": o.dia > 20100630}
            for t0, q in cortes.items():
                x = o[q]; f = resumen(nom + (" (1 min tarde)" if tarde else ""), x.dia.to_numpy(), x.r.to_numpy(), x.ex.to_numpy(), x.c.to_numpy(), {"tramo": t0})
                if f: g = x.groupby("dia").ex.mean().sort_values(); f["ex_sin10"] = 1e4 * g.iloc[:-10].mean()
                F.append(f)
            if not tarde and cual == "nuevos": o.assign(r=o.r.round(6), ex=o.ex.round(6), c=o.c.round(2)).to_csv(AQUI / f"R2_OPS_{nom[:2]}.csv", index=False)
    T = pd.DataFrame([f for f in F if f]).round(2); T.to_csv(AQUI / f"R2_T3_{cual.upper()}.csv", index=False)
    pd.set_option("display.width", 220); print(T.to_string(index=False))


if __name__ == "__main__":
    main()
