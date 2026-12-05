"""Placebo multisemilla de la fábrica SQX (ADENDA_V3, V4): por cada semilla e instrumento sintetiza el placebo (modo `barras`), lo importa y
corre EN LOTE todos los `.sqx` NULO_ de las familias pedidas. Deja las operaciones en `sqx/fabrica/<INST>_nulo_s<semilla>/trades`
(la ingesta toma la semilla del nombre de la carpeta). Borra el CSV intermedio después de importar (el símbolo queda en SQX).

  python tools/sqx_placebo_semillas.py <desde> <hasta> <familias separadas por coma> [instrumentos=NQ,ES,YM,RTY]
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqx_correr_familia import SQX_DIR  # noqa: E402
from sqx_plantillas import SIMBOLO  # noqa: E402
import sqx_placebo_local as PL  # noqa: E402
import sqx_lote as LOTE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
INSTRUMENTO_SQX = {"NQ": "USATECH.IDX_dukascopy", "ES": "USA500.IDX_dukascopy", "YM": "USA30.IDX_dukascopy", "RTY": "USATECH.IDX_dukascopy",
                   "GC": "XAUUSD_dukascopy", "EURUSD": "EURUSD_dukascopy", "GBPUSD": "GBPUSD_dukascopy", "USDJPY": "USDJPY_dukascopy"}


def _existe(simbolo) -> bool:
    from sqx_correr_familia import llamar
    d = llamar("list_data", {"filter": simbolo})
    return any(x.get("symbol") == simbolo and x.get("rows", 0) > 0 for x in (d.get("data", []) if isinstance(d, dict) else []))


def esperar_import(simbolo, csv: Path, tope_s=1200):
    """La importación de SQX es asíncrona: espera a que el símbolo figure con rows > 0 y readyToUse ANTES de borrar el CSV intermedio
    (evita borrar el archivo antes de que SQX abra el handle en Windows, bug detectado en NG b1 el 2026-12-03)."""
    import time
    from sqx_correr_familia import llamar
    t0 = time.time()
    while time.time() - t0 < tope_s:
        d = llamar("list_data", {"filter": simbolo})
        filas = [x for x in (d.get("data", []) if isinstance(d, dict) else []) if x.get("symbol") == simbolo]
        if filas and filas[0].get("rows", 0) > 0 and filas[0].get("readyToUse"):
            try:
                csv.unlink()
            except (FileNotFoundError, PermissionError):
                pass
            return
        time.sleep(3)
    raise SystemExit(f"{simbolo}: la importación no terminó en {tope_s} s")


def main(desde, hasta, familias, instrumentos="NQ,ES,YM,RTY"):
    fams = familias.split(",")
    for inst in instrumentos.split(","):
        sym = SIMBOLO[inst]
        csv = SQX_DIR / "user/mcp-work/csv" / f"{sym}-M1-.csv"
        if not csv.exists():
            from sqx_correr_familia import llamar
            llamar("export_data_csv", {"symbols": sym, "timeframe": "M1", "waitSeconds": 300})
        lote = SQX_DIR / f"user/mcp-work/lote_nulo_{inst}"
        if lote.exists(): shutil.rmtree(lote)
        lote.mkdir(parents=True)
        for f in fams:
            for p in (SQX_DIR / "user/mcp-work/fabrica" / f).glob(f"NULO_{f}__{inst}__*.sqx"): shutil.copy(p, lote / p.name)
        for s in range(int(desde), int(hasta) + 1):
            nom = f"NULO_{sym}_M1_b{s}"
            if not _existe(nom):                     # misma semilla = mismo placebo: si ya está importado no se rehace
                PL.main(str(csv), sym, INSTRUMENTO_SQX[inst], s, "barras")
                esperar_import(nom, SQX_DIR / "user/mcp-work/nulos" / f"{nom}.csv")
            sys.argv = ["sqx_lote.py"]
            LOTE.main(inst, f"user/mcp-work/lote_nulo_{inst}", str(ROOT / "sqx/fabrica" / f"{inst}_nulo_s{s}"), "--nulo", f"b{s}")
            print("listo", inst, "semilla", s, flush=True)
            import sqx_vivo; sqx_vivo.main()                 # resultados en vivo tras cada lote
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
