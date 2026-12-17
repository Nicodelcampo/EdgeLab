#!/usr/bin/env python3
"""CRIPTO_S3_REP_20261217: S3_LIQUIDACION_REBOTE congelada, medida sólo en la réplica ampliada (pre-registro
docs/research/cripto_s3_rep_20261217/PREREGISTRO.md).

Réplica ampliada = días REP de 2021-01 a 2026-09 + días DESC y REP de 2020-03 a 2020-12 (S3 nunca los vio: su DESC empezó en 2021-01;
antes de 2020-03 había menos de 3 perpetuos USDT-M en el universo). Los días HOLDOUT y EMBARGO quedan afuera por `a5_bloque`.
Reusa sin cambios el cuerpo de `tools/kaggle_cripto_intradia.py` (VERSION cripto_intradia_20261212_v1) cortado a S3: no calcula ni
imprime las otras ocho estrategias. Corre en Kaggle (baja klines 1 h y funding de data.binance.vision con internet), igual que el DESC.

  python tools/kaggle_cripto_s3_rep_20261217.py > s3_rep.py     # script autocontenido para el cuaderno
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402

VERSION = "cripto_s3_rep_20261217_v1"
PRE = "docs/research/cripto_s3_rep_20261217/PREREGISTRO.md"
INICIO_EXTRA, INICIO_REP = dt.date(2020, 3, 1), dt.date(2021, 1, 1)


def _base():
    sp = importlib.util.spec_from_file_location("kaggle_cripto_intradia", ROOT / "tools" / "kaggle_cripto_intradia.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def dias_rep_ampliada(hasta=dt.date(2026, 9, 30)) -> list[int]:
    out, d = [], INICIO_EXTRA
    while d <= hasta:
        f = int(d.strftime("%Y%m%d")); b = a5_bloque(f) if f < HOLDOUT_PRIMERA_SESION_INT else "TERMINAL"
        if (d < INICIO_REP and b in ("DESC", "REP")) or (d >= INICIO_REP and b == "REP"): out.append(f)
        d += dt.timedelta(days=1)
    return out


def universo(dias: list[int]) -> dict[str, list[str]]:
    """Top 20 por volumen de 30 días previos: `cripto_pit_20261127` desde 2020-09 y `cripto_v3_2019_20261127` antes (mismo criterio)."""
    B = _base(); meses = sorted({str(d)[:4] + "-" + str(d)[4:6] for d in dias})
    u = pd.concat([pd.read_csv(ROOT / "docs/research/cripto_v3_2019_20261127/UNIVERSO_PIT_2019_2020.csv").query("mes < '2020-09'"),
                   pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv")])
    u = u[(u.rango <= B.TOP) & u.mes.isin(meses) & ~u.simbolo.isin(B.EXCLUIR) & u.simbolo.map(lambda s: str(s).isascii())]
    return {m: sorted(g.simbolo) for m, g in u.groupby("mes")}


def cuerpo_s3() -> str:
    """El cuerpo del DESC hasta S3, su placebo y su resumen; sin S4–S9 ni carteras. Salida: resumen total, por tramo y serie diaria."""
    c = _base().CUERPO
    i = c.index('eventos_sin_solape("S4_EUFORIA_FADE"'); j = c.index("# placebo de momento"); k = c.index("for nombre, df in CART.items():")
    cola = r'''
TRAMO = lambda idx: ["pre2021" if x < "2021" else "rep2021" for x in idx]
df = pd.DataFrame(OPS["S3_LIQUIDACION_REBOTE"], columns=["t", "s", "lado", "b", "c", "f"]).set_index("t").sort_index()
EXTRA = {k: RES["S3_LIQUIDACION_REBOTE"][k] for k in ("placebo_momento_pb", "simbolos")}   # del bucle de arriba, como en el DESC
POR_TRAMO = {}
for tr in ("pre2021", "rep2021"):
    sub = df[[x == tr for x in TRAMO(df.index.strftime("%Y"))]]
    if len(sub):
        resumir("S3_LIQUIDACION_REBOTE", sub, True); POR_TRAMO[tr] = dict(RES["S3_LIQUIDACION_REBOTE"], meses=int(sub.index.strftime("%Y-%m").nunique()))
resumir("S3_LIQUIDACION_REBOTE", df, True); RES["S3_LIQUIDACION_REBOTE"].update(EXTRA)
DIA = {d: round(float(v) * 1e4, 3) for d, v in DIARIA["S3_LIQUIDACION_REBOTE"].items()}
print("RESULTADO_JSON " + json.dumps(dict(version=VERSION, meses=len(MESES), dias=len(PERMS), simbolos=len(VS), total=RES["S3_LIQUIDACION_REBOTE"],
                                          por_tramo=POR_TRAMO, neto_diario_pb=DIA), ensure_ascii=True))
'''
    s = c[:i] + c[j:k] + cola
    assert "S4_EUFORIA_FADE" not in s.replace('"S4_EUFORIA_FADE": 6', "") and "cartera(" not in s
    return s


def script() -> str:
    B = _base(); dias = dias_rep_ampliada(); uni = universo(dias)
    tramos, ini = [], None
    for n, d in enumerate(dias):
        if ini is None: ini = d
        sig = dias[n + 1] if n + 1 < len(dias) else None
        if sig is None or dt.datetime.strptime(str(sig), "%Y%m%d").date() != dt.datetime.strptime(str(d), "%Y%m%d").date() + dt.timedelta(days=1):
            tramos.append(f"{ini}-{d}"); ini = None
    u = {m: " ".join(x[:-4] for x in v) for m, v in uni.items()}
    cab = (f"# EdgeLab {VERSION}: S3 congelada, sólo réplica ampliada (pre-registro {PRE}).\n"
           f"import datetime as _d\nVERSION = {VERSION!r}\nTRAMOS = {json.dumps(' '.join(tramos))}\nU = {json.dumps(u)}\n"
           "DIAS = []\nfor _t in TRAMOS.split():\n    _a, _b = (_d.datetime.strptime(x, '%Y%m%d').date() for x in _t.split('-'))\n"
           "    while _a <= _b: DIAS.append(int(_a.strftime('%Y%m%d'))); _a += _d.timedelta(days=1)\n"
           "UNI = {m: [x + 'USDT' for x in v.split()] for m, v in U.items()}\n"
           f"assert len(DIAS) == {len(dias)} and sum(map(len, UNI.values())) == {sum(map(len, uni.values()))}\n")
    s = cab + cuerpo_s3()
    assert not B.VEDADAS.search(s), "texto con palabras que el puente rechaza"
    return s


if __name__ == "__main__":
    sys.stdout.write(script())
