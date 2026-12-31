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


def _salidas() -> set[Path]:
    rutas = {ROOT / rel for rel in json.loads(CONFIG.read_text(encoding="utf-8"))["salidas"]}
    bases = [ROOT / base / "skills" for base in (".agents", ".claude")]
    nombres = {f.parent.name for base in bases for f in base.glob("*/SKILL.md")}
    rutas.update(base / nombre / "SKILL.md" for base in bases for nombre in nombres)
    return rutas


def _contenido(ruta: Path) -> bytes | None:
    return ruta.read_bytes() if ruta.is_file() else None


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
    # El estado global de Git incluye trabajo concurrente ajeno a los generadores.
    antes = {f: _contenido(f) for f in _salidas()}
    nuevos = []
    try:
        mal = correr(verbose=False)
    finally:
        for f in sorted(antes):
            original = antes.get(f)
            if _contenido(f) != original:
                nuevos.append(f.relative_to(ROOT))
                if original is None:
                    f.unlink(missing_ok=True)
                else:
                    f.write_bytes(original)
    for f in nuevos:
        print(f"desactualizado: {f}")
    print(f"{len(nuevos)} archivos desactualizados, {mal} generadores con falla")
    return 1 if (nuevos or mal) else 0


if __name__ == "__main__":
    raise SystemExit(main())
