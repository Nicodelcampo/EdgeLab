"""K68: intrasesión — todo entra y sale el mismo día. T+R+Z en FundedNext Stellar 2-Step por tamaño de cuenta y de posición, sólo DESC desde 2020. Uso: medir.py CARPETA_T_R_Z"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).parent; sys.path.insert(0, str(AQUI.parent / "optimizar_intradia_20261228"))
from base import tablas  # noqa: E402
from stop_rz import peor_y_final  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.propfirm import cuenta as Q  # noqa: E402

PRECIOS = {6: 59.99, 15: 119.99, 25: 199.99, 50: 299.99, 100: 549.99, 200: 1099.99}; DESLIZ = .5; COMISION_RETIRO = .035
BASE = dict(objetivos=[.08, .05], dia=.05, total=.10, movil=False, min_dias=5, devuelve=True, tope_dia_objetivo=None, consistencia=None, retiro_max=None)
PAGO = {"cada 14 días": dict(retiro_min=.01, retiro_cada_dias=15, reparto=.8), "a pedido": dict(retiro_min=.02, retiro_cada_dias=1, reparto=.9)}


def plan(miles, pago="cada 14 días", **k):
    p = BASE | PAGO[pago] | dict(saldo=miles * 1000, precio=PRECIOS[miles]) | k; return p | dict(reparto=p["reparto"] * (1 - COMISION_RETIRO))


def una(p, lo, pl, semillas=(5, 77)):
    x = np.vstack([Q.correr(p, lo, pl, caminos=6000, dias=504, seed=s) for s in semillas]); c = x[:, 5] > 0
    return dict(cobra_3m=(c & (x[:, 5] <= 63)).mean(), cobra_12m=(c & (x[:, 5] <= 252)).mean(), caja_12m=x[:, 0].mean(), mediana_12m=np.median(x[:, 0]), pierde_12m=(x[:, 0] < 0).mean(), caja_24m=x[:, 1].mean(), pierde_24m=(x[:, 1] < 0).mean(), compra_24m=x[:, 2].mean())


def main():
    P, ab = {}, []
    for n, s, M, x in tablas(Path(sys.argv[1])):
        if n in ("T", "R", "Z"): x = x[x.fecha >= 20200101].reset_index(drop=True); u, q = peor_y_final(M, x, 0.0 if n == "T" else .4); ci = M.ultimo(960); hoy = ci[np.isfinite(ci) & M.pedidas()][-1]; P[n] = pd.DataFrame(dict(fecha=x.fecha, u=u, q=q, k=x.e / hoy, noti=(x.m0 - 360).between(595, 605))); ab.append(pd.DataFrame(dict(fecha=x.fecha, regla=n, m0=x.m0 - 360, y0=x.y0 - 360))); dias = M.ses[M.pedidas() & (M.ses >= 20200101)]
    ab = pd.concat(ab); assert all(a5_bloque(int(d)) == "DESC" for d in set(ab.fecha)); junto = lambda w: (np.maximum(w.m0.to_numpy()[:, None], w.m0.to_numpy()) < np.minimum(w.y0.to_numpy()[:, None], w.y0.to_numpy())).sum(1).max()
    j = ab.groupby("fecha")[["m0", "y0"]].apply(junto); print("días", len(dias), "ops", {k: len(v) for k, v in P.items()}, "abiertas a la vez", j.value_counts(normalize=True).round(3).to_dict()); print("entradas", ab.groupby("regla").m0.describe().round(0).to_string())
    for h in (510, 600, 840): print("entra o sale a 5 min de", h, round(((ab.m0 - h).abs() <= 5).mean(), 3), round(((ab.y0 - h).abs() <= 5).mean(), 3))
    fc = costos.friccion_rt_usd("MNQ", "base")

    def serie(puntos, f, hoy=True, noticias=0.):
        """Resultado y peor momento por día en USD de un micro (2 USD el punto), cambiando el costo de futuros por el del CFD, a `f` de la ventaja. `hoy`: cada movimiento llevado al precio actual del Nasdaq; si no, en los puntos de su día. `noticias`: parte de los días en que lo ganado entrando de 9:55 a 10:05 cuenta 40 %."""
        ct = 2 * (puntos + DESLIZ); p = lo = 0.0; az = np.random.default_rng(3)
        for x in P.values(): e = 1. if hoy else x.k; u = (x.u + fc) * e - ct; u = u.where(~(x.noti & (u > 0) & (az.random(len(u)) < noticias)), u * .4); q = (1 - f) * max(0., u.mean()); g = pd.DataFrame(dict(d=x.fecha, p=u - q, l=np.minimum((fc - x.q) * e - ct, 0) - q)).groupby("d").sum().reindex(dias, fill_value=0.); p, lo = p + g.p.to_numpy(), lo + g.l.to_numpy()
        return p, np.minimum(lo, np.minimum(p, 0))
    F = []; micros = (.15, .25, .35, .5, .75, 1.)
    for pts in (1.92, 4.): p, _ = serie(pts, 1.); print("spread", pts, "USD por mes de un micro", round(p.mean() * 21, 1), "por op", round(p.sum() / sum(map(len, P.values())), 2), "peor día", round(p.min()))
    def fila(mira, miles, k, pts=1.92, f=.5, pago="cada 14 días", hoy=True, noticias=0., **pk): p, l = serie(pts, f, hoy, noticias); z = k / 10000; F.append(dict(mira=mira, cuenta=miles, micros_10k=k, spread=pts, ventaja=f, pago=pago, peor_dia=(p.min() * z), **una(p * z, l * z, plan(miles, pago, **pk))))
    for k in micros:
        for f in (.5, 0.): fila("posición", 25, k, f=f); fila("posición, puntos de su día", 25, k, f=f, hoy=False)
    for m in PRECIOS: fila("tamaño", m, .25)
    for k in (.25, .5): fila("noticias 3 de 10 días", 25, k, noticias=.3); fila("spread 4 puntos", 25, k, pts=4.); fila("a pedido", 25, k, pago="a pedido", consistencia=.4)
    for pr in (0., 100., 400.): fila(f"misma cuenta a {pr:.0f} USD", 25, .25, precio=pr)
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "CUENTA.csv", index=False); pd.set_option("display.width", 260); print(F.round(3).to_string())


if __name__ == "__main__": main()
