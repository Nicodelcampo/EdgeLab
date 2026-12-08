#!/usr/bin/env python3
"""Descarga con procedencia de las series diarias de la fábrica de primas (REENCAUCE 2026-12-08, acción 1).

Mismos activos y misma transformación que `tools/descargar_primas_diarias.py`, pero hasta HOY y partido en dos:
  - desarrollo (< 2026-10-01) -> data/fabrica_primas_prop_v2/<SYM>.parquet  (para reproducir la serie ya usada)
  - forward/holdout (>= 2026-10-01) -> E:/datos_HOLDOUT_SELLADO/primas_diarias/<SYM>.parquet  (no se mira; SELLADO.txt)
Cada respuesta cruda de Yahoo se guarda comprimida con su sha256 en PROCEDENCIA.json (lo que faltaba en el repo).
El script no imprime precios ni retornos: sólo filas y fechas extremas del tramo de desarrollo.

Uso:  python tools/descargar_primas_forward.py
"""
from __future__ import annotations

import gzip, hashlib, json, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import descargar_primas_diarias as base  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "data/fabrica_primas_prop_v2"
SELLADO = Path("E:/datos_HOLDOUT_SELLADO/primas_diarias")
CORTE = pd.Timestamp("2026-10-01")


def bajar(sym: str) -> bytes:
    hasta = int(time.time())
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(sym)}"
           f"?period1={base.DESDE_TS}&period2={hasta}&interval=1d&events=div,split")
    for intento in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=45).read()
        except Exception as e:  # 429 u otro: esperar y reintentar
            print(f"  {sym}: {e} (reintento {intento + 1})", flush=True); time.sleep(10 * (intento + 1))
    raise SystemExit(f"no se pudo bajar {sym}")


def transformar(raw: bytes, ajustar: bool, invertir: bool) -> pd.DataFrame:
    base_corte = base.CORTE
    try:
        base.CORTE = pd.Timestamp("2100-01-01")           # misma limpieza que la descarga original, sin cortar
        orig = urllib.request.urlopen
        urllib.request.urlopen = lambda *a, **k: type("R", (), {"read": lambda self: raw})()
        df, _ = base._yahoo_ohlc("X", ajustar_adjclose=ajustar, invertir=invertir)
    finally:
        urllib.request.urlopen = orig; base.CORTE = base_corte
    if invertir and "fecha" not in df:
        df["fecha"] = df.index.strftime("%Y%m%d").astype(np.int64)
    return df


def main() -> int:
    DEV.mkdir(parents=True, exist_ok=True); SELLADO.mkdir(parents=True, exist_ok=True)
    (DEV / "crudo").mkdir(exist_ok=True); (SELLADO / "crudo").mkdir(exist_ok=True)
    ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with open(SELLADO / "SELLADO.txt", "a", encoding="utf-8") as f:
        f.write(f"{ahora} descargar_primas_forward - datos >= 2026-10-01: forward/holdout, no mirar; solo el runner pre-registrado\n")
    activos = [(n, s, False, inv) for n, (s, inv) in base.FX_G10.items()] + [(s, s, True, False) for s in base.ETFS_MACRO]
    proc = {}
    for nombre, sym, ajustar, inv in activos:
        raw = bajar(sym); sha = hashlib.sha256(raw).hexdigest()
        df = transformar(raw, ajustar, inv)
        dev, ho = df[df.index < CORTE], df[df.index >= CORTE]
        dev.to_parquet(DEV / f"{nombre}.parquet"); ho.to_parquet(SELLADO / f"{nombre}.parquet")
        (SELLADO / "crudo" / f"{nombre}.json.gz").write_bytes(gzip.compress(raw))   # crudo completo: incluye forward
        proc[nombre] = dict(simbolo=sym, ajustado=ajustar, invertido=inv, sha256_crudo=sha,
                            sha256_dev=hashlib.sha256((DEV / f"{nombre}.parquet").read_bytes()).hexdigest(),
                            sha256_forward=hashlib.sha256((SELLADO / f"{nombre}.parquet").read_bytes()).hexdigest(),
                            dev_desde=str(dev.index.min().date()), dev_hasta=str(dev.index.max().date()), n_dev=len(dev), n_forward=len(ho))
        print(f"{nombre:7s} dev {len(dev)} filas hasta {dev.index.max().date()} | forward {len(ho)} filas (sellado)", flush=True)
        time.sleep(1.5)
    doc = dict(fuente="Yahoo Finance v8 chart", descargado_utc=ahora, corte=str(CORTE.date()), activos=proc)
    (DEV / "PROCEDENCIA.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
    (SELLADO / "PROCEDENCIA.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
