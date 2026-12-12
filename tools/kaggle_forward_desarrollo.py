#!/usr/bin/env python3
"""Corre en un notebook de Kaggle las dos piezas del forward que usan SÓLO datos de desarrollo (2026-12-11).

- `calibrar`: `tools/forward_eproceso.py calibrar` (σ, cotas y drawdown de corte con DESC+REP < 2026-10-01).
- `motor2027`: `tools/motor_v3c_regenerar_20270101.py` (cartera V3-C 2027; se niega antes del 2027-01-01).

Datos: el dataset privado `edgelab-desarrollo-forward` que sube una vez `tools/subir_desarrollo_kaggle.py` (adjunto al notebook). Este
script lo encuentra en /kaggle/input, lo enlaza como `data/` del repo clonado y deja la salida en /kaggle/working/salida/. No lee ni monta
ningún dataset sellado y no imprime precios.

Notebook (Python, script, privado, con internet, dataset `edgelab-desarrollo-forward` adjunto):
  !git clone -q --depth 50 -b claude/forward-eproceso-motor-20270101 https://github.com/Nicodelcampo/EdgeLab /kaggle/working/EdgeLab
  !cd /kaggle/working/EdgeLab && python tools/kaggle_forward_desarrollo.py calibrar        # o motor2027
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

ENTRADA = Path(os.environ.get("EDGELAB_KAGGLE_INPUT", "/kaggle/input"))
TRABAJO = Path(os.environ.get("EDGELAB_KAGGLE_WORKING", "/kaggle/working"))
SUBCARPETAS = ("metasimu_cache", "macro_risk_premia", "fabrica_primas_prop", "m1nt8")
PROHIBIDAS = ("sellado", "holdout", "terminal")


def _extraer(arch: Path, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    if arch.suffix == ".zip":
        with zipfile.ZipFile(arch) as z:
            z.extractall(destino)
    else:
        with tarfile.open(arch) as t:
            try:
                t.extractall(destino, filter="data")
            except TypeError:          # Python sin el filtro: se revisan las rutas a mano
                if any(m.name.startswith(("/", "..")) or ".." in Path(m.name).parts for m in t.getmembers()):
                    raise SystemExit(f"{arch.name}: rutas fuera de la carpeta")
                t.extractall(destino)


def encontrar_datos(entrada: Path = ENTRADA, trabajo: Path = TRABAJO) -> Path:
    """Carpeta `data` del dataset de desarrollo (la que tiene MANIFIESTO.json al lado). Extrae los .tar/.zip si Kaggle no lo hizo."""
    mans = [m for m in entrada.rglob("MANIFIESTO.json") if not any(w in str(m).lower() for w in PROHIBIDAS)]
    if len(mans) != 1:
        raise SystemExit(f"hace falta exactamente un dataset de desarrollo adjunto (con MANIFIESTO.json); hay {len(mans)}")
    base = mans[0].parent
    data = base / "data"
    if data.is_dir() and any((data / s).exists() for s in SUBCARPETAS):
        return data
    archivos = [a for a in base.iterdir() if a.suffix in (".tar", ".zip") or a.name.endswith(".tar.gz")]
    if not archivos:
        raise SystemExit(f"{base}: no está la carpeta data ni un archivo comprimido con ella")
    destino = trabajo / "desarrollo"
    for a in archivos:
        _extraer(a, destino)
    cand = destino / "data" if (destino / "data").is_dir() else destino
    if not any((cand / s).exists() for s in SUBCARPETAS):
        raise SystemExit("el comprimido no trae las carpetas de data esperadas")
    return cand


def enlazar(data: Path, root: Path = ROOT) -> list[str]:
    """data/<sub> del repo → la carpeta del dataset. No pisa nada que ya exista."""
    (root / "data").mkdir(exist_ok=True)
    hechos = []
    for s in SUBCARPETAS:
        src, dst = data / s, root / "data" / s
        if not src.exists():
            continue
        if dst.exists() or dst.is_symlink():
            raise SystemExit(f"{dst} ya existe: el notebook tiene que partir de un clon limpio")
        dst.symlink_to(src, target_is_directory=True)
        hechos.append(s)
    return hechos


def _guardar(p: Path, trabajo: Path = TRABAJO) -> Path:
    out = trabajo / "salida"
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, out / p.name)
    return out / p.name


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("calibrar", "motor2027"))
    x = ap.parse_args(argv)
    data = encontrar_datos()
    print("datos de desarrollo enlazados:", ", ".join(enlazar(data)))
    man = json.loads((data.parent / "MANIFIESTO.json").read_text(encoding="utf-8")) if (data.parent / "MANIFIESTO.json").exists() else {}
    ultima = max((v.get("ultima", 0) for v in man.get("archivos", {}).values()), default=0)
    if ultima >= 20261001:
        raise SystemExit("el dataset de desarrollo trae fechas ≥ 2026-10-01: no se usa")
    if x.cmd == "calibrar":
        import forward_eproceso as FE
        FE.calibrar()
        print("salida:", _guardar(FE.CALIB))
    else:
        import motor_v3c_regenerar_20270101 as R
        R.regenerar()
        print("salida:", _guardar(R.SALIDA))


if __name__ == "__main__":
    main()
