"""Detalle de la candidata (familia 6): seguir la dirección temprana en acciones en juego, con la regla SSR para las ventas en corto.
Uso: python -I detalle.py <tmp> eleccion [salida.csv]
SSR (Rule 201): si la acción cayó 10 % o más contra el cierre previo, hoy o ayer, no se puede vender en corto contra el bid. Se excluye."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from medir import Datos, cargar, spread, t  # noqa: E402

RV = {5: "rv5", 15: "rv15", 30: "rv30"}


def ssr(D, te):
    d = D.d; mn = np.fmin.reduce([D.px(x) for x in range(0, te + 1, 5)] + [D.px(te, 1)])
    ay = np.fmin(np.nan_to_num(d["ret_ay"]), 0)
    return ((1 + d["gap"]) * mn - 1 <= -0.10) | (ay <= -0.10)


def regla(D, te, lado, rmin, mn, K, gap=None, sin_ssr=True, rmax=np.inf):
    d = D.d; rv = d[RV.get(te, "rv60")]; m = (D.px(te) - 1) * lado / d["atr"]
    ok = (rv >= rmin) & (rv < rmax) & (m > mn)
    if sin_ssr and lado < 0: ok &= ~ssr(D, te)
    if gap == "favor": ok &= d["gap"] * lado / d["atr"] > 0.5
    if gap == "contra": ok &= d["gap"] * lado / d["atr"] < -0.5
    if gap == "chico": ok &= np.abs(d["gap"]) / d["atr"] <= 0.5
    return D.top(rv, ok, K)


def linea(nom, D, sel, r, lado):
    dia, b, e, n = D.serie(sel, r, lado)
    if len(dia) < 30: return None
    a = dia // 10000; an = pd.Series(e).groupby(a).mean(); s = sel & np.isfinite(r); v = (r * lado)[s]
    o = {"var": nom, "ops": int(n.sum()), "dias": len(dia), "bruto": 1e4 * b.mean(), "exceso": 1e4 * e.mean(), "t_e": t(e), "por_op": 1e4 * v.mean(),
         "mediana": 1e4 * np.median(v), "gana": (v > 0).mean() * 100, "ex_10_16": 1e4 * e[a < 2017].mean(), "ex_17_25": 1e4 * e[a >= 2017].mean(),
         "anios_pos": f"{(an > 0).sum()}/{len(an)}", "ex_sin10": 1e4 * np.sort(e)[::-1][10:].mean(), "esp1": spread(D.d["s1"][s]), "esp2": spread(D.d["s2"][s])}
    for c in (10, 20, 30): o[f"b{c}"] = 1e4 * b.mean() - c; o[f"t{c}"] = t(b - c / 1e4)
    return o


def main():
    D = Datos(cargar(sys.argv[1], sys.argv[2])); F = []
    def add(nom, sel, r, lado): F.append(linea(nom, D, sel, r, lado))
    for te in (5, 15, 30):
        for q in (False, True): add(f"corto t{te} rv4 m.25 K5 sin_ssr={q}", regla(D, te, -1, 4, 0.25, 5, sin_ssr=q), D.ret(te, 390, 1), -1)
    for te in (5, 15):
        r = D.ret(te, 390, 1)
        for rm in (2, 3, 4, 6, 10): add(f"corto t{te} rv{rm} m.25 K5", regla(D, te, -1, rm, 0.25, 5), r, -1)
        for a, b in ((2, 4), (4, 8), (8, 999)): add(f"corto t{te} rv{a}-{b} m.25 todas", regla(D, te, -1, a, 0.25, 999, rmax=b), r, -1)
        for mn in (0, 0.1, 0.4, 0.6): add(f"corto t{te} rv4 m{mn} K5", regla(D, te, -1, 4, mn, 5), r, -1)
        for g in ("favor", "contra", "chico"): add(f"corto t{te} rv4 m.25 K5 gap_{g}", regla(D, te, -1, 4, 0.25, 5, gap=g), r, -1)
        add(f"corto t{te} rv4 m.25 K5 dos_min_tarde", regla(D, te, -1, 4, 0.25, 5), D.ret(te, 390, 2), -1)
        for s in (60, 120, 180, 270, 330, 360, 385): add(f"corto t{te} rv4 m.25 K5 sale{s}", regla(D, te, -1, 4, 0.25, 5), D.ret(te, s, 1), -1)
    for te in (5, 15, 30, 60, 90):
        for rm in (4, 10): add(f"largo t{te} rv{rm} m.25 K5", regla(D, te, 1, rm, 0.25, 5), D.ret(te, 390, 1), 1)
    for te in (60, 90):
        for g in ("favor", "contra", "chico"): add(f"largo t{te} rv6 m.25 K5 gap_{g}", regla(D, te, 1, 6, 0.25, 5, gap=g), D.ret(te, 390, 1), 1)
    T = pd.DataFrame([f for f in F if f]).round(2)
    if len(sys.argv) > 3: T.to_csv(sys.argv[3], index=False)
    pd.set_option("display.width", 260); print(len(T)); print(T.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
