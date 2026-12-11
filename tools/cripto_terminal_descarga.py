#!/usr/bin/env python3
"""Baja a la carpeta SELLADA los zips públicos de Binance UM (klines 1d y 4h, fundingRate) de los meses TERMINAL (>= 2026-10).
No abre ni parsea nada (sólo escribe bytes): el contenido se lee únicamente en el kernel de Kaggle con acta registrada.
  python tools/cripto_terminal_descarga.py 2026-10 2026-11"""
import concurrent.futures, sys, time
from pathlib import Path
from urllib.parse import quote
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "tools"))
import cripto_pit as CP  # noqa: E402
DEST = Path("C:/EdgeLab/sellado/cripto_terminal_SELLADO")


def una(arg):
    sym, ym, tipo = arg
    url = {"1d": f"{CP.VIS}/data/futures/um/monthly/klines/{sym}/1d/{sym}-1d-{ym}.zip",
           "4h": f"{CP.VIS}/data/futures/um/monthly/klines/{sym}/4h/{sym}-4h-{ym}.zip",
           "fr": f"{CP.VIS}/data/futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{ym}.zip"}[tipo]
    f = DEST / tipo / f"{sym}-{tipo}-{ym}.zip"
    if f.exists() and f.stat().st_size: return "ya"
    b = CP._get(quote(url, safe=":/"), timeout=20)
    if b is None: return "404"
    f.write_bytes(b); return "ok"


def main(meses):
    assert all(m >= "2026-10" for m in meses), "sólo meses TERMINAL"
    for t in ("1d", "4h", "fr"): (DEST / t).mkdir(parents=True, exist_ok=True)
    (DEST / "SELLADO.txt").open("a", encoding="utf-8").write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} cripto_terminal_descarga {meses}: datos TERMINAL, no mirar; sólo kernel con acta\n")
    tareas = [(s, m, t) for s in CP.simbolos() for m in meses for t in ("1d", "4h", "fr")]
    with concurrent.futures.ThreadPoolExecutor(24) as ex: r = list(ex.map(una, tareas))
    print({k: r.count(k) for k in set(r)}, len(tareas))


if __name__ == "__main__":
    main(sys.argv[1:])
