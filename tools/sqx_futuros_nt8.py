#!/usr/bin/env python3
"""Importa a SQX el M1 REAL de futuros de NT8 (no ajustado, UTC) como símbolo `FUT_<INST>_EST7`, en el reloj de la fábrica (NY + 7 h).

Por qué (2026-12-01): la fábrica corría los índices sobre CFD de Dukascopy desde 2012 (2013 en el Dow, 2019 en el Russell), con reaperturas
tardías de la sesión nocturna (sin vela 18:01 en 2012, 2015–17 y 2024–25). El M1 de futuros de NT8 es el mercado que se opera, empieza en
2006 (Russell 2017) y tiene la reapertura real de las 18:00. Corta en el tope del holdout terminal (sesión del 2026-09-30 excluida).

  python tools/sqx_futuros_nt8.py <INST> [carpeta M1NT8]      # INST: NQ, ES, YM, RTY, GC
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqx_correr_familia import llamar, SQX_DIR  # noqa: E402

TOPE = pd.Timestamp("2026-09-30")          # exclusivo, en hora de los datos convertidos (NY + 7): la sesión del 30-sep no entra
INSTRUMENTO_FINO = "USATECH.IDX_dukascopy"   # tick 0,001 y valor de punto 1: precios sin redondear; el P&L en puntos lo convierte EdgeLab
CARPETA = Path("E:/EdgeLab-fundedsync/data/m1nt8")


def main(inst, carpeta=CARPETA):
    f = pq.ParquetFile(Path(carpeta) / f"{inst}_M1_nonadj_utc.parquet")
    nom = f"FUT_{inst}_EST7"
    ruta = SQX_DIR / "user/mcp-work/futuros" / f"{nom}.csv"; ruta.parent.mkdir(parents=True, exist_ok=True)
    n, t0, t1 = 0, None, None
    with open(ruta, "w", newline="\n") as out:
        for g in range(f.num_row_groups):                     # por row group: la PC se cuelga si se carga entero
            d = f.read_row_group(g).to_pandas()
            # el índice `datetime` (UTC) es la APERTURA del minuto (verificado: hay vela 18:00 y 16:59 NY, ninguna 17:00), igual que
            # bartype=startofbar de SQX
            ix = pd.DatetimeIndex(d.index); ix = ix.tz_localize("UTC") if ix.tz is None else ix
            t = pd.Series(ix.tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7), index=d.index)
            d = d.assign(t=t.to_numpy()).reset_index(drop=True).drop_duplicates("t", keep="first")
            d = d[d.t < TOPE]
            if not len(d): continue
            t0 = t0 or d.t.iloc[0]; t1 = d.t.iloc[-1]; n += len(d)
            for tt, o, h, l, c, v in zip(d.t, d.open, d.high, d.low, d.close, d.volume):
                out.write(f"{tt:%Y.%m.%d},{tt:%H:%M},{o:.3f},{h:.3f},{l:.3f},{c:.3f},{int(v)}\n")
    r = llamar("run_cli_command", {"command": f'-data action=import symbol={nom} filepath="user/mcp-work/futuros/{nom}.csv" '
                                              f'format="Generic bar format (comma delimited)" instrument={INSTRUMENTO_FINO} timeframe=M1 bartype=startofbar'})
    print(nom, n, "barras", t0, "->", t1, ";", str(r)[:300], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
