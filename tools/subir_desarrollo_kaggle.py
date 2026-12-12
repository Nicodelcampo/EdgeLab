#!/usr/bin/env python3
"""SUBIDA ÚNICA del caché de desarrollo a un dataset privado de Kaggle, para correr el forward y el motor sin la PC (2026-12-11).

Nico pidió (2026-12-11) no tener que correr nada en su PC. Los datos de desarrollo que usan `tools/forward_eproceso.py` (calibración,
empalme y paridad) y `tools/motor_v3c_regenerar_20270101.py` existen sólo en `data/` de su PC. Este script los sube UNA vez:

  data/metasimu_cache/catalogo_v2.parquet, data/metasimu_cache/universo_v2.npz, data/metasimu_cache/barras_v2/*.parquet,
  data/macro_risk_premia/*.parquet, data/fabrica_primas_prop/*.parquet, data/m1nt8/cboe_volatility_daily.parquet

Reglas:
- Nada de 2026-10-01 en adelante (HOLDOUT-A4): las tablas con fechas se copian recortadas a < 2026-10-01; el universo del caché se exige
  entero anterior (si no, no se sube nada). El dataset no es sellado: por eso no puede llevar TERMINAL.
- El nombre del dataset no lleva «sellado», «holdout» ni «terminal» (los puentes de Kaggle bloquean esos nombres a propósito).
- Escribe `MANIFIESTO.json` (archivo, filas, primera y última fecha, sha256) y no imprime precios.

Uso (una vez, en la PC de Nico, con la CLI de Kaggle configurada):
  python tools/subir_desarrollo_kaggle.py                      # arma C:\\EdgeLab\\desarrollo_forward, verifica y crea el dataset
  python tools/subir_desarrollo_kaggle.py --solo-armar         # arma y verifica sin subir (para revisar el manifiesto)
  python tools/subir_desarrollo_kaggle.py --nueva-version      # si el dataset ya existe
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CORTE = 20261001
SLUG = "edgelab-desarrollo-forward"
PROHIBIDAS = ("sellado", "holdout", "terminal")
DESTINO_DEF = Path(r"C:\EdgeLab\desarrollo_forward") if sys.platform == "win32" else ROOT / "tmp/desarrollo_forward"
FUENTES = (  # (patrón relativo a ROOT, obligatorio)
    ("data/metasimu_cache/catalogo_v2.parquet", True),
    ("data/metasimu_cache/universo_v2.npz", True),
    ("data/metasimu_cache/barras_v2/*.parquet", False),
    ("data/macro_risk_premia/*.parquet", True),
    ("data/fabrica_primas_prop/*.parquet", True),
    ("data/m1nt8/cboe_volatility_daily.parquet", False),
)


class SubidaError(RuntimeError):
    pass


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fechas_tabla(df: pd.DataFrame) -> np.ndarray | None:
    """Fechas YYYYMMDD de una tabla: columna `fecha` si la hay; si no, el índice si es de fechas. None si la tabla no tiene fechas."""
    if "fecha" in df.columns:
        return pd.to_numeric(df["fecha"], errors="coerce").to_numpy(np.float64)
    if isinstance(df.index, pd.DatetimeIndex):
        idx = df.index.tz_convert("America/New_York").tz_localize(None) if df.index.tz is not None else df.index
        return np.asarray(idx.strftime("%Y%m%d"), dtype=np.float64)
    return None


def recortar(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Deja sólo filas < CORTE. Devuelve (tabla, filas quitadas)."""
    f = fechas_tabla(df)
    if f is None:
        return df, 0
    ok = f < CORTE
    return df.loc[ok], int((~ok).sum())


def armar(destino: Path, root: Path = ROOT, fuentes=FUENTES, origen: str | None = None) -> dict:
    destino = Path(destino)
    if destino.exists():
        shutil.rmtree(destino)
    (destino / "data").mkdir(parents=True)
    man = dict(corte=CORTE, origen=origen or str(root), archivos={})
    for patron, obligatorio in fuentes:
        hallados = sorted(root.glob(patron))
        if not hallados:
            if obligatorio:
                raise SubidaError(f"falta {patron}")
            continue
        for src in hallados:
            rel = src.relative_to(root)
            dst = destino / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            info: dict = {}
            if src.suffix == ".npz":
                z = np.load(src)
                f = z["fechas_int"].astype(np.int64)
                if int(f.max()) >= CORTE:
                    raise SubidaError(f"{rel}: el universo del caché tiene fechas ≥ {CORTE}; no se sube nada")
                shutil.copy2(src, dst)
                info.update(filas=int(len(f)), primera=int(f.min()), ultima=int(f.max()))
            else:
                df = pd.read_parquet(src)
                df2, quitadas = recortar(df)
                if quitadas:
                    df2.to_parquet(dst)
                else:
                    shutil.copy2(src, dst)
                f = fechas_tabla(df2)
                info.update(filas=int(len(df2)), recortadas=quitadas)
                if f is not None and len(f):
                    info.update(primera=int(np.nanmin(f)), ultima=int(np.nanmax(f)))
                    if np.nanmax(f) >= CORTE:
                        raise SubidaError(f"{rel}: quedó una fecha ≥ {CORTE}")
            info["sha256"] = _sha(dst)
            man["archivos"][rel.as_posix()] = info
    (destino / "MANIFIESTO.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    return man


def metadatos(destino: Path, usuario: str) -> Path:
    if any(p in SLUG for p in PROHIBIDAS):
        raise SubidaError("el nombre del dataset no puede llevar sellado, holdout ni terminal")
    p = Path(destino) / "dataset-metadata.json"
    p.write_text(json.dumps(dict(title="edgelab desarrollo forward", id=f"{usuario}/{SLUG}", licenses=[dict(name="other")]),
                            ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--destino", default=str(DESTINO_DEF))
    ap.add_argument("--usuario", default="nicolasbuttaro")
    ap.add_argument("--solo-armar", action="store_true")
    ap.add_argument("--nueva-version", action="store_true")
    x = ap.parse_args(argv)
    man = armar(Path(x.destino))
    recort = sum(v.get("recortadas", 0) for v in man["archivos"].values())
    ultima = max(v.get("ultima", 0) for v in man["archivos"].values())
    print(f"armado: {len(man['archivos'])} archivos en {x.destino}; última fecha {ultima}; {recort} filas ≥ {CORTE} quitadas")
    metadatos(Path(x.destino), x.usuario)
    if x.solo_armar:
        print("no se subió (--solo-armar). Revisar MANIFIESTO.json y volver a correr sin la opción.")
        return
    cmd = (["kaggle", "datasets", "version", "-p", x.destino, "-m", "caché de desarrollo < 2026-10-01", "-r", "tar"] if x.nueva_version
           else ["kaggle", "datasets", "create", "-p", x.destino, "-r", "tar"])
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True)
    print(f"listo: {x.usuario}/{SLUG} (privado). Avisale a Claude para lanzar la calibración en Kaggle.")


if __name__ == "__main__":
    main()
