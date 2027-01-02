"""Analizar cada texto una sola vez: el resultado se guarda con la huella del contenido y sólo se rehace lo que cambió.

Medido el 2026-12-30: el cierre tardaba 3,5 minutos y 130 segundos eran releer los mismos dos mil archivos en cuatro controles. No saltea
ningún control: si el texto, el código que lo analiza o Python cambian, se calcula de nuevo. Sin carpeta `runs/` (el CI) anda igual, sin guardar.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any, Callable, Iterable

ROOT = Path(__file__).resolve().parents[2]


def analizar(nombre: str, textos: Iterable[tuple[str, str]], funcion: Callable[[str], Any], codigo: Path, extra: str = "", raiz: Path | None = None) -> dict[str, Any]:
    """{clave: funcion(texto)} para cada (clave, texto). `funcion` depende sólo del texto y devuelve algo que entra en JSON; `codigo` es el archivo
    donde está escrita (si cambia, no se usa lo guardado) y `extra`, cualquier otra cosa de la que dependa."""
    ruta = (raiz or ROOT) / "runs" / "cache" / f"{nombre}.json"; version = hashlib.sha256(codigo.read_bytes() + f"{extra}|{sys.version}".encode()).hexdigest()[:16]
    try: v = json.loads(ruta.read_text(encoding="utf-8")); antes = v["datos"] if v["version"] == version else {}
    except (OSError, ValueError, KeyError, TypeError): antes = {}
    ahora: dict[str, Any] = {}; r = {}
    for clave, t in textos:
        h = hashlib.sha256(t.encode("utf-8", "surrogatepass")).hexdigest()[:24]
        if h not in ahora: ahora[h] = antes[h] if h in antes else funcion(t)
        r[clave] = ahora[h]
    if ahora.keys() != antes.keys() and ruta.parents[1].is_dir():
        try: ruta.parent.mkdir(exist_ok=True); tmp = ruta.with_suffix(f".{os.getpid()}"); tmp.write_text(json.dumps(dict(version=version, datos=ahora), ensure_ascii=False), encoding="utf-8"); tmp.replace(ruta)
        except OSError: pass                                            # sin disco o sin permiso: anda igual, sólo que más lento
    return r


def _firma(p: Path) -> str:
    """Contenido si el archivo es chico; tamaño y fecha si es de datos (leerlo entero costaría lo que se quiere ahorrar)."""
    s = p.stat(); return hashlib.sha256(p.read_bytes()).hexdigest()[:20] if s.st_size < 2_000_000 else f"{s.st_size}-{s.st_mtime_ns}"


def recordar(nombre: str, clave: str, calcula: Callable[[], Any], archivos: Iterable[Path], raiz: Path | None = None) -> Any:
    """Resultado de `calcula()`, guardado hasta que cambie algo de lo que depende: los `archivos` de datos y configuración que se nombran y TODO módulo del
    repo que estaba cargado al terminar (salvo la línea de comandos). Devuelve algo que entra en JSON. Si falta un archivo, calcula y no guarda."""
    raiz = raiz or ROOT; ruta = raiz / "runs" / "cache" / nombre / f"{hashlib.sha256(clave.encode()).hexdigest()[:24]}.json"
    try:
        v = json.loads(ruta.read_text(encoding="utf-8"))
        if v["clave"] == clave and all(_firma(Path(p)) == h for p, h in v["depende"].items()): return v["valor"]
    except (OSError, ValueError, KeyError, TypeError): pass
    valor = json.loads(json.dumps(calcula()))
    try:
        codigo = {Path(f).resolve() for m in list(sys.modules.values()) if (f := getattr(m, "__file__", None)) and str(f).endswith(".py")}
        depende = {str(p): _firma(p) for p in [*map(Path, archivos), *(p for p in codigo if p.is_relative_to(ROOT / "edgelab") and not p.name.startswith(("cli_", "__main__")))]}
        if ruta.parents[2].is_dir(): ruta.parent.mkdir(parents=True, exist_ok=True); tmp = ruta.with_suffix(f".{os.getpid()}"); tmp.write_text(json.dumps(dict(clave=clave, valor=valor, depende=depende), ensure_ascii=False), encoding="utf-8"); tmp.replace(ruta)
    except OSError: pass
    return valor
