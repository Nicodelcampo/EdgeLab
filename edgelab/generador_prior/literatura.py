"""Mecanismos de literatura NATIVOS de una clase (no transferencias), medidos en su canasta de la misma clase.

SUBASTA_TESORO (Lou, Yan y Zhang 2013, «Anticipated and Repeated Shocks in Liquid Markets», RFS 26(8)): los precios de los Tesoros
bajan antes de cada subasta y se recuperan después, porque los intermediarios con capital limitado absorben una oferta previsible y
piden un descuento que se cierra cuando la colocan. Clase: tasas; canasta ZN y ZB. Versión de alta frecuencia (ronda 2 del generador:
la potencia sube con los eventos por mes, no con la canasta): cada racha de subastas nominales de cupón (2 a 30 años) en días hábiles
seguidos es un evento; se opera la ventana de 24 h antes de la primera (corto) y la de 24 h después de la última (largo), con el precio
de las 13:00 de Nueva York (cierre de la vela de las 12:59, antes del resultado). Pre-registro:
docs/research/literatura_subasta_tesoro_20261211/PREREGISTRO.md.
K68: excluye — toda ventana cuya sesión de salida tiene posible empalme de roll (`transferir.sesiones_con_roll`) queda fuera.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.generador_prior.transferir import _consecutivas, fecha_operativa, filtrar_desc, peso_vol, sesiones_con_roll, vol20

CANASTA = ("ZN", "ZB")
CALENDARIO = "docs/research/literatura_subasta_tesoro_20261211/SUBASTAS_TESORO_CUPON.csv"
HORA = 1259                                   # vela de las 12:59 NY: su cierre es el precio de las 13:00, antes del resultado de la subasta
PIERNAS = {"SUBASTA_PRE_CORTO": -1.0, "SUBASTA_POST_LARGO": +1.0}
LEJOS = 2                                     # el placebo no toca ninguna sesión a 2 días hábiles o menos de una subasta


def rachas(fechas) -> list:
    """[(primera, última)] de las rachas de subastas en días hábiles seguidos (YYYYMMDD int)."""
    f = np.array(sorted({pd.Timestamp(str(x)).strftime("%Y-%m-%d") for x in fechas}), dtype="datetime64[D]")
    if not len(f): return []
    corte = np.r_[True, np.busday_count(f[:-1], f[1:]) > 1]; out = []
    for k in range(len(f)):
        if corte[k]: out.append([f[k], f[k]])
        else: out[-1][1] = f[k]
    a = lambda d: int(str(d).replace("-", ""))
    return [(a(x), a(y)) for x, y in out]


def cerca_de_subasta(fechas, lejos=None) -> set:
    lejos = LEJOS if lejos is None else lejos
    f = np.array(sorted({pd.Timestamp(str(x)).strftime("%Y-%m-%d") for x in fechas}), dtype="datetime64[D]"); out = set()
    for k in range(-lejos, lejos + 1):
        out |= {int(str(d).replace("-", "")) for d in np.busday_offset(f, k, roll="forward")}
    return out


def fin_de_mes(fecha: int, ultimos: int = 3) -> bool:
    """¿La sesión está entre los últimos `ultimos` días hábiles del mes? (choque con el rebalanceo de fin de mes de los Tesoros)."""
    d = np.datetime64(pd.Timestamp(str(fecha)).strftime("%Y-%m-%d"), "D")
    fin = np.datetime64(pd.Timestamp(str(fecha)).to_period("M").end_time.strftime("%Y-%m-%d"), "D")
    return int(np.busday_count(d, fin + np.timedelta64(1, "D"))) <= ultimos


def panel_1300(M: pd.DataFrame, simbolo: str, sesiones_desc: set) -> pd.DataFrame:
    """Panel por sesión DESC: `px_1300` = cierre de la última vela entre 12:30 y 12:59 NY de la sesión (NaN si no hay); `cierre` = último
    cierre entre 9:30 y 16:00 (para el vol20), como `transferir.panel_horario`."""
    M = filtrar_desc(M, sesiones_desc); hh = M.index.hour * 100 + M.index.minute; f = fecha_operativa(M.index); c = M["c"].to_numpy()
    m13 = (hh >= 1230) & (hh <= HORA); mc = (hh >= 930) & (hh <= 1600)
    P = pd.DataFrame(dict(px_1300=pd.Series(c[m13]).groupby(f[m13]).last(), cierre=pd.Series(c[mc]).groupby(f[mc]).last()))
    P = P.dropna(subset=["cierre"]).rename_axis("fecha").reset_index()
    P["bloque"] = "DESC"; P["consec"] = _consecutivas(P["fecha"].to_numpy(), sesiones_desc)
    P["roll"] = P["fecha"].isin(sesiones_con_roll(M, simbolo))
    return P


def eventos_subasta(P: pd.DataFrame, subastas, pierna: str, fric_pts: float) -> pd.DataFrame:
    """Ventanas de 24 h, de las 13:00 de la sesión i a las 13:00 de la sesión i+1 (consecutivas, DESC, sin roll en i+1).
    SUBASTA_PRE_CORTO: i+1 = primera subasta de cada racha (corto). SUBASTA_POST_LARGO: i = última subasta de la racha (largo).
    Placebo: la misma ventana y el mismo lado con i e i+1 a más de LEJOS días hábiles de toda subasta. `fin_mes`: la sesión de salida
    está en los últimos 3 días hábiles del mes."""
    P = P.reset_index(drop=True); v = vol20(P); f = P["fecha"].to_numpy().astype(int); lado = PIERNAS[pierna]
    pos = {d: k for k, d in enumerate(f)}; R = rachas(subastas); cerca = cerca_de_subasta(subastas)
    inicio = [pos[a] - 1 for a, _ in R if a in pos] if lado < 0 else [pos[b] for _, b in R if b in pos]

    def ventana(i, tipo):
        j = i + 1
        if i < 0 or j >= len(P) or not P.at[j, "consec"] or P.at[j, "roll"]: return None
        p0, p1, vv = float(P.at[i, "px_1300"]), float(P.at[j, "px_1300"]), float(v.iat[i])
        if not (np.isfinite(p0) and np.isfinite(p1) and p0 > 0 and p1 > 0 and np.isfinite(vv)): return None
        w = float(peso_vol(vv)); r = lado * (p1 / p0 - 1.0)
        return dict(fecha=int(f[j]), tipo=tipo, r_bruto=w * r, r_neto=w * (r - fric_pts / p0), fin_mes=fin_de_mes(int(f[j])))

    out = [e for i in inicio if (e := ventana(i, "evento"))]
    out += [e for i in range(len(P) - 1) if f[i] not in cerca and f[i + 1] not in cerca and (e := ventana(i, "placebo"))]
    return pd.DataFrame(out, columns=["fecha", "tipo", "r_bruto", "r_neto", "fin_mes"])
