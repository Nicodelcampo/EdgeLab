#!/usr/bin/env python3
"""Hook PreToolUse fail-closed para agentes (Claude Code) en EdgeLab.

Bloquea:
  1. Lecturas, búsquedas o comandos que referencien rutas/datasets HOLDOUT sellados.
  2. Ediciones directas sobre archivos autogenerados declarados en `config/indices.json`.

Exit codes:
  0 — permitido
  2 — bloqueado (motivo en stderr)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

MARCADORES_SELLADO = (
    "holdout_sellado",
    "series_holdout",
    "edgelab-holdout-sellado",
    "dukascopy_holdout_sellado",
)

HERRAMIENTAS_EDICION = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def _salidas_generadas(root: Path) -> set[str]:
    cfg = root / "config" / "indices.json"
    if not cfg.exists():
        return set()
    try:
        data = json.loads(cfg.read_text(encoding="utf-8"))
        return {str(s).replace("\\", "/").lstrip("./") for s in data.get("salidas", [])}
    except (OSError, ValueError):
        return set()


def _recolectar_textos(obj: Any) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        out: list[str] = []
        for v in obj.values():
            out.extend(_recolectar_textos(v))
        return out
    if isinstance(obj, list):
        out = []
        for v in obj:
            out.extend(_recolectar_textos(v))
        return out
    return []


def _normalizar_rel(ruta: str, root: Path) -> str:
    norm = ruta.replace("\\", "/")
    root_norm = str(root).replace("\\", "/").rstrip("/")
    if norm.lower().startswith(root_norm.lower() + "/"):
        return norm[len(root_norm) + 1 :]
    try:
        p = Path(ruta).resolve()
        return p.relative_to(root.resolve()).as_posix()
    except (OSError, ValueError):
        return norm.lstrip("./")


def evaluar_evento(payload: dict[str, Any], root: Path | None = None) -> tuple[bool, str]:
    """Evalúa un evento PreToolUse. Devuelve `(permitido, motivo)`."""
    base = Path(root) if root is not None else ROOT
    tool = str(payload.get("tool_name") or "")
    tool_input = payload.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        return True, ""

    # Bloqueo 1: rutas o datasets sellados / holdout
    for txt in _recolectar_textos(tool_input):
        low = txt.lower()
        for marcador in MARCADORES_SELLADO:
            if marcador in low:
                return (
                    False,
                    f"BLOQUEADO: acceso prohibido a datos HOLDOUT/SELLADO ({marcador}) mediante {tool}.",
                )

    # Bloqueo 2: archivos generados de config/indices.json
    if tool in HERRAMIENTAS_EDICION:
        generadas = _salidas_generadas(base)
        for key in ("file_path", "path", "notebook_path"):
            raw = tool_input.get(key)
            if not raw:
                continue
            rel = _normalizar_rel(str(raw), base)
            if rel in generadas:
                return (
                    False,
                    f"BLOQUEADO: archivo autogenerado por config/indices.json ({rel}); editá la fuente y corré `python tools/indices.py --write`.",
                )

    return True, ""


def main() -> int:
    try:
        crudo = sys.stdin.read()
    except OSError:
        return 0
    if not crudo.strip():
        return 0
    try:
        payload = json.loads(crudo)
    except ValueError:
        return 0
    if not isinstance(payload, dict):
        return 0

    ok, motivo = evaluar_evento(payload, ROOT)
    if not ok:
        print(motivo, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
