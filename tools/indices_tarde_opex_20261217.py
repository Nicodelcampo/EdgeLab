#!/usr/bin/env python3
"""INDICES_TARDE_OPEX_20261217: dos reglas fijas en ES/NQ/YM/RTY con micros (ideas ID58 e ID62 de Gemini).

  RUPTURA_TARDE: mediodía 10:30–12:30 comprimido (tercio inferior del rango) y GEX del día previo bajo el percentil 0,70; primer cierre de
  5 minutos fuera del rango del mediodía entre 12:30 y 14:00 → entra a favor en la vela siguiente, stop en el borde opuesto, sale 15:55.
  Placebo: la misma ruptura los días con mediodía no comprimido.
  OPEX_PIN: semana del vencimiento mensual (tercer viernes), VIX previo < 22 y primera hora (09:30→10:30) en el tercio superior de |.|
  → revierte de 10:35 a 15:55. Placebo: la misma reversión en las demás semanas.

  python tools/indices_tarde_opex_20261217.py

K61: GEX y VIX de una fecha anterior; umbrales con sesiones previas. K68: excluye sesiones con empalme.
Reglas y decisión: docs/research/indices_tarde_opex_20261217/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

from edgelab.research import movimiento_costo as MC  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402
from edgelab.sdk.datos import sesiones_y_velas_nt8  # noqa: E402

DIR = ROOT / "docs/research/indices_tarde_opex_20261217"
DIX = ROOT / "data/dix/DIX_squeezemetrics_20261212.csv"
VOL = Path("E:/DatosNuevos_EdgeLab/cboe_vol_surface/vol_surface_daily_pre20261001.parquet")
BLOQUES = ("DESC", "REP")
INDICES = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K"}
MED_INI, MED_FIN, RUP_FIN, SALIDA, RTH, H1, ENT_OPEX = 630, 750, 840, 955, 570, 630, 635
VENTANA_UMBRAL, VENTANA_R, TERCIO, GEX_TOPE, VIX_TOPE, VIERNES = 250, 120, 1 / 3, 0.70, 22.0, 4


def _q(s, p): return s.rolling(VENTANA_UMBRAL, min_periods=VENTANA_UMBRAL // 2).quantile(p).shift(1)


def _previo(serie: pd.Series, dias: pd.DatetimeIndex) -> np.ndarray:
    s = serie.dropna().sort_index(); return s.reindex(s.index.union(dias)).ffill().shift(1).reindex(dias).to_numpy()


def gex_pct(dias):
    d = pd.read_csv(DIX, parse_dates=["date"]).set_index("date").gex.sort_index()
    return _previo(d.rolling(VENTANA_UMBRAL, min_periods=VENTANA_UMBRAL // 2).rank(pct=True), dias)


def vix_previo(dias):
    v = pd.read_parquet(VOL, columns=["VIX"]).reset_index(); v["fecha"] = pd.to_datetime(v.fecha); return _previo(v.set_index("fecha").VIX, dias)


def semana_opex(dias: pd.DatetimeIndex) -> np.ndarray:
    """Lunes a viernes de la semana del tercer viernes del mes."""
    viernes = dias + pd.to_timedelta((VIERNES - dias.weekday) % 7, unit="D"); return np.asarray((viernes.day - 1) // 7 == 2)


def _dia(g: pd.DataFrame, h: float, l: float):
    """Primer cierre de 5 min fuera de [l, h] entre 12:30 y 14:00; entra a la apertura siguiente; stop en el borde opuesto; sale 15:55."""
    v = g[(g.m >= MED_FIN) & (g.m < RUP_FIN) & (g.m % 5 == 4)]; afuera = v[(v.c > h) | (v.c < l)]
    if afuera.empty: return None
    b = afuera.iloc[0]; d = 1.0 if b.c > h else -1.0; stop = l if d > 0 else h
    resto = g[(g.m > b.m) & (g.m <= SALIDA)]
    if resto.empty: return None
    e = resto.o.iloc[0]; tray = resto[resto.m < SALIDA]
    toca = tray[(tray.l <= stop)] if d > 0 else tray[(tray.h >= stop)]
    if not toca.empty: return d, e, stop, True
    fin = resto[resto.m >= SALIDA]
    return (d, e, fin.o.iloc[0], False) if not fin.empty else None


def ruptura_tarde() -> pd.DataFrame:
    filas = []
    for datos, micro in INDICES.items():
        S, D = sesiones_y_velas_nt8(datos, BLOQUES); S = S[~S.empalme.astype(bool)]; D = D[D.f.isin(S.index) & (D.m >= MED_INI) & (D.m <= SALIDA)]
        med = D[D.m < MED_FIN].groupby("f").agg(h=("h", "max"), l=("l", "min")); rg = np.log(med.h / med.l) * 1e4
        dias = pd.to_datetime(med.index.astype(str), format="%Y%m%d"); comp = rg <= _q(rg, TERCIO); gp = pd.Series(gex_pct(dias), index=med.index)
        ok = _q(rg, TERCIO).notna() & gp.notna() & (gp < GEX_TOPE); res = []
        for f, g in D[D.f.isin(med.index[ok])].groupby("f"):
            x = _dia(g, med.h[f], med.l[f])
            if x: res.append((f, *x))
        q = pd.DataFrame(res, columns=["f", "d", "e", "s", "stop"]).set_index("f"); r = q.d * np.log(q.s / q.e) * 1e4
        U = (np.log(med.h / med.l) * 1e4).rolling(VENTANA_R, min_periods=VENTANA_R // 2).mean().shift(1).reindex(q.index)   # unidad: rango medio del mediodía
        c, ca = (MC.costo_pb(micro, q.e, escenario=e) for e in ("base", "adverso")); q = q.assign(r=r, U=U, c=c, ca=ca, blq=S.blq.reindex(q.index), ev=comp.reindex(q.index)).dropna()
        filas.append(pd.DataFrame(dict(fecha=q.index, bloque=q.blq, mercado=datos, clase=np.where(q.ev.astype(bool), "EVENTO", "NADA"), unidad_pb=q.U,
                                       bruto=q.r / q.U, costo=q.c / q.U, R=(q.r - q.c) / q.U, R_adv=(q.r - q.ca) / q.U, stop=q.stop.astype(bool))))
    return pd.concat(filas, ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True)


def opex_pin() -> pd.DataFrame:
    filas = []
    for datos, micro in INDICES.items():
        A = MC.aperturas(datos, [RTH, H1, ENT_OPEX, SALIDA], BLOQUES); A = A[~A.empalme.astype(bool)].dropna(subset=[RTH, H1, ENT_OPEX, SALIDA])
        dias = pd.to_datetime(A.index.astype(str), format="%Y%m%d"); h1 = np.log(A[H1] / A[RTH]) * 1e4; r = np.log(A[SALIDA] / A[ENT_OPEX]) * 1e4
        U = r.rolling(VENTANA_R, min_periods=VENTANA_R // 2).std().shift(1); c, ca = (MC.costo_pb(micro, A[ENT_OPEX], escenario=e) for e in ("base", "adverso"))
        q = pd.DataFrame(dict(h1=h1, um=_q(h1.abs(), 1 - TERCIO), r=r, U=U, c=c, ca=ca, vix=vix_previo(dias), opex=semana_opex(dias), blq=A.blq)).dropna()
        q = q[(q.h1.abs() >= q.um) & (q.vix < VIX_TOPE) & (q.h1 != 0)]; d = -np.sign(q.h1)
        filas.append(pd.DataFrame(dict(fecha=q.index, bloque=q.blq, mercado=datos, clase=np.where(q.opex, "EVENTO", "NADA"), unidad_pb=q.U,
                                       bruto=d * q.r / q.U, costo=q.c / q.U, R=(d * q.r - q.c) / q.U, R_adv=(d * q.r - q.ca) / q.U, stop=False)))
    return pd.concat(filas, ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True)


# opex_pin se contó sin resultados y queda fuera: 3,9 operaciones/mes medidas y el mecanismo (gamma larga revierte) ya falló en
# gex_regimen_intradia_20261217 (GEX_ALTO_REVIERTE).
def reglas() -> dict[str, pd.DataFrame]: return {"RUPTURA_TARDE": ruptura_tarde()}


def main(): print(json.dumps(RF.correr(DIR, reglas), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
