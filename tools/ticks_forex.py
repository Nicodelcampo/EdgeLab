#!/usr/bin/env python3
"""Ticks de Forex y oro al contado listos para la nube: un archivo por mes de sesión y su versión de un segundo.

  python tools/ticks_forex.py EURUSD <salida> <origen> [<origen> ...]

Cada `origen` es una carpeta con un archivo por día (`AAAA-MM-DD.bin` de JForex o `AAAA-MM-DD.parquet` de `dukascopy_descarga.py`) o un parquet grande ya armado (`EURUSD_ticks.parquet`). Un día que está en dos orígenes se toma del primero.

Escribe `<salida>/EURUSD/ticks_AAAAMM.parquet`, `s1_AAAAMM.parquet` y `MANIFIESTO.json`. El mes es el de la sesión de CME, no el de UTC: así un mes para explorar no trae ni un minuto de uno reservado. Nada desde la apertura de la sesión del 2026-10-01: los días posteriores ni se abren."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import HOLDOUT_APERTURA_UTC_NS  # noqa: E402
from edgelab.research.fuentes_ticks import _td  # noqa: E402
from tools.empaquetar_dukascopy_jforex import leer as leer_bin  # noqa: E402

COLUMNAS = ["time_utc_ns", "bid", "ask", "bid_vol", "ask_vol"]; DIA_NS = 86_400_000_000_000


def dias(origenes: list[Path]) -> Iterator[pd.DataFrame]:
    """Un día UTC por vez, en orden, sin abrir los posteriores a la frontera."""
    tope = pd.Timestamp(HOLDOUT_APERTURA_UTC_NS, unit="ns").strftime("%Y-%m-%d"); D: dict[str, tuple[Path, list[int]]] = {}
    for o in origenes:
        nuevos: dict[str, tuple[Path, list[int]]] = {}
        if o.is_dir():
            for f in sorted([*o.glob("*.bin"), *o.glob("*.parquet")]): nuevos.setdefault(f.stem, (f, []))
        else:
            pf = pq.ParquetFile(o); c = pf.schema_arrow.get_field_index("time_utc_ns")
            for g in range(pf.num_row_groups):
                e = pf.metadata.row_group(g).column(c).statistics
                for d in range(int(e.min) // DIA_NS, int(e.max) // DIA_NS + 1): nuevos.setdefault(pd.Timestamp(d * DIA_NS).strftime("%Y-%m-%d"), (o, []))[1].append(g)
        for d, x in nuevos.items(): D.setdefault(d, x)
    if any(pd.isna(pd.to_datetime(d, format="%Y-%m-%d", errors="coerce")) for d in D): raise ValueError(f"nombre de archivo que no es una fecha AAAA-MM-DD: {[d for d in D if len(d) != 10][:3]}")
    for d in sorted(D):
        if d > tope: continue
        f, g = D[d]; t = leer_bin(f) if f.suffix == ".bin" else pq.ParquetFile(f).read_row_groups(g, columns=COLUMNAS).to_pandas() if g else pd.read_parquet(f, columns=COLUMNAS)
        fuera = t.time_utc_ns // DIA_NS != pd.Timestamp(d).value // DIA_NS
        if not g and fuera.any(): raise ValueError(f"{f}: trae {int(fuera.sum())} ticks de otro día; ¿la hora está en UTC?")
        yield t[~fuera & (t.time_utc_ns < HOLDOUT_APERTURA_UTC_NS)]


def segundos(t: pd.DataFrame) -> pd.DataFrame:
    """Lo último cotizado en cada segundo con cotizaciones, sus extremos y cuántas hubo. Sin puntas inválidas. La hora es la de INICIO: ese precio se conoce recién al terminar el segundo."""
    t = t[(t.bid > 0) & (t.ask >= t.bid)]; k = t.time_utc_ns.to_numpy() // 1_000_000_000
    if not len(k): return pd.DataFrame(columns=["time_utc_ns", "bid", "ask", "bid_min", "bid_max", "ask_min", "ask_max", "n"])
    i = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); u = np.r_[i[1:], len(k)] - 1; b, a = t.bid.to_numpy(), t.ask.to_numpy()
    return pd.DataFrame(dict(time_utc_ns=k[i] * 1_000_000_000, bid=b[u], ask=a[u], bid_min=np.minimum.reduceat(b, i), bid_max=np.maximum.reduceat(b, i), ask_min=np.minimum.reduceat(a, i), ask_max=np.maximum.reduceat(a, i), n=(u - i + 1).astype(np.int32)))


def armar(simbolo: str, salida: Path, origenes: list[Path]) -> dict[str, Any]:
    out = salida / simbolo; out.mkdir(parents=True, exist_ok=True); M: dict[str, Any] = {}; W: dict[str, pq.ParquetWriter] = {}; mes = ""; cola = pd.DataFrame(columns=COLUMNAS)

    def cerrar() -> None:
        for k, w in W.items(): w.close(); f = out / f"{k}_{mes}.parquet"; (out / f"{f.name}.part").replace(f); M[mes][f"sha256_{k}"] = hashlib.sha256(f.read_bytes()).hexdigest()
        W.clear()

    def guardar(t: pd.DataFrame, ses: int) -> None:
        nonlocal mes
        if str(ses // 100) != mes: cerrar(); mes = str(ses // 100)
        n = t.time_utc_ns.to_numpy(); m = M.setdefault(mes, dict(ticks=0, sesiones=[], desordenados=0, puntas_invalidas=0, bid_min=np.inf, bid_max=0.0)); des = int((np.diff(n) < 0).sum())
        if des: t = t.sort_values("time_utc_ns", kind="stable")
        ok = (t.bid > 0) & (t.ask >= t.bid); m["ticks"] += len(t); m["sesiones"].append(ses); m["desordenados"] += des; m["puntas_invalidas"] += int((~ok).sum())
        if ok.any(): m["bid_min"] = min(m["bid_min"], float(t.bid[ok].min())); m["bid_max"] = max(m["bid_max"], float(t.bid[ok].max()))
        for k, x in (("ticks", t[COLUMNAS].astype({"time_utc_ns": "int64", "bid": "float64", "ask": "float64", "bid_vol": "float32", "ask_vol": "float32"})), ("s1", segundos(t))):
            tb = pa.Table.from_pandas(x, preserve_index=False)
            if k not in W: W[k] = pq.ParquetWriter(out / f"{k}_{mes}.parquet.part", tb.schema, compression="zstd")
            W[k].write_table(tb)

    for t in dias(origenes):
        t = pd.concat([cola, t], ignore_index=True) if len(cola) else t
        if not len(t): continue
        s = _td(t.time_utc_ns.to_numpy()); u = np.unique(s)
        for x in u[:-1]: guardar(t[s == x], int(x))
        cola = t[s == u[-1]]                                                  # la sesión sigue en el día UTC siguiente
    if len(cola): guardar(cola, int(_td(cola.time_utc_ns.to_numpy()[-1:])[0]))
    cerrar()
    todas = {x for m in M.values() for x in m["sesiones"]}; H = pd.bdate_range(str(min(todas)), str(max(todas))) if todas else []
    r = dict(simbolo=simbolo, origenes=[str(o) for o in origenes], ticks=sum(m["ticks"] for m in M.values()), desde=min(todas, default=None), hasta=max(todas, default=None), sin_datos=[int(d.strftime("%Y%m%d")) for d in H if int(d.strftime("%Y%m%d")) not in todas], meses=M)
    (out / "MANIFIESTO.json").write_text(json.dumps(r, indent=1), encoding="utf-8"); return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("simbolo"); ap.add_argument("salida", type=Path); ap.add_argument("origenes", type=Path, nargs="+"); a = ap.parse_args()
    R = armar(a.simbolo, a.salida, a.origenes); print(R["simbolo"], "ticks", R["ticks"], "sesiones", R["desde"], "a", R["hasta"], "| días hábiles sin datos", len(R["sin_datos"]))
