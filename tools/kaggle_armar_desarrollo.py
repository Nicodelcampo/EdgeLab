#!/usr/bin/env python3
"""Arma en Kaggle los datos de desarrollo del forward (< 2026-10-01) sin la PC de Nico, y calibra.

Reconstruye, con los mismos descargadores del repo, lo que `subir_desarrollo_kaggle.py` subiría desde la PC:
- data/macro_risk_premia/*.parquet   ← `macro_risk_premia_20261127._fetch_all` (Yahoo v8, period2 = 2026-10-01: la fuente no devuelve
                                        nada desde el corte)
- data/fabrica_primas_prop/*.parquet ← `descargar_primas_diarias.main` (Yahoo v8, mismo corte)
- data/m1nt8/cboe_volatility_daily.parquet ← el dataset privado adjunto `edgelab-nt8-m1-futuros`, leyendo sólo filas < 2026-10-01

Escribe /kaggle/working/desarrollo_forward/{data/…, MANIFIESTO.json} (con el mismo armado y recorte que la subida desde la PC) para que
el notebook semanal lo adjunte como salida de este notebook, y con `calibrar` corre `forward_eproceso.calibrar` y copia
CALIBRACION.json a /kaggle/working/salida. El caché del metasimulador (catálogo y universo V2) no se reconstruye acá: sin él, la paridad
del motor queda SIN_CACHE y la regeneración del 1 de enero necesita otro camino (ver docs/forward/KAGGLE_FORWARD.md).

Notebook (privado, con internet, con `nicolasbuttaro/edgelab-nt8-m1-futuros` adjunto):
  !git clone -q -b claude/forward-eproceso-motor-20270101 https://github.com/Nicodelcampo/EdgeLab.git /tmp/EdgeLab
  !cd /tmp/EdgeLab && python tools/kaggle_armar_desarrollo.py calibrar
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT, ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import subir_desarrollo_kaggle as S  # noqa: E402

ENTRADA = Path(os.environ.get("EDGELAB_KAGGLE_INPUT", "/kaggle/input"))
TRABAJO = Path(os.environ.get("EDGELAB_KAGGLE_WORKING", "/kaggle/working"))
CORTE_TS = pd.Timestamp("2026-10-01")
FUENTES_SIN_CACHE = tuple((pat, ob) for pat, ob in S.FUENTES if "metasimu_cache" not in pat)


def leer_antes_del_corte(p: Path) -> pd.DataFrame:
    """Lee un parquet trayendo sólo filas < 2026-10-01 cuando el filtro se puede empujar a la lectura; si no, lee y recorta."""
    import pyarrow as pa
    import pyarrow.dataset as ds
    import pyarrow.parquet as pq
    sch = pq.read_schema(p)
    meta = json.loads((sch.metadata or {}).get(b"pandas", b"{}") or b"{}")
    cols = [c for c in meta.get("index_columns", []) if isinstance(c, str)] + ["fecha"]
    for c in cols:
        if c not in sch.names:
            continue
        t = sch.field(c).type
        if pa.types.is_timestamp(t):
            lim = CORTE_TS.tz_localize(t.tz) if t.tz else CORTE_TS
            return ds.dataset(p).to_table(filter=ds.field(c) < pa.scalar(lim.to_pydatetime(), type=t)).to_pandas()
        if pa.types.is_integer(t) and c == "fecha":
            return ds.dataset(p).to_table(filter=ds.field(c) < S.CORTE).to_pandas()
    df, _ = S.recortar(pd.read_parquet(p))
    return df


def cboe(entrada: Path = ENTRADA, root: Path = ROOT) -> Path | None:
    cands = [c for c in entrada.rglob("cboe_volatility_daily.parquet") if not any(w in str(c).lower() for w in S.PROHIBIDAS)]
    if not cands:
        return None
    if len(cands) > 1:
        raise SystemExit(f"hay {len(cands)} cboe_volatility_daily.parquet adjuntos; tiene que haber uno")
    df = leer_antes_del_corte(cands[0])
    f = S.fechas_tabla(df)
    if f is not None and len(f) and np.nanmax(f) >= S.CORTE:
        raise SystemExit("cboe: quedó una fecha ≥ 2026-10-01")
    dst = root / "data/m1nt8/cboe_volatility_daily.parquet"
    dst.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(dst)
    return dst


def descargar(root: Path = ROOT) -> None:
    import descargar_primas_diarias as D
    import macro_risk_premia_20261127 as M
    for d in (root / "data/macro_risk_premia", root / "data/fabrica_primas_prop"):
        if d.exists() and any(d.iterdir()):
            raise SystemExit(f"{d} ya tiene archivos: el armado parte de un clon limpio")
    M.DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = M._fetch_all()
    print(f"macro_risk_premia: {df.shape[1]} series, {df.index.min().date()} .. {df.index.max().date()}", flush=True)
    D.main()


def armar(destino: Path | None = None, root: Path = ROOT) -> dict:
    destino = Path(destino or TRABAJO / "desarrollo_forward")
    man = S.armar(destino, root, fuentes=FUENTES_SIN_CACHE, origen="reconstruido en Kaggle con los descargadores del repo")
    ultima = max((v.get("ultima", 0) for v in man["archivos"].values()), default=0)
    if ultima >= S.CORTE:
        raise SystemExit("el armado quedó con fechas ≥ 2026-10-01")
    print(f"armado: {len(man['archivos'])} archivos, última fecha {ultima}", flush=True)
    return man


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("armar", "calibrar"))
    x = ap.parse_args(argv)
    descargar()
    print("cboe:", cboe())
    armar()
    if x.cmd == "calibrar":
        import forward_eproceso as FE
        FE.calibrar()
        out = TRABAJO / "salida"
        out.mkdir(parents=True, exist_ok=True)
        shutil.copy2(FE.CALIB, out / FE.CALIB.name)
        print("salida:", out / FE.CALIB.name)


if __name__ == "__main__":
    main()
