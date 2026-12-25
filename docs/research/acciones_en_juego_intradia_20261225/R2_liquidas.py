"""Segunda ronda, paso 1 (DESCRIPTIVO, datos ya vistos: elección + reserva): efecto por liquidez y volumen relativo, con costo por acción.
Uso: python -I R2_liquidas.py <tmp>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detalle import ssr  # noqa: E402
from extraer import U  # noqa: E402
from medir import Datos, cargar  # noqa: E402
from orb import operar  # noqa: E402
from R2_comun import TRAMOS, VOLREL, con_limite, costo, limite_ssr, resumen  # noqa: E402

AQUI = Path(__file__).resolve().parent


def main():
    a, b = cargar(sys.argv[1], "eleccion", True), cargar(sys.argv[1], "reserva", True); n0 = len(a["dia"])
    d = {k: (np.concatenate([a[k], b[k] + n0]) if k == "ip" else np.concatenate([a[k], b[k]])) for k in a}; del a, b
    c, s1, s2 = costo(d); rv = d["rv5"]; F = []; mal = d["_indice"]; lim = limite_ssr(d)
    print("costo mediano por tramo:", {f"{x/1e6:.0f}M": [round(float(np.median(z[(d['dv14'] >= x) & (d['dv14'] < y) & ~mal])), 1) for z in (c, s1, s2)] for x, y in TRAMOS})
    for k in ("AAPL", "MSFT", "F", "CMG"): print(k, {y: round(float(np.median(c[(d["tk"] == k) & (d["dia"] // 10000 == y)])), 1) for y in (2011, 2016, 2025) if ((d["tk"] == k) & (d["dia"] // 10000 == y)).any()}, end=" ")
    print()
    D = Datos(d); r = D.ret(5, 390, 1).astype(float); m0 = (D.px(5) - 1) / d["atr"]; prohibido = ssr(D, 5)
    tr = np.digitize(d["dv14"], [100e6, 300e6, 1e9]); clave = D.j * 4 + tr; v = np.isfinite(r) & ~mal
    mu = (np.bincount(clave[v], r[v], D.nd * 4) / np.maximum(np.bincount(clave[v], minlength=D.nd * 4), 1))[clave]
    # ruptura: sólo las que tienen recorrido por minuto (30 de más volumen relativo de cada día)
    # el resumen también guardó las 30 de más volumen a 15 y 30 min: ésas se sacan acá porque a las 09:35 no se sabían (sería futuro)
    pos = pd.Series(rv).groupby(d["dia"]).rank(ascending=False, method="first").to_numpy()
    ind = {d["dia"][i]: 1 + d["p"][q][3].astype(float) * U for q, i in enumerate(d["ip"]) if d["tk"][i] == "SPY"}
    q30 = pos[d["ip"]] <= 30; d["ip"], d["p"] = d["ip"][q30], d["p"][q30]
    ip = d["ip"]; p = 1 + d["p"].astype(np.float32) * np.float32(U); at = d["atr"] * d["ay"] / d["base"]
    z = {k: operar(p, at[ip], 5, 1.0, False, k, 390, lim[ip]) for k in (0, 1, 2, 3, 5, 10)}; zl = con_limite(p, at[ip], 5, 1.0, lim[ip])
    spy = np.array([ind[x][389] / ind[x][int(q)] - 1 if x in ind and np.isfinite(q) else np.nan for x, q in zip(d["dia"][ip], z[0][:, 4])])
    rb = z[0][:, 0] * (z[0][:, 2] / z[0][:, 1] - 1); eb = rb - z[0][:, 0] * spy; At = []
    tiene = np.zeros(len(rv), bool); tiene[ip] = True
    for (x, y) in TRAMOS:
        for (u, w) in VOLREL:
            q = (d["dv14"] >= x) & (d["dv14"] < y) & (rv >= u) & (rv < w) & ~mal; qi = q[ip]; ex = {"vol": f"{x/1e6:.0f}M", "vrel": f"{u}+"}
            for lado, nl in ((1, "largo"), (-1, "corto")):
                s = q & (m0 * lado > 0.25) & ~(prohibido & (lado < 0))
                F.append(resumen("seguir 09:36", d["dia"][s], lado * r[s], lado * (r - mu)[s], c[s], {**ex, "lado": nl}))
                s = qi & (z[0][:, 0] == lado)
                f = resumen("ruptura", d["dia"][ip][s], rb[s], eb[s], c[ip][s], {**ex, "lado": nl})
                if f: f["cubre"] = round(float(tiene[q].mean()), 2)
                F.append(f)
    T = pd.DataFrame([f for f in F if f]).round(1); T.to_csv(AQUI / "R2_T1_LIQUIDEZ.csv", index=False)
    pd.set_option("display.width", 220); print(T[(T.vrel != "4+")].sort_values(["var", "lado", "vrel", "vol"]).to_string(index=False))
    for x, y, nom in ((30e6, 300e6, "<300M"), (300e6, 1e15, ">300M")):
        q = ((d["dv14"] >= x) & (d["dv14"] < y) & (rv >= 2) & ~mal)[ip]
        for k, w in z.items():
            f = resumen(f"ruptura {k} min tarde", d["dia"][ip][q], (w[:, 0] * (w[:, 2] / w[:, 1] - 1))[q], (w[:, 0] * (w[:, 2] / w[:, 1] - 1))[q], c[ip][q], {"vol": nom}); At.append(f)
        lle = np.isfinite(zl[:, 1]); val = np.isfinite(zl[:, 0])
        At.append(resumen("límite en retroceso: llenadas", d["dia"][ip][q], zl[:, 1][q], zl[:, 1][q], c[ip][q], {"vol": nom}))
        At.append(resumen("las llenadas, si entraban en la ruptura", d["dia"][ip][q & lle], zl[:, 2][q & lle], zl[:, 2][q & lle], c[ip][q & lle], {"vol": nom}))
        At.append(resumen("las NO llenadas, si entraban en la ruptura", d["dia"][ip][q & val & ~lle], zl[:, 2][q & val & ~lle], zl[:, 2][q & val & ~lle], c[ip][q & val & ~lle], {"vol": nom}))
    A = pd.DataFrame([f for f in At if f]).round(1).drop(columns=["exceso", "t_e"]); A.to_csv(AQUI / "R2_T2_ATRASO_Y_LIMITE.csv", index=False); print(A.to_string(index=False))


if __name__ == "__main__":
    main()
