#!/usr/bin/env python3
"""Cuaderno de una sola corrida (cuenta principal de Kaggle) que escribe los 14 archivos M1 de futuros NT8 recortados a las sesiones DESC
de A5 hasta el 2026-09-30, con el mismo nombre y esquema que en `nicolasbuttaro/edgelab-nt8-m1-futuros`.

Para qué: que otra cuenta de Kaggle (nicobuttaro) pueda correr los lotes del generador sin ver sesiones REP, HOLD-OUT ni posteriores al
2026-09-30. La copia entre cuentas la hace Nico (bajar la salida y subirla como dataset privado); este script no comparte nada.
Recorte con pyarrow por tramos antes de escribir y `assert` por sesión operativa (lector del catálogo, PR 216). No mira retornos.

  python tools/kaggle_recorte_desc_20261212.py > /tmp/recorte.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

# K68: excluye — no calcula nada con las velas: sólo recorta las sesiones DESC y copia los archivos crudos; cada lector de la copia
# declara su propio criterio de empalme (roll_nt8)
MERCADOS = ("ES", "NQ", "YM", "RTY", "EMD", "6E", "6B", "ZN", "ZB", "GC", "SI", "HG", "CL", "NG")

CUERPO = r'''
import datetime as dt, glob, hashlib, json, os
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.dataset as pds, pyarrow.parquet as pq
assert hashlib.sha256(json.dumps(TRAMOS, separators=(',', ':')).encode()).hexdigest()[:16] == __HUELLA__, 'texto alterado'
OUT = os.environ.get('SALIDA', '/kaggle/working'); ENTRADA = os.environ.get('ENTRADA', '/kaggle/input')
MERCADOS_RECORTE = __MERCADOS__

def fecha_operativa(idx):
    t = pd.DatetimeIndex(idx) + pd.Timedelta(hours=6)
    return (t.year * 10000 + t.month * 100 + t.day).to_numpy()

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

def recortar(path, desc):
    sch = pq.read_schema(path); meta = json.loads((sch.metadata or {}).get(b'pandas', b'{}') or b'{}')
    idx = [c for c in meta.get('index_columns', []) if isinstance(c, str)]
    col = 'datetime' if 'datetime' in sch.names else (idx[0] if idx else None)
    typ = sch.field(col).type; campo = pds.field(col); expr = None
    for a, b in TRAMOS:
        ini = pa.scalar(_utc(a, -6).value, type=pa.timestamp('ns')).cast(typ); fin = pa.scalar(_utc(b, 18).value, type=pa.timestamp('ns')).cast(typ)
        e = (campo >= ini) & (campo < fin); expr = e if expr is None else (expr | e)
    T = pds.dataset(path, format='parquet').to_table(filter=expr)
    t = pd.DatetimeIndex(T.column(col).to_pandas())
    if t.tz is not None: t = t.tz_convert('UTC').tz_localize(None)
    ny = t.astype('datetime64[ns]').tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)
    f = fecha_operativa(ny); keep = np.isin(f, np.fromiter(desc, int))
    T = T.filter(pa.array(keep))
    f = f[keep]
    assert set(np.unique(f)) <= desc and (len(f) == 0 or f.max() <= 20260930), 'una vela fuera de DESC paso el recorte'
    return T, int(f.min()) if len(f) else None, int(f.max()) if len(f) else None

def main():
    desc = sesiones_desc(); out = {}
    for s in MERCADOS_RECORTE:
        ps = glob.glob(os.path.join(ENTRADA, '**', f'{s}_M1_nonadj_utc.parquet'), recursive=True)
        if not ps: print('falta', s, flush=True); continue
        T, a, b = recortar(ps[0], desc)
        pq.write_table(T, os.path.join(OUT, f'{s}_M1_nonadj_utc.parquet'), compression='zstd')
        out[s] = dict(filas=T.num_rows, primera=a, ultima=b); print(s, out[s], flush=True)
    with open(os.path.join(OUT, 'RECORTE_DESC.json'), 'w') as fh:
        json.dump(dict(bloque='DESC', hasta=20260930, tramos=len(TRAMOS), mercados=out), fh, indent=1)
    print('RES_INICIO'); print(json.dumps(out)); print('RES_FIN')

if __name__ == '__main__' and os.environ.get('LOTE_CORRER', '1') == '1':
    main()
'''


def armar() -> str:
    spec = importlib.util.spec_from_file_location("_cat", Path(__file__).resolve().parent / "kaggle_catalogo_condiciones_20261212.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    tramos = m.tramos_desc()
    huella = m.HUELLAS[0] if hasattr(m, "HUELLAS") else None
    import hashlib, json as _j
    h = hashlib.sha256(_j.dumps(tramos, separators=(",", ":")).encode()).hexdigest()[:16]
    assert max(b for _, b in tramos) <= 20260930
    cab = ("# EdgeLab: recorte DESC de los futuros M1 NT8 para otra cuenta de Kaggle (2026-12-12).\n"
           "# Generado por tools/kaggle_recorte_desc_20261212.py; no editar a mano.\n"
           "TRAMOS = " + _j.dumps(tramos, separators=(",", ":")) + "\n")
    txt = cab + CUERPO.replace("__MERCADOS__", repr(list(MERCADOS))).replace("__HUELLA__", repr(h))
    if m.PALABRAS_VEDADAS.findall(txt):
        raise SystemExit("el script menciona palabras que el puente rechaza")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
