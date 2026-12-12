#!/usr/bin/env python3
"""Arma el script autocontenido que saca, en un notebook privado de Kaggle sobre `nicolasbuttaro/edgelab-nt8-m1-futuros`, los
precios de cinco momentos de cada sesión DESC de 9 futuros fuera de índices (ZN ZB 6E 6B GC SI HG CL NG), para el banco de
señales plantadas de tenencia overnight y multi-día (`edgelab/discovery/banco_tenencia.py`).

Es insumo de una calibración del PROCESO (plan: docs/research/banco_tenencia_20261212/PLAN.md): los rendimientos se usan sólo como
ruido con el signo de cada sesión sorteado; no se evalúa ninguna regla y no va al contador global (igual que el PR 210 y el mapa
de potencia del PR 211, de cuyo lector `tools/kaggle_mapa_potencia_20261211.py` se copia `leer`).

Datos: sólo sesiones DESC de A5 hasta 2026-09-30, filtradas en pyarrow por tramos antes de llegar a pandas y con `assert` por
sesión. K68: el roll se detecta y se ajusta
(aditivo) dentro de cada tramo DESC contiguo; la columna `roll` marca la sesión del cambio de contrato.

  python tools/kaggle_banco_tenencia_20261212.py > /tmp/banco_tenencia.py
"""
from __future__ import annotations

import ast
import datetime as dt
import inspect
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402
from edgelab.metasimu import roll_nt8  # noqa: E402

PALABRAS_VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)
MERCADOS = ("ZN", "ZB", "6E", "6B", "GC", "SI", "HG", "CL", "NG")
MOMENTOS = {"p_0930": (9, 30), "p_1400": (14, 0), "p_1600": (16, 0)}      # hora de Nueva York


def tramos_desc(desde=dt.date(2006, 1, 1), hasta=dt.date(2026, 9, 30)) -> list:
    out, d, cur = [], desde, None
    while d <= hasta:
        f = int(d.strftime("%Y%m%d"))
        if d.weekday() < 5:
            if f < HOLDOUT_PRIMERA_SESION_INT and a5_bloque(f) == "DESC":
                cur = [f, f] if cur is None else [cur[0], f]
            elif cur is not None:
                out.append(cur); cur = None
        d += dt.timedelta(days=1)
    if cur is not None: out.append(cur)
    return out


def fuente(mod, quitar=()) -> str:
    arbol = ast.parse(inspect.getsource(mod))
    for n in ast.walk(arbol):
        if isinstance(n, (ast.Module, ast.FunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) \
                and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    arbol.body = [n for n in arbol.body if not (isinstance(n, ast.FunctionDef) and n.name in quitar)]
    return ast.unparse(arbol)


CUERPO = r'''
import datetime as dt, glob, json, os, sys, types
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.dataset as pds, pyarrow.parquet as pq

def _modulo(nombre, src):
    m = types.ModuleType(nombre); sys.modules[nombre] = m; exec(compile(src, nombre, "exec"), m.__dict__); return m
for p in ("edgelab", "edgelab.metasimu"): sys.modules.setdefault(p, types.ModuleType(p))
R = _modulo("edgelab.metasimu.roll_nt8", SRC_ROLL)
OUT = os.environ.get("SALIDA", "/kaggle/working"); ENTRADA = os.environ.get("ENTRADA", "/kaggle/input")

def sesiones_desc():
    out = set()
    for a, b in TRAMOS:
        d = dt.date(a // 10000, a // 100 % 100, a % 100); h = dt.date(b // 10000, b // 100 % 100, b % 100)
        while d <= h:
            if d.weekday() < 5: out.add(int(d.strftime("%Y%m%d")))
            d += dt.timedelta(days=1)
    return out

def _utc(f, hh):
    d = pd.Timestamp(str(f)) + pd.Timedelta(hours=hh)
    return d.tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)

def fecha_operativa(idx):
    t = idx + pd.Timedelta(hours=6); return (t.year * 10000 + t.month * 100 + t.day).to_numpy()

def leer(path, desc):
    sch = pq.read_schema(path); meta = json.loads((sch.metadata or {}).get(b"pandas", b"{}") or b"{}")
    idx = [c for c in meta.get("index_columns", []) if isinstance(c, str)]
    col = "datetime" if "datetime" in sch.names else (idx[0] if idx else None)
    typ = sch.field(col).type; campo = pds.field(col); expr = None
    for a, b in TRAMOS:
        ini = pa.scalar(_utc(a, -6).value, type=pa.timestamp("ns")).cast(typ); fin = pa.scalar(_utc(b, 18).value, type=pa.timestamp("ns")).cast(typ)
        e = (campo >= ini) & (campo < fin); expr = e if expr is None else (expr | e)
    D = pds.dataset(path, format="parquet").to_table(filter=expr, columns=[c for c in (col, "open", "high", "low", "close") if c in sch.names]).to_pandas()
    t = pd.DatetimeIndex(D[col] if col in D.columns else D.index)
    if t.tz is not None: t = t.tz_convert("UTC").tz_localize(None)
    ny = t.astype("datetime64[ns]").tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    M = pd.DataFrame(dict(o=D.open.to_numpy(float), h=D.high.to_numpy(float), l=D.low.to_numpy(float), c=D.close.to_numpy(float)), index=ny)
    M = M[np.isin(fecha_operativa(M.index), np.fromiter(desc, int))].sort_index()
    assert set(np.unique(fecha_operativa(M.index))) <= desc, "una vela fuera de DESC paso el filtro"
    return M

def ajustar_por_tramo(M, s):
    # K68: el roll se detecta y se ajusta (aditivo, retornos en puntos exactos) dentro de cada tramo DESC contiguo, para que el salto
    # entre dos tramos (meses que no son DESC) nunca se confunda con un cambio de contrato
    f = fecha_operativa(M.index); partes, roll = [], set()
    for a, b in TRAMOS:
        X = M[(f >= a) & (f <= b)]
        if len(X) == 0: continue
        r = R.detectar_rolls(X, s)
        if len(r):
            X = R.ajustar(X, r, "suma"); roll |= set(fecha_operativa(pd.DatetimeIndex(r.index)).tolist())
        partes.append(X)
    return pd.concat(partes).sort_index(), roll

def momentos(M):
    f = fecha_operativa(M.index); minutos = (M.index.hour * 60 + M.index.minute).to_numpy()
    df = pd.DataFrame(dict(f=f, o=M["o"].to_numpy(), c=M["c"].to_numpy(), m=minutos))
    g = df.groupby("f", sort=True)
    out = pd.DataFrame(dict(p_ini=g["o"].first(), p_fin=g["c"].last(), velas=g.size()))
    # el precio en HH:MM es el cierre de la última vela de la sesión diurna (desde las 03:00) con hora <= HH:MM
    dia = df[df.m >= 180]
    for nombre, (hh, mm) in MOMENTOS.items():
        g2 = dia[dia.m <= hh * 60 + mm].groupby("f")
        out[nombre] = g2["c"].last().reindex(out.index)
        out["min_" + nombre[2:]] = g2["m"].last().reindex(out.index)    # minuto de la vela usada: control de huecos
    return out

def main():
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True)
    if not arch: raise SystemExit("no encuentro los parquet M1 en " + ENTRADA)
    base = os.path.dirname(arch[0]); desc = sesiones_desc()
    print("sesiones DESC", len(desc), flush=True)
    partes = []
    for s in MERCADOS:
        p = os.path.join(base, f"{s}_M1_nonadj_utc.parquet")
        if not os.path.exists(p): print("falta", s, flush=True); continue
        M = leer(p, desc); M, roll = ajustar_por_tramo(M, s); P = momentos(M)
        P["roll"] = [int(x in roll) for x in P.index]; P["mercado"] = s
        assert set(P.index) <= desc
        partes.append(P.reset_index().rename(columns={"index": "f", "f": "f"})); print(s, len(M), "velas,", len(P), "sesiones,", len(roll), "roll", flush=True); del M
    T = pd.concat(partes, ignore_index=True)
    T.to_csv(os.path.join(OUT, "momentos_desc.csv.gz"), index=False, float_format="%.8g")
    print("filas", len(T), "desde", int(T.f.min()), "hasta", int(T.f.max()), flush=True)

if __name__ == "__main__":
    main()
'''


def _cadena(nombre: str, src: str) -> str:
    assert "'''" not in src, nombre
    return f"{nombre} = r'''\n{src}\n'''"


def armar() -> str:
    cab = ["# EdgeLab: precios de cinco momentos por sesion DESC, 9 futuros fuera de indices (banco de tenencia, 2026-12-12).",
           "# Generado por tools/kaggle_banco_tenencia_20261212.py; no editar a mano.",
           f"TRAMOS = {json.dumps(tramos_desc())}", f"MERCADOS = {json.dumps(list(MERCADOS))}",
           f"MOMENTOS = {json.dumps(MOMENTOS)}", _cadena("SRC_ROLL", fuente(roll_nt8))]
    txt = "\n".join(cab) + "\n" + CUERPO
    malas = PALABRAS_VEDADAS.findall(txt)
    if malas: raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
