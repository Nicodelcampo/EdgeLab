"""Registro único de estado de bloques, órdenes y reglas para los motores de EdgeLab."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

RUTA_DEFECTO = Path(__file__).resolve().parents[1] / "config" / "bloques_estado.json"


def cargar_estado_bloques(path: str | Path | None = None) -> dict[str, dict[str, Any]]:
    """Carga `bloques_estado.json` indexado por `id`."""
    ruta = Path(path) if path is not None else RUTA_DEFECTO
    data = json.loads(ruta.read_text(encoding="utf-8"))
    bloques = data.get("bloques", [])
    out: dict[str, dict[str, Any]] = {}
    for b in bloques:
        bid = str(b["id"])
        if bid in out:
            raise ValueError(f"Bloque duplicado en registro: {bid!r}")
        out[bid] = dict(b)
    return out


def bloques_habilitados(
    motor: str | None = None,
    estados: tuple[str, ...] = ("VALIDADO", "CANDIDATO"),
    solo_prop: bool = False,
    path: str | Path | None = None,
) -> set[str]:
    """Devuelve los IDs habilitados para `motor` según estado y compatibilidad prop."""
    reg = cargar_estado_bloques(path)
    estados_set = set(estados)
    out: set[str] = set()
    for bid, b in reg.items():
        if b.get("estado") not in estados_set:
            continue
        if motor is not None and motor not in b.get("motores", []):
            continue
        if solo_prop and not bool(b.get("sin_overnight", False)):
            continue
        out.add(bid)
    return out


def bloques_rechazados(path: str | Path | None = None) -> set[str]:
    """Devuelve los IDs marcados como RECHAZADO (para bloqueo fail-closed)."""
    reg = cargar_estado_bloques(path)
    return {bid for bid, b in reg.items() if b.get("estado") == "RECHAZADO"}
