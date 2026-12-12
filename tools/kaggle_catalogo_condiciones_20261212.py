#!/usr/bin/env python3
"""Arma el script autocontenido del «catálogo de condiciones baratas» (insumo de la ronda 2 del generador, 2026-12-12) para un
notebook privado de Kaggle sobre `nicolasbuttaro/edgelab-nt8-m1-futuros`.

Es calibración descriptiva del PROCESO: cuenta cuántas veces se activa cada condición por mes, cuántos episodios independientes
tiene, cuánto se mueve junta entre mercados (phi, N efectivo por clase) y cuánto se superpone con las otras. No mira retornos ni
desenlaces ni prueba ninguna ventaja: no va al contador global (igual que el banco de señales plantadas, PR 210, y el mapa de
potencia, PR 211). Plan escrito antes de correr: docs/research/catalogo_condiciones_20261212/PLAN.md.

Datos: sólo sesiones DESC de A5 hasta 2026-09-30, filtradas en pyarrow por tramos antes de llegar a pandas y con `assert` por sesión;
el VIX también se recorta a días DESC antes de cualquier cálculo. K68: empalmes con el criterio conservador de `roll_nt8` y ajuste
por suma a nivel sesión (`catalogo_condiciones.saltos_por_empalme`).

  python tools/kaggle_catalogo_condiciones_20261212.py > /tmp/catalogo.py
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
from edgelab.research import catalogo_condiciones  # noqa: E402
from edgelab.research.eventos import TIPOS_TIER1  # noqa: E402
from edgelab.research.eventos_datos import EVENTOS  # noqa: E402

# K68: ajusta — empalmes con el criterio conservador de roll_nt8 y ajuste por suma a nivel sesión (catalogo_condiciones.saltos_por_empalme)
PALABRAS_VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)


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


def fuente(mod, quitar=(), sin_textos=False) -> str:
    """Código del módulo sin docstrings (y, con `sin_textos`, sin las justificaciones de `CONDICIONES`, que viven en el repo)."""
    arbol = ast.parse(inspect.getsource(mod))
    if sin_textos:
        for n in ast.walk(arbol):
            if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "_c" and len(n.args) >= 5:
                n.args[3] = ast.Constant(""); n.args[4] = ast.Constant("")
            if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "_REF_FREC" for t in n.targets):
                n.value = ast.Constant("")
    for n in ast.walk(arbol):
        if isinstance(n, (ast.Module, ast.FunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) \
                and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    arbol.body = [n for n in arbol.body if not (isinstance(n, ast.FunctionDef) and n.name in quitar)]
    return ast.unparse(arbol)


CUERPO = r'''
import datetime as dt, glob, json, os, sys, time, types
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.dataset as pds, pyarrow.parquet as pq

def _modulo(nombre, src):
    m = types.ModuleType(nombre); sys.modules[nombre] = m; exec(compile(src, nombre, 'exec'), m.__dict__); return m
for p in ('edgelab', 'edgelab.metasimu', 'edgelab.research'): sys.modules.setdefault(p, types.ModuleType(p))
R = _modulo('edgelab.metasimu.roll_nt8', SRC_ROLL)
CC = _modulo('edgelab.research.catalogo_condiciones', SRC_CATALOGO)
import hashlib                                                                   # el texto se pega a mano en el puente:
_h = lambda x: hashlib.sha256(x.encode()).hexdigest()[:16]                       # si algo se copió mal, se corta acá
assert [_h(json.dumps(TRAMOS, separators=(',', ':'))), _h(MARCAS_C), _h(SRC_ROLL), _h(SRC_CATALOGO)] == HUELLAS, 'texto alterado'

OUT = os.environ.get('SALIDA', '/kaggle/working'); ENTRADA = os.environ.get('ENTRADA', '/kaggle/input')
MERCADOS = ['ES', 'NQ', 'YM', 'RTY', 'EMD', 'ZN', 'ZB', '6E', '6B', 'GC', 'SI', 'HG', 'CL', 'NG']

def sesiones_desc():
    out = set()
    for a, b in TRAMOS:
        d = dt.date(a // 10000, a // 100 % 100, a % 100); h = dt.date(b // 10000, b // 100 % 100, b % 100)
        while d <= h:
            if d.weekday() < 5: out.add(int(d.strftime('%Y%m%d')))
            d += dt.timedelta(days=1)
    return out

def _utc(f, hh):
    d = pd.Timestamp(str(f)) + pd.Timedelta(hours=hh)
    return d.tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)

def leer(path, desc):
    sch = pq.read_schema(path); meta = json.loads((sch.metadata or {}).get(b'pandas', b'{}') or b'{}')
    idx = [c for c in meta.get('index_columns', []) if isinstance(c, str)]
    col = 'datetime' if 'datetime' in sch.names else (idx[0] if idx else None)
    typ = sch.field(col).type; campo = pds.field(col); expr = None
    for a, b in TRAMOS:
        ini = pa.scalar(_utc(a, -6).value, type=pa.timestamp('ns')).cast(typ); fin = pa.scalar(_utc(b, 18).value, type=pa.timestamp('ns')).cast(typ)
        e = (campo >= ini) & (campo < fin); expr = e if expr is None else (expr | e)
    D = pds.dataset(path, format='parquet').to_table(filter=expr, columns=[c for c in (col, 'open', 'high', 'low', 'close') if c in sch.names]).to_pandas()
    t = pd.DatetimeIndex(D[col] if col in D.columns else D.index)
    if t.tz is not None: t = t.tz_convert('UTC').tz_localize(None)
    ny = t.astype('datetime64[ns]').tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)
    M = pd.DataFrame(dict(o=D.open.to_numpy(float), h=D.high.to_numpy(float), l=D.low.to_numpy(float), c=D.close.to_numpy(float)), index=ny)
    M = M[np.isin(CC.fecha_operativa(M.index), np.fromiter(desc, int))].sort_index()
    M = M[~M.index.duplicated(keep='last')]
    assert set(np.unique(CC.fecha_operativa(M.index))) <= desc, 'una vela fuera de DESC paso el filtro'
    return M

def leer_vix(desc):
    ps = glob.glob(os.path.join(ENTRADA, '**', 'cboe_volatility_daily.parquet'), recursive=True)
    if not ps: return None
    sch = pq.read_schema(ps[0]); meta = json.loads((sch.metadata or {}).get(b'pandas', b'{}') or b'{}')
    idx = [c for c in meta.get('index_columns', []) if isinstance(c, str)]
    col = next((c for c in ('date', 'fecha', 'trade_date') if c in sch.names), idx[0] if idx else None)
    fe = pq.read_table(ps[0], columns=[col]).column(0).to_pandas()
    fe = pd.to_datetime(fe).dt.strftime('%Y%m%d').astype(int).to_numpy()
    filas = np.flatnonzero(np.isin(fe, np.fromiter(desc, int)))                  # recorte a DESC antes de leer valores
    cols = [c for c in ('vix_prev_close', 'vix9d_prev_close') if c in sch.names]
    T = pq.read_table(ps[0], columns=cols).take(pa.array(filas)).to_pandas()
    T.index = fe[filas]
    assert set(T.index) <= desc
    return T.sort_index()

def marcas():
    out, d = {}, dt.date(2007, 12, 31)
    for i in range(0, len(MARCAS_C), 2):
        d += dt.timedelta(days=int(MARCAS_C[i], 36)); m = int(MARCAS_C[i + 1], 36)
        if m: out[d.year * 10000 + d.month * 100 + d.day] = m
    return out

def lista(x):
    return None if x is None else float(x)

def main():
    t0 = time.time()
    desc = sesiones_desc()
    print('sesiones DESC', len(desc), flush=True)
    X, cobertura = {}, {}
    for s in MERCADOS:
        ps = glob.glob(os.path.join(ENTRADA, '**', f'{s}_M1_nonadj_utc.parquet'), recursive=True)
        if not ps: print('falta', s, flush=True); continue
        M = leer(ps[0], desc)
        saltos = CC.saltos_por_empalme(M, s, R)
        S = CC.resumen_sesiones(M, saltos)
        X[s] = CC.condiciones_mercado(S)
        cobertura[s] = dict(velas=int(len(M)), sesiones=int(len(S)), empalmes=int(len(saltos)), primera=int(S.index.min()),
                            ultima=int(S.index.max()), sin_rth=int(S['p930'].isna().sum()))
        print(s, cobertura[s], round(time.time() - t0), 's', flush=True); del M, S
    fechas = sorted(set().union(*[set(x.index) for x in X.values()]))
    CAL = CC.condiciones_calendario(fechas, marcas=marcas())
    try:
        V = leer_vix(desc)
    except Exception as e:
        print('vix no disponible:', repr(e), flush=True); V = None
    VX = CC.condiciones_vix(V) if V is not None and 'vix_prev_close' in V.columns else None
    comunes = pd.concat([CAL, VX], axis=1) if VX is not None else CAL
    out = dict(version=CC.VERSION, generado=dt.datetime.utcnow().isoformat(timespec='seconds') + 'Z', cobertura=cobertura,
               sesiones_desc=len(desc), vix_dias=None if V is None else int(len(V)), condiciones={})
    clases = sorted(set(CC.CLASE[s] for s in X))
    for k, meta in CC.CONDICIONES.items():
        r = dict(categoria=meta['categoria'], momento=meta['momento'], mecanismo=meta['mecanismo'])
        if k in CC.COMUNES:
            if k not in comunes.columns: continue
            r['comun'] = True
            r['frecuencia'] = CC.frecuencia(comunes[k])
            r['eventos_efectivos_mes'] = r['frecuencia']['eventos_mes_media']   # misma fecha en todos los mercados: N efectivo 1
            r['episodios_efectivos_mes'] = r['frecuencia']['episodios_mes_media']
            r['apto'] = CC.apto(r['episodios_efectivos_mes'])
        else:
            r['comun'] = False
            series = {s: X[s][k] for s in X}
            r['por_mercado'] = {s: CC.frecuencia(v) for s, v in series.items()}
            em = CC.entre_mercados(series)
            r['entre_mercados'] = em
            canastas = {}
            for cl in clases + ['todas']:
                ms = [s for s in X if cl == 'todas' or CC.CLASE[s] == cl]
                tot = sum((r['por_mercado'][s]['eventos_mes_media'] or 0.0) for s in ms)
                epi = sum((r['por_mercado'][s]['episodios_mes_media'] or 0.0) for s in ms)
                ne = em['n_efectivo'] if cl == 'todas' else em['clases'][cl]['n_efectivo']
                f = ne / len(ms) if ms and np.isfinite(ne) else None
                canastas[cl] = dict(mercados=len(ms), eventos_mes=tot, episodios_mes=epi, n_efectivo=ne,
                                    eventos_efectivos_mes=None if f is None else tot * f,
                                    episodios_efectivos_mes=None if f is None else epi * f,
                                    apto=CC.apto(None if f is None else epi * f))
            r['canastas'] = canastas
            r['eventos_efectivos_mes'] = canastas['todas']['eventos_efectivos_mes']
            r['episodios_efectivos_mes'] = canastas['todas']['episodios_efectivos_mes']
            r['apto'] = canastas['todas']['apto']
        out['condiciones'][k] = r
        print(k, r.get('apto'), r.get('eventos_efectivos_mes'), r.get('episodios_efectivos_mes'), flush=True)
    # redundancia: phi entre condiciones, promedio sobre mercados (comunes alineadas a las fechas de cada mercado)
    nombres = [k for k in CC.CONDICIONES if k in out['condiciones']]
    acc = np.zeros((len(nombres), len(nombres))); cnt = np.zeros_like(acc)
    for s in X:
        T = pd.concat([X[s], comunes.reindex(X[s].index)], axis=1)[nombres]
        C = T.corr(min_periods=250).to_numpy()
        ok = np.isfinite(C); acc[ok] += C[ok]; cnt[ok] += 1
    P = np.where(cnt > 0, acc / np.maximum(cnt, 1), np.nan)
    pares = []
    for i in range(len(nombres)):
        for j in range(i + 1, len(nombres)):
            if np.isfinite(P[i, j]) and abs(P[i, j]) >= 0.4: pares.append([nombres[i], nombres[j], float(P[i, j])])
    out['redundancia'] = dict(umbral=0.4, pares=sorted(pares, key=lambda p: -abs(p[2])),
                              matriz=dict(nombres=nombres, phi=[[None if not np.isfinite(v) else round(float(v), 3) for v in fila] for fila in P]))
    out['segundos'] = round(time.time() - t0)
    txt = json.dumps(out, indent=1, ensure_ascii=False, default=lista)
    with open(os.path.join(OUT, 'catalogo_condiciones.json'), 'w') as fh: fh.write(txt)
    print('CATALOGO_JSON_INICIO'); print(txt); print('CATALOGO_JSON_FIN')

if __name__ == '__main__':
    main()
'''


def _marcas_compactas() -> str:
    """Marcas por día de los eventos de primer nivel, en dos caracteres base 36 por día: días desde la fecha anterior y máscara."""
    d36 = "0123456789abcdefghijklmnopqrstuvwxyz"
    marcas = catalogo_condiciones.marcas_por_dia(EVENTOS, TIPOS_TIER1)
    out, prev = [], dt.date(2007, 12, 31)
    for fe in sorted(marcas):
        d = dt.date(fe // 10000, fe // 100 % 100, fe % 100); gap = (d - prev).days
        while gap > 35: out.append("z0"); gap -= 35                     # salto largo: «avanzar 35 días sin marca»
        out.append(d36[gap] + d36[marcas[fe]]); prev = d
    return "".join(out)


def _trozos(txt: str, n: int) -> list:
    return [txt[i:i + n] for i in range(0, len(txt), n)]


def _cadena(nombre: str, src: str) -> str:
    assert "'''" not in src, nombre
    return f"{nombre} = r'''\n{src}\n'''"


def armar() -> str:
    cab = ["# EdgeLab: catalogo de condiciones baratas para la ronda 2 (calibracion descriptiva del proceso, 2026-12-12).",
           "# Generado por tools/kaggle_catalogo_condiciones_20261212.py; no editar a mano.",
           f"TRAMOS = {json.dumps(tramos_desc(), separators=(',', ':'))}",
           "MARCAS_C = (" + "\n".join(f"'{c}'" for c in _trozos(_marcas_compactas(), 140)) + ")",   # comillas simples: menos escapes al pegar
           _cadena("SRC_ROLL", fuente(roll_nt8, ("detectar_rolls", "ajustar"))),
           _cadena("SRC_CATALOGO", fuente(catalogo_condiciones, sin_textos=True))]
    import hashlib
    h = lambda x: hashlib.sha256(x.encode()).hexdigest()[:16]
    ns: dict = {}
    exec("\n".join(cab), ns)                                                    # mismas cadenas que verá el script
    cab.append("HUELLAS = " + repr([h(json.dumps(ns["TRAMOS"], separators=(",", ":"))), h(ns["MARCAS_C"]),
                                         h(ns["SRC_ROLL"]), h(ns["SRC_CATALOGO"])]))
    txt = "\n".join(cab) + "\n" + CUERPO
    malas = PALABRAS_VEDADAS.findall(txt)
    if malas: raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
