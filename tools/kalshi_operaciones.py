"""Arma las operaciones reales de Kalshi de las series que se pidan, sólo de días DESC, desde el archivo público TrevorJS/kalshi-trades (2021 a enero de 2026).
Los contratos de otros días se descartan al leer, antes de guardar nada. Baja unos 6 GB de a partes y las borra; la salida va fuera del repositorio.
Por qué no la API: desde la nube rechaza la mitad de los pedidos aunque se vaya lento, y son miles.
Uso: python tools/kalshi_operaciones.py /dev/shm/kal INX KXINX KXWTI   (deja contratos.parquet y operaciones.parquet)"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

if str(Path(__file__).resolve().parents[1]) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from edgelab.holdout import a5_bloque  # noqa: E402

ORIGEN = "https://huggingface.co/datasets/TrevorJS/kalshi-trades/resolve/main"
MESES = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def dia_de(evento: str) -> int | None:
    """Día del contrato (AAAAMMDD) según su nombre: KXINX-26JUN10H1600 → 20260610. None si no se entiende."""
    m = re.match(r"[A-Z0-9]+-(\d{2})([A-Z]{3})(\d{2})(?!\d)", evento)
    return (2000 + int(m[1])) * 10000 + MESES[m[2]] * 100 + int(m[3]) if m and m[2] in MESES else None


def solo_desc(eventos) -> set[str]:
    """Los eventos de días DESC. El que no se puede fechar queda afuera."""
    return {e for e in set(eventos) if (d := dia_de(e)) and a5_bloque(d) == "DESC"}


def _leer(nombre: str, carpeta: Path, filtrar, columnas: list[str]) -> pd.DataFrame:
    """Baja un archivo, se queda sólo con las filas que pasan `filtrar` y lo borra."""
    f = carpeta / nombre
    try:
        urllib.request.urlretrieve(f"{ORIGEN}/{nombre}", f); p = pq.ParquetFile(f); partes = []
        for lote in p.iter_batches(batch_size=500_000, columns=columnas):
            x = lote.filter(filtrar(lote))
            if x.num_rows: partes.append(x.to_pandas())
    finally: f.unlink(missing_ok=True)
    print(nombre, sum(map(len, partes)), flush=True); return pd.concat(partes) if partes else pd.DataFrame(columns=columnas)


def main() -> int:
    a = argparse.ArgumentParser(); a.add_argument("carpeta", type=Path); a.add_argument("series", nargs="+"); a = a.parse_args(); raiz = Path(__file__).resolve().parents[1]
    if raiz in (a.carpeta.resolve(), *a.carpeta.resolve().parents): raise SystemExit("la salida va fuera del repositorio: es público")
    a.carpeta.mkdir(parents=True, exist_ok=True); patron = f"^({'|'.join(a.series)})-"
    def por_serie(lote): return pc.match_substring_regex(lote["event_ticker"], patron)
    columnas = ["ticker", "event_ticker", "yes_sub_title", "result", "volume", "open_time", "close_time"]
    with ThreadPoolExecutor(2) as ex: c = pd.concat(ex.map(lambda i: _leer(f"markets-{i:04d}.parquet", a.carpeta, por_serie, columnas), range(4)))
    c = c[c.event_ticker.isin(solo_desc(c.event_ticker)) & c.result.isin(["yes", "no"])]; c.to_parquet(a.carpeta / "contratos.parquet"); print("contratos DESC", len(c), flush=True)
    import pyarrow as pa
    vale = pa.array(c.ticker.unique())
    def por_contrato(lote): return pc.is_in(lote["ticker"], value_set=vale)
    with ThreadPoolExecutor(2) as ex: t = pd.concat(ex.map(lambda i: _leer(f"trades-{i:04d}.parquet", a.carpeta, por_contrato, ["ticker", "count", "yes_price", "taker_side", "created_time"]), range(16)))
    t.sort_values(["ticker", "created_time"]).to_parquet(a.carpeta / "operaciones.parquet"); print("operaciones", len(t)); return 0


if __name__ == "__main__": raise SystemExit(main())
