"""Resume ticks de NT8 (parquet `*_ticks*.parquet`) en velas de un minuto con compras y ventas agresivas. No publica ticks y no lee nada desde el 2026-10-01.
Uso: python -m tools.flujo_por_minuto <carpeta de salida> <archivo de ticks> [más archivos]. Escribe `<contrato>__60s.parquet` por archivo y `MANIFIESTO.json`."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from tools.kaggle_spec_v2 import aggregate_frame, combine_partials

COLUMNAS = ["ts_utc_ns", "price_ticks", "volume", "aggressor", "contract"]


def sesion_cme(ts: pd.Series) -> pd.Series:
    """Fecha de la sesión de CME: desde las 17:00 de Chicago cuenta como el día siguiente."""
    c = pd.to_datetime(ts, utc=True).dt.tz_convert("America/Chicago").dt.tz_localize(None); return (c + pd.Timedelta(hours=7)).dt.strftime("%Y-%m-%d")


def resumir(ruta: Path, corte: pd.Timestamp) -> tuple[pd.DataFrame, dict]:
    """Velas de un minuto de un archivo y su control de totales. Un bloque que toca el corte se saltea entero, sin abrirlo."""
    pf = pq.ParquetFile(ruta); faltan = [c for c in COLUMNAS if c not in pf.schema_arrow.names]
    if faltan: raise ValueError(f"{ruta.name}: faltan columnas {faltan}; tiene {pf.schema_arrow.names}")
    cols = COLUMNAS + [c for c in ("bid_ticks", "ask_ticks") if c in pf.schema_arrow.names]; k = pf.schema_arrow.get_field_index("ts_utc_ns"); P, n, v, salteados, ultimo = [], 0, 0, 0, None
    for i in range(pf.num_row_groups):
        st = pf.metadata.row_group(i).column(k).statistics
        if st is None or not st.has_min_max: raise ValueError(f"{ruta.name}: el bloque {i} no trae mínimo y máximo de hora; no se puede respetar el corte")
        if st.max >= corte.value: salteados += 1; continue
        t = pf.read_row_group(i, columns=cols).to_pandas()
        if t.empty: continue
        if ultimo is not None and t.ts_utc_ns.iloc[0] < ultimo: raise ValueError(f"{ruta.name}: los bloques no están en orden de hora")
        ultimo = t.ts_utc_ns.iloc[-1]; n += len(t); v += int(t.volume.sum())
        t["session_date"] = sesion_cme(t.ts_utc_ns); t["contract"] = t.contract.astype(str).str.replace(" ", "_", regex=False); P.append(aggregate_frame(t, 60))
    if not P: return pd.DataFrame(), dict(archivo=ruta.name, bloques_salteados_por_corte=salteados, filas=0)
    b = combine_partials(P, 60)
    if int(b.trades.sum()) != n or int(b.volume.sum()) != v: raise ValueError(f"{ruta.name}: los totales no coinciden con los ticks")
    return b, dict(archivo=ruta.name, contratos=sorted(b.contract.unique()), desde=b.session_date.min(), hasta=b.session_date.max(), sesiones=int(b.session_date.nunique()), filas=len(b), ticks=n, volumen=v,
                   sin_clasificar=round(float(b.unknown_volume.sum() / max(v, 1)), 4), bloques_salteados_por_corte=salteados)


def main(argv: list[str]) -> int:
    if len(argv) < 2: print(__doc__); return 2
    salida = Path(argv[0]); salida.mkdir(parents=True, exist_ok=True); corte = pd.Timestamp("2026-09-30 17:00", tz="America/Chicago").tz_convert("UTC"); L = []
    for r in map(Path, argv[1:]):
        b, m = resumir(r, corte)
        if len(b):
            d = salida / f"{'+'.join(m['contratos'])}__60s.parquet"
            if any(x.get("salida") == d.name for x in L): raise ValueError(f"{r}: {d.name} ya salió de otro archivo en esta corrida; dejar una sola fuente por contrato")
            b.to_parquet(d, index=False); m |= dict(salida=d.name, sha256=hashlib.sha256(d.read_bytes()).hexdigest())
        L.append(m); print(json.dumps(m, ensure_ascii=False), flush=True)
    (salida / "MANIFIESTO.json").write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); return 0


if __name__ == "__main__": raise SystemExit(main(sys.argv[1:]))
