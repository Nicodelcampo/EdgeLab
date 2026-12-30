#!/usr/bin/env python3
"""Frena la escritura de un índice si a la copia le faltan archivos: con una copia parcial de git el índice sale recortado y borra entradas ajenas (pasó dos veces el 2026-12-29).

Uso desde un generador: `exigir(ROOT, "docs", ".md")` justo antes de escribir."""
from __future__ import annotations

import subprocess
from pathlib import Path


def faltan(raiz: Path, carpeta: str, sufijo: str) -> list[str]:
    """Archivos que git conoce pero esta copia no trajo (sparse checkout). Un borrado de verdad no cuenta."""
    r = subprocess.run(["git", "ls-files", "-t", "--", carpeta], cwd=raiz, capture_output=True, text=True, encoding="utf-8")
    return [x[2:] for x in r.stdout.splitlines() if x.startswith("S ") and x.endswith(sufijo) and not (raiz / x[2:]).exists()]


def exigir(raiz: Path, carpeta: str, sufijo: str) -> None:
    f = faltan(raiz, carpeta, sufijo)
    if f: raise SystemExit(f"COPIA PARCIAL: faltan {len(f)} archivos {sufijo} de {carpeta}/ (ej. {f[0]}). El índice saldría recortado; no se escribe. Traelos con: git sparse-checkout add '/{carpeta}/**/*{sufijo}'")
