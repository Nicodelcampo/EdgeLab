#!/usr/bin/env python3
"""Parte de calendario del catálogo de condiciones (2026-12-12), sin datos de mercado.

Las condiciones de calendario y de eventos macro dependen sólo de la fecha, así que su frecuencia se puede medir sin leer
ningún precio: días hábiles de los meses DESC de A5 hasta 2026-09-30 (los mismos tramos que usa el script de Kaggle) y las
marcas por día del calendario canónico del repo (`eventos_datos.EVENTOS`). Los feriados de bolsa no se descuentan: es una
aproximación por exceso de 0 a 1 sesión por mes, que la corrida con datos M1 corrige.

Calibración descriptiva del proceso: no mira retornos ni prueba ventajas; no va al contador global.

  python tools/catalogo_calendario_20261212.py docs/research/catalogo_condiciones_20261212/CALENDARIO.json
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from edgelab.research import catalogo_condiciones as cc  # noqa: E402
from edgelab.research.eventos import TIPOS_TIER1  # noqa: E402
from edgelab.research.eventos_datos import EVENTOS  # noqa: E402
from kaggle_catalogo_condiciones_20261212 import tramos_desc  # noqa: E402


def dias_desc() -> list:
    out = []
    for a, b in tramos_desc():
        d, h = cc._fecha(a), cc._fecha(b)
        while d <= h:
            if d.weekday() < 5:
                out.append(d.year * 10000 + d.month * 100 + d.day)
            d += dt.timedelta(days=1)
    return out


def catalogo_calendario() -> dict:
    fechas = dias_desc()
    marcas = cc.marcas_por_dia(EVENTOS, TIPOS_TIER1)
    con_evento = sorted(marcas)
    X = cc.condiciones_calendario(fechas, marcas=marcas)
    out = dict(version=cc.VERSION, dias_habiles_desc=len(fechas), primera=fechas[0], ultima=fechas[-1],
               eventos_desde=con_evento[0], eventos_hasta=con_evento[-1], condiciones={})
    for k in X.columns:
        x = X[k]
        if k.startswith("cal_") and cc.CONDICIONES[k]["categoria"] == "evento_macro":
            x = x[(x.index >= con_evento[0]) & (x.index <= con_evento[-1])]   # fuera de la cobertura del calendario no hay dato
        f = cc.frecuencia(x)
        out["condiciones"][k] = dict(mecanismo=cc.CONDICIONES[k]["mecanismo"], frecuencia=f,
                                     apto=cc.apto(f["episodios_mes_media"]))
    nombres = list(X.columns)
    C = X.corr().round(3)
    out["redundancia"] = sorted(([a, b, float(C.loc[a, b])] for i, a in enumerate(nombres) for b in nombres[i + 1:]
                                 if abs(C.loc[a, b]) >= 0.4), key=lambda p: -abs(p[2]))
    return out


if __name__ == "__main__":
    txt = json.dumps(catalogo_calendario(), indent=1, ensure_ascii=False)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(txt + "\n", encoding="utf-8")
    print(txt)
