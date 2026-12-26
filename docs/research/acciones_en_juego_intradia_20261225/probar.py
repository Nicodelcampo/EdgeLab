"""Lee las tres reglas de CONGELADAS.md. Uso: python -I probar.py <tmp> <eleccion|reserva> [salida.csv]"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detalle import linea, regla  # noqa: E402
from extraer import U  # noqa: E402
from medir import Datos, cargar, t  # noqa: E402
from orb import operar  # noqa: E402


def reglas(D):
    a = regla(D, 5, -1, 6, 0.25, 5), D.ret(5, 390, 1), -1
    c = regla(D, 60, 1, 8, 0.0, 10), D.ret(60, 390, 1), 1
    return {"A corto t5": a, "C largo t60": c}


def ruptura(d, n=5, f=1.0, rv="rv5", K=20, tarde=0, fin=390, sin_ssr=False, filtro=None):
    """regla B: devuelve operaciones con retorno bruto (peor orden). filtro: máscara por fila aplicada DESPUÉS de elegir las K."""
    ip = d["ip"]; q = ~d["_indice"][ip]; ip = ip[q]; p = 1 + d["p"][q].astype(np.float32) * np.float32(U)
    r = d[rv][ip]; dia = d["dia"][ip]; pos = pd.DataFrame({"d": dia, "r": r}).groupby("d").r.rank(ascending=False, method="first").to_numpy()
    lim = np.where(np.nan_to_num(d["ret_ay"]) <= -0.10, np.inf, 0.9 * d["ay"] / d["base"])[ip] if sin_ssr else np.full(len(ip), -1.0)
    z = operar(p, (d["atr"] * d["ay"] / d["base"])[ip], n, f, False, tarde, fin, lim); s = (pos <= K) & (r >= 1) & np.isfinite(z[:, 0])
    if filtro is not None: s &= filtro[ip]
    spy = {k: i for i, k in enumerate(d["ip"]) if d["tk"][k] == "SPY"}; cs = {d["dia"][k]: 1 + d["p"][i][3].astype(float) * U for k, i in spy.items()}
    m = z[s, 4].astype(int); mer = np.array([cs[x][min(fin - 1, 389)] / cs[x][j] - 1 if x in cs else np.nan for x, j in zip(dia[s], m)])
    return pd.DataFrame({"dia": dia[s], "tk": d["tk"][ip][s], "lado": z[s, 0], "precio": d["base"][ip][s] * z[s, 1], "dv14": d["dv14"][ip][s], "r": z[s, 0] * (z[s, 2] / z[s, 1] - 1), "mercado": z[s, 0] * mer, "min": m})


def main():
    d = cargar(sys.argv[1], sys.argv[2], minuto=True); D = Datos(d); F = []
    for nom, (sel, r, lado) in reglas(D).items(): F.append(linea(nom, D, sel, r, lado))
    o = ruptura(d); g = o.groupby("dia")[["r", "mercado"]].mean(); b = g.r.to_numpy(); e = (g.r - g.mercado).to_numpy(); a = g.index.to_numpy() // 10000
    an = pd.Series(e).groupby(a).mean()
    x = {"var": "B ruptura 5m", "ops": len(o), "dias": len(g), "bruto": 1e4 * b.mean(), "exceso": 1e4 * e.mean(), "t_e": t(e), "por_op": 1e4 * o.r.mean(),
         "mediana": 1e4 * o.r.median(), "gana": 100 * (o.r > 0).mean(), "ex_10_16": 1e4 * e[a < 2017].mean(), "ex_17_25": 1e4 * e[a >= 2017].mean(),
         "anios_pos": f"{(an > 0).sum()}/{len(an)}", "ex_sin10": 1e4 * np.sort(e)[::-1][10:].mean()}
    for c in (10, 20, 30): x[f"b{c}"] = 1e4 * b.mean() - c; x[f"t{c}"] = t(b - c / 1e4)
    F.insert(1, x); T = pd.DataFrame(F).round(2)
    if len(sys.argv) > 3: T.to_csv(sys.argv[3], index=False)
    pd.set_option("display.width", 260); print(D.nd, "días", D.dias[0], D.dias[-1]); print(T.to_string(index=False))


if __name__ == "__main__":
    main()
