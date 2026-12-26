"""Doce reglas de LISTA.md sobre DESC. Señal por sesión y mercado; entrada y salida a la apertura del minuto. Uso: PYTHONPATH=. python reglas.py <salida.pkl>
K68: excluye las sesiones de empalme; K61: lo de la víspera pasa por `previo` o `_de_la_vispera`."""
import sys, gc
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import senales as Q

COSTO = dict(ES="MES", NQ="MNQ", YM="MYM", RTY="M2K", CL="MCL")
IND = ("ES", "NQ", "YM", "RTY"); OTROS = ("CL", "NG", "ZN", "ZB", "6E", "6B")  # 6J: el archivo no está en esta máquina
m_ = Q.minuto


def senales(M):
    """{(regla, variante): (lado por sesión, minuto de entrada, minuto de salida)}; la variante 0 es la central."""
    n = len(M.ses); u = Q.ancho_sesion(M); P = lambda m: M.primera(M.O, m, 5); C = lambda m, a=-360: M.ultimo(m, max(a, m - 30))
    vix = Q._cboe()["vix_close"].dropna(); v = Q._de_la_vispera(M, vix); rv = Q._de_la_vispera(M, vix / vix.rolling(10).mean()); dv = Q._de_la_vispera(M, vix.pct_change())
    c16 = M.ultimo(960, 900); cv = M.previo(c16); D = {}
    if M.sym in IND:
        z = Q.ibs_bajo_con_miedo(M); miedo = Q.panico(M)["activa"] | (M.previo(z["activa"].astype(float)) == 1); miedo = miedo.astype(float)
        for i, (a, b) in enumerate((("14:00", "15:30"), ("13:00", "15:30"), ("14:30", "15:30"), ("14:00", "15:55"))): D["01 TARDE_MIEDO", i] = miedo, m_(a), m_(b)
        for i, (a, b) in enumerate((("18:05", "03:00"), ("18:30", "03:00"), ("20:00", "03:00"), ("18:05", "09:25"))): D["02 NOCHE_MIEDO", i] = miedo, m_(a), m_(b)
        o = P(570); r14 = (C(840) - o) / u
        for i, (x, y) in enumerate(((.4, 1.1), (.25, 1.1), (.55, 1.1), (.4, 1.0))): D["03 TARDE_CAIDA_HOY", i] = ((r14 < -x) & (rv > y)) * 1., 841, 955
        c = pd.Series(c16); tr = Q._por_tramo(M); med = M.previo(c.groupby(tr).transform(lambda x: x.rolling(10, min_periods=10).mean()).to_numpy()); gap = (o - cv) / u
        for i, (g, y, b) in enumerate(((.15, 20, 955), (.05, 20, 955), (.25, 20, 955), (.15, 20, 720), (.15, 25, 955))): D["04 SUBA_EN_BAJISTA", i] = -1. * ((v > y) & (cv < med) & (gap > g)), 571, b
        for i, (g, t) in enumerate(((.2, 630), (.1, 630), (.35, 630), (.2, 600), (.2, 660))): d = (C(t) - o) / u; D["05 HUECO_RECHAZADO_IND", i] = np.sign(d) * ((abs(gap) > g) & (d * np.sign(gap) < -.1)), t + 1, 955
        hn, ln = M.rango(-360, 570); lado = np.where(ln > cv, -1., np.where(hn < cv, 1., 0.))
        for i, (g, b) in enumerate(((.15, 630), (.3, 630), (.05, 630), (.15, 720))): D["07 INVENTARIO_NOCHE", i] = lado * (abs(gap) > g), 571, b
        x = Q._de_la_vispera(M, Q._opciones_diarias()["pcr_30"].dropna()); q = Q._rango_previo(x, 252)
        for i, (k, a, b) in enumerate(((.2, 571, 955), (.1, 571, 955), (.3, 571, 955), (.2, 571, 720), (.2, -355, 955))): D["08 COMPLACENCIA", i] = -1. * ((q <= k) & (rv < 1)), a, b
        d = (C(600) - o) / u
        for i, (k, y, b) in enumerate(((.2, 1.1, 955), (.1, 1.1, 955), (.3, 1.1, 955), (.2, 1.0, 955), (.2, 1.1, 720))): D["11 MAÑANA_CON_MIEDO", i] = -np.sign(d) * ((abs(d) > k) & (rv > y)), 601, b
    else:
        en = M.sym in ("CL", "NG"); ab, fin, liq = (540, 865, 870) if en else (500, 895, 900); o = P(ab); cl = M.previo(M.ultimo(liq, liq - 30)); gap = (o - cl) / u
        for i, (g, k) in enumerate(((.2, 60), (.1, 60), (.35, 60), (.2, 30), (.2, 90))): d = (C(ab + k) - o) / u; D["06 HUECO_RECHAZADO_OTROS", i] = np.sign(d) * ((abs(gap) > g) & (d * np.sign(gap) < -.1)), ab + k + 1, fin
        if M.sym in ("6J", "ZN", "ZB"):
            for i, (k, a) in enumerate(((.08, -330), (.05, -330), (.15, -330), (.08, 571))): D["09 VENDER_REFUGIO", i] = -1. * (dv > k), a, 955
        for i, (k, w) in enumerate(((.1, 20), (.06, 20), (.15, 20), (.1, 30))): d = M.previo((M.ultimo(liq, liq - 10) - P(liq - w)) / u); D["10 DEVUELVE_LIQUIDACION", i] = -np.sign(d) * (abs(d) > k), ab + 1, fin
        if en:
            nn = (o - P(-355)) / u; d = (C(600) - o) / u
            for i, k in enumerate((.15, .1, .25)): D["12 ENERGIA_1H", i] = np.sign(d) * ((abs(nn) > k) & (abs(d) > k) & (nn * d > 0)), 601, fin
    return D, u


def medir(M):
    D, u = senales(M); k = costos.friccion_rt_puntos(COSTO.get(M.sym, M.sym)); ka = costos.friccion_rt_puntos(COSTO.get(M.sym, M.sym), "adverso"); ok = M.contigua & ~M.empalme & (u > 0); F = {}
    for (r, i), (s, a, b) in D.items():
        g = (M.primera(M.O, b, 5) - M.primera(M.O, a, 5)) / u; g1 = (M.primera(M.O, b, 5) - M.primera(M.O, a + 1, 5)) / u; g[~ok] = np.nan; g1[~ok] = np.nan
        F[r, i] = pd.DataFrame(dict(s=np.nan_to_num(np.asarray(s, float)), g=g, g1=g1, c=k / u, ca=ka / u), index=M.ses).assign(m=M.sym)
    return F


if __name__ == "__main__":
    Z = {}
    for s in IND + OTROS:
        M = Q.cargar(s)
        for k, d in medir(M).items(): Z.setdefault(k, {})[s] = d
        del M; gc.collect(); print(s, flush=True)
    pd.to_pickle(Z, sys.argv[1])
