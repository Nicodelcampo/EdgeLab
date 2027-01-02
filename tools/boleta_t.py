#!/usr/bin/env python3
"""Boleta de la canasta intradía T+R+Z en NQ, un micro cada una; o de T sola, con uno o dos micros según las diez causas. Nunca manda órdenes.

  python tools/boleta_t.py                    # las tres, cómo están ahora
  python tools/boleta_t.py --esperar          # mira cada minuto y avisa cuando algo cambia
  python tools/boleta_t.py --solo-t           # T sola, con causas
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

from edgelab.live_swing import boleta_t as T, vivo  # noqa: E402


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("--esperar", action="store_true"); a.add_argument("--solo-t", action="store_true"); a.add_argument("--json", action="store_true"); a = a.parse_args()
    M: dict = {}; antes = None; mirar, decir = (vivo.t_nq, T.texto) if a.solo_t else (vivo.canasta_nq, T.texto_canasta)
    while True:
        try: r = mirar(memoria=M)
        except (RuntimeError, OSError, KeyError, IndexError) as e:
            if not a.esperar: raise
            print(f"sin datos, reintento en un minuto: {e}", flush=True); time.sleep(60); continue
        clave = (r["estado"], r.get("lado"), r.get("stop"), *((x.get("estado"), x.get("minuto"), x.get("objetivo")) for x in (r.get("R") or {}, r.get("Z") or {})))
        if clave != antes: print((json.dumps(r, ensure_ascii=False) if a.json else decir(r)) + "\n", flush=True)
        antes = clave
        if not a.esperar or r["estado"] in ("NO_OPERA", "CERRO") or (a.solo_t and r["estado"] == "TERMINADA"): return 0
        time.sleep(60)


if __name__ == "__main__": raise SystemExit(main())
