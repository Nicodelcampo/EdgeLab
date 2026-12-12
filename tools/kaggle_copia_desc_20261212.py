#!/usr/bin/env python3
"""Arma el script de Kaggle que copia SÓLO las sesiones DESC de A5 de ES, RTY, ZN y ZB como salida del cuaderno (cuenta principal).

    python tools/kaggle_copia_desc_20261212.py > /tmp/copia_desc.py

Para qué: el cuarto lote (ANUNCIOS-MACRO) puede correr en otra cuenta leyendo esta salida en vez del dataset principal, que los otros
puentes no adjuntan. Usa el mismo filtro que el mapa de potencia (`leer`: tramos DESC en pyarrow antes de pandas, `assert` por sesión),
así que la copia no tiene ni una vela REP, HOLDOUT, TERMINAL ni posterior a 2026-09-30. Escribe las filas tal como vienen del parquet
(mismas columnas y tipo de tiempo), con el mismo nombre de archivo, y el script del lote 4 corre sin cambios sobre la copia (su `leer`
vuelve a filtrar y da lo mismo). Imprime por mercado filas, sesiones, primera y última sesión y el md5 de cada archivo.
K68: excluye — no hay cálculo de retornos: copia velas sin tocarlas y el lector que las use declara lo suyo (el lote 4, «excluye»).
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPA = ROOT / "docs/research/generador_ronda2_20261211/script_kaggle_enviado.py"

CUERPO = r'''
import hashlib
MERCADOS = ("ES", "RTY", "ZN", "ZB")

def copiar(path, desc, destino):
    sch = pq.read_schema(path)
    meta = json.loads((sch.metadata or {}).get(b'pandas', b'{}') or b'{}')
    idx = [c for c in meta.get('index_columns', []) if isinstance(c, str)]
    col = 'datetime' if 'datetime' in sch.names else idx[0] if idx else None
    typ = sch.field(col).type; campo = pds.field(col); expr = None
    for a, b in TRAMOS:
        ini = pa.scalar(_utc(a, -6).value, type=pa.timestamp('ns')).cast(typ)
        fin = pa.scalar(_utc(b, 18).value, type=pa.timestamp('ns')).cast(typ)
        e = (campo >= ini) & (campo < fin); expr = e if expr is None else expr | e
    T = pds.dataset(path, format='parquet').to_table(filter=expr)
    t = pd.DatetimeIndex(T.column(col).to_pandas())
    if t.tz is not None:
        t = t.tz_convert('UTC').tz_localize(None)
    ny = t.astype('datetime64[ns]').tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)
    f = fecha_operativa(ny); ok = np.isin(f, np.fromiter(desc, int))
    T = T.filter(pa.array(ok)); f = f[ok]
    assert set(np.unique(f)) <= desc, 'una vela fuera de DESC paso el filtro'
    assert len(f) and int(f.max()) <= 20260930, 'la copia no puede pasar de 2026-09-30'
    pq.write_table(T, destino)
    return dict(filas=int(T.num_rows), sesiones=int(len(np.unique(f))), primera=int(f.min()), ultima=int(f.max()),
                md5=hashlib.md5(open(destino, 'rb').read()).hexdigest())

def main():
    desc = sesiones_desc()
    arch = glob.glob(ENTRADA + '/**/*_M1_nonadj_utc.parquet', recursive=True)
    if not arch:
        raise SystemExit('no encuentro los parquet M1 en ' + ENTRADA)
    base = os.path.dirname(arch[0]); os.makedirs(OUT, exist_ok=True); res = {}
    for s in MERCADOS:
        res[s] = copiar(os.path.join(base, f'{s}_M1_nonadj_utc.parquet'), desc, os.path.join(OUT, f'{s}_M1_nonadj_utc.parquet'))
        print(s, res[s], flush=True)
    print('RES_INICIO'); print(json.dumps(dict(sesiones_desc=len(desc), mercados=res), indent=1)); print('RES_FIN')

main()
'''


def main():
    src = MAPA.read_text(encoding="utf-8")
    head = re.sub(r"\A(#.*\n)+", "", src[:src.index("def z_diario")])
    sys.stdout.write("# EdgeLab COPIA-DESC (ES, RTY, ZN, ZB; sólo sesiones DESC de A5, hasta 2026-09-30).\n"
                     "# Generado por tools/kaggle_copia_desc_20261212.py; no editar a mano.\n" + head + CUERPO)


if __name__ == "__main__":
    main()
