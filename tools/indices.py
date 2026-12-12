#!/usr/bin/env python3
"""Regenera (o verifica) todos los índices y documentos derivados de `config/indices.json`, en orden.

Uso:
  python tools/indices.py --write    # regenera todo (lo mismo que hace tools/cierre.py antes de los tests)
  python tools/indices.py --check    # regenera, informa qué quedó desactualizado y deja los archivos como estaban

Motivo (acción 6 del plan del generador, 2026-12-11): la lista de generadores estaba escrita a mano en `tools/cierre.py` y le faltaban
CANASTAS_VIGENTES y EDGES_PROBABLES; los índices se desactualizaban sin que nada lo dijera. Ahora hay una sola lista y un test que exige
que todo documento generado tenga su generador en ella.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/indices.json"


def generadores() -> list[list[str]]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))["generadores"]


def _cambiados() -> set[str]:
    st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=ROOT, capture_output=True, text=True).stdout
    return {l[3:].strip() for l in st.splitlines() if l.strip()}


def correr(verbose: bool = True) -> int:
    mal = 0
    for c in generadores():
        r = subprocess.run([sys.executable, *c], cwd=ROOT, capture_output=True, text=True)
        if verbose:
            print(("ok   " if not r.returncode else "FALLA"), " ".join(c))
        if r.returncode:
            mal += 1
            print((r.stdout + r.stderr)[-600:])
    return mal


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.write:
        return 1 if correr() else 0
    antes = _cambiados()
    mal = correr(verbose=False)
    nuevos = sorted(_cambiados() - antes)
    for f in nuevos:                                           # sólo se restaura lo que estaba limpio antes de correr
        if (ROOT / f).exists() and subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=ROOT, capture_output=True).returncode == 0:
            subprocess.run(["git", "checkout", "--", f], cwd=ROOT, check=True)
        else:
            (ROOT / f).unlink(missing_ok=True)
    for f in nuevos:
        print(f"desactualizado: {f}")
    print(f"{len(nuevos)} archivos desactualizados, {mal} generadores con falla")
    return 1 if (nuevos or mal) else 0


if __name__ == "__main__":
    raise SystemExit(main())
