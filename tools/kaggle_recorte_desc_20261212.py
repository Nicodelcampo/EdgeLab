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

# K68: delega — el recorte copia velas crudas sin ajustar; cada lector que las use aplica su propio criterio de empalme (roll_nt8)
MERCADOS = ("ES", "NQ", "YM", "RTY", "EMD", "6E", "6B", "ZN", "ZB", "GC", "SI", "HG", "CL", "NG")

CUERPO = r'''
MERCADOS_RECORTE = __MERCADOS__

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
    f = CC.fecha_operativa(ny); keep = np.isin(f, np.fromiter(desc, int))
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
    cab = m.armar()
    cab = cab[:cab.index("\ndef marcas():")]
    cab = cab.replace("# EdgeLab: catalogo de condiciones baratas para la ronda 2 (calibracion descriptiva del proceso, 2026-12-12).",
                      "# EdgeLab: recorte DESC de los futuros M1 NT8 para otra cuenta de Kaggle (2026-12-12).", 1)
    txt = cab + "\n" + CUERPO.replace("__MERCADOS__", repr(list(MERCADOS)))
    if m.PALABRAS_VEDADAS.findall(txt):
        raise SystemExit("el script menciona palabras que el puente rechaza")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
