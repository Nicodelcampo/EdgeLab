"""Contratos y validadores del catálogo de bloques del Mini-Builder Kaggle."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SECCIONES_BLOQUES = ("contextos", "gatillos", "salidas")
TIPOS_POR_SECCION = {"contextos": "contexto", "gatillos": "gatillo", "salidas": "salida"}
FUENTES_VALIDAS = {"edgelab", "paper", "sqx"}
DATOS_VALIDOS = {"ohlcv", "calendario", "cross_asset", "m1"}
FASES_VALIDAS = {"gpu_matricial", "cpu_numba"}
ID_RE = re.compile(r"^[A-Z0-9_]+$")


@dataclass(frozen=True)
class BloqueSpec:
    id: str
    tipo: str
    mecanismo_economico: str
    fuente: str
    requiere_datos: tuple[str, ...]
    parametros: dict[str, Any] = field(default_factory=dict)
    fase_compatible: str = "gpu_matricial"
    monodireccional: bool = True
    referencia: str = ""


@dataclass(frozen=True)
class ResultadoMecanismo:
    firma: str
    t_real: float
    ops_mes: float
    rho_canasta: float
    t_max_nulo: float
    lift_vs_max_nulo: float
    delta_t: float = 0.0
    pctl_nulo: float = 0.0
    t_mean_nulo: float = 0.0
    p_valor: float = 1.0
    q_fdr: float = 1.0


def firma_mecanismo(contexto_id: str, gatillo_id: str, salida_id: str) -> str:
    """Identificador canónico de un mecanismo compuesto (contexto|gatillo|salida)."""
    return f"{contexto_id}|{gatillo_id}|{salida_id}"


def cargar_catalogo(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validar_catalogo(path: str | Path) -> tuple[bool, list[str]]:
    """Valida estructura, monodireccionalidad y campos requeridos de `catalogo_bloques.json`."""
    errores: list[str] = []
    try:
        data = cargar_catalogo(path)
    except Exception as exc:  # noqa: BLE001
        return False, [f"JSON inválido: {exc}"]

    if not isinstance(data, dict):
        return False, ["La raíz del catálogo debe ser un objeto JSON"]

    for clave in ("version", "estado", "reglas", "contextos", "gatillos", "salidas", "lista_negra"):
        if clave not in data:
            errores.append(f"Falta clave raíz requerida: {clave}")

    ids_vistos: set[str] = set()
    for seccion in SECCIONES_BLOQUES:
        bloques = data.get(seccion, [])
        if not isinstance(bloques, list):
            errores.append(f"'{seccion}' debe ser una lista")
            continue
        tipo_esp = TIPOS_POR_SECCION[seccion]
        for idx, b in enumerate(bloques):
            pref = f"{seccion}[{idx}]"
            if not isinstance(b, dict):
                errores.append(f"{pref}: debe ser un objeto")
                continue
            bid = b.get("id", "")
            if not isinstance(bid, str) or not ID_RE.match(bid):
                errores.append(f"{pref}: id inválido {bid!r} (solo A-Z, 0-9, _)")
            elif bid in ids_vistos:
                errores.append(f"{pref}: id duplicado {bid!r}")
            else:
                ids_vistos.add(bid)

            if b.get("tipo") != tipo_esp:
                errores.append(f"{pref} ({bid}): tipo debe ser {tipo_esp!r}, recibido {b.get('tipo')!r}")
            if b.get("monodireccional") is not True:
                errores.append(f"{pref} ({bid}): monodireccional debe ser true (prohibido mezclar cont/rev)")
            if b.get("fuente") not in FUENTES_VALIDAS:
                errores.append(f"{pref} ({bid}): fuente inválida {b.get('fuente')!r}")
            if b.get("fase_compatible") not in FASES_VALIDAS:
                errores.append(f"{pref} ({bid}): fase_compatible inválida {b.get('fase_compatible')!r}")
            mech = b.get("mecanismo_economico", "")
            if not isinstance(mech, str) or len(mech.strip()) < 10:
                errores.append(f"{pref} ({bid}): mecanismo_economico demasiado corto o ausente")
            req = b.get("requiere_datos")
            if not isinstance(req, list) or not req or any(d not in DATOS_VALIDOS for d in req):
                errores.append(f"{pref} ({bid}): requiere_datos inválido {req!r}")
            if not isinstance(b.get("parametros"), dict):
                errores.append(f"{pref} ({bid}): parametros debe ser un dict")

    return len(errores) == 0, errores
