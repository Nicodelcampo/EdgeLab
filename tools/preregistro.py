#!/usr/bin/env python3
"""Pre-registro generado desde una especificación (acción 6 del plan del generador, 2026-12-11).

Uso:
  python tools/preregistro.py plantilla > spec.json                    # especificación vacía con todos los campos
  python tools/preregistro.py nuevo spec.json                          # escribe <carpeta>/PREREGISTRO.md si valida (no committea)
  python tools/preregistro.py nuevo spec.json --mostrar                # imprime sin escribir
  python tools/preregistro.py contar spec.json                         # cuenta las pruebas (registro_global preregistrado)

Lo que se completa solo (y por eso no se equivoca): el sha256 vigente de la North Star, la versión vigente de
LEER_ANTES_DE_CADA_CORRIDA, la fecha, el número de pruebas (producto de la grilla si la spec trae `grilla`) y la campaña. Lo demás lo
escribe quien pre-registra: la herramienta no inventa hipótesis, sólo arma el documento y lo pasa por `preflight.validar_preregistro`
(las mismas exigencias que `registro_global.py preregistrado`). Se escribe sólo si valida; después se committea y recién ahí se cuenta.
Las reglas de validación no cambian: esto es una forma de llenarlas, no otra.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.research.preflight import north_star_sha256, validar_preregistro  # noqa: E402

LEER_ANTES = "docs/research/LEER_ANTES_DE_CADA_CORRIDA.md"

PLANTILLA = {
    "titulo": "NOMBRE — una línea con la hipótesis",
    "carpeta": "docs/research/nombre_AAAAMMDD",
    "archivo": "PREREGISTRO.md",
    "familia": "FAMILIA_EN_MAYUSCULAS",
    "campania": "",
    "etapa": "EF3",
    "pruebas": 1,
    "grilla": {},
    "estado": "Qué etapa, qué meses decide y qué no se toca (HOLDOUT A5 sellado).",
    "origen": "",
    "antecedentes": "salida de tools/antecedentes.py: carpetas previas sobre lo mismo",
    "cambio_respecto_a_falla_previa": "",
    "potencia_previa": "efecto esperado, dispersión, N y MDE (tools/potencia_previa.py)",
    "diagnostico_de_mecanismo": "qué mueve cada perilla y cómo se lee, o «no aplica — motivo»",
    "frecuencia": "operaciones por mes esperadas y contra qué variante más frecuente se compara",
    "lectura_previa": ["§… lo que aplica de la guía"],
    "k68": "intrasesión|ajusta|excluye|delega — motivo",
    "pregunta_1": "¿gana? serie neta en meses no usados para elegir, familia de BH",
    "pregunta_2": "¿de dónde? placebos de dirección y de momento, exposición equivalente",
    "regla": "La regla congelada, con todos sus parámetros.",
    "costos": "Costos con fuente y fecha de consulta.",
    "justificacion_economica": "Quién pierde la plata que se gana y por qué.",
    "como_podria_refutarse": "Qué resultado la mata (con el MDE publicado).",
    "comandos": ["python tools/… --pre", "python tools/registro_global.py preregistrado …"],
}


def version_leer_antes(root: Path = ROOT) -> str:
    m = re.search(r"\(v(\d+)", (root / LEER_ANTES).read_text(encoding="utf-8").split("\n", 1)[0])
    if not m:
        raise SystemExit(f"no encuentro la versión en el título de {LEER_ANTES}")
    return f"v{m.group(1)}"


def n_pruebas(spec: dict) -> int:
    g = spec.get("grilla") or {}
    return math.prod(len(v) for v in g.values()) if g else int(spec["pruebas"])


def renderizar(spec: dict, root: Path = ROOT, hoy: str | None = None) -> str:
    hoy = hoy or dt.date.today().isoformat()
    falta = [k for k in ("titulo", "carpeta", "familia", "etapa", "estado", "antecedentes", "potencia_previa", "diagnostico_de_mecanismo",
                         "frecuencia", "k68", "pregunta_1", "pregunta_2", "regla", "justificacion_economica", "como_podria_refutarse")
             if not str(spec.get(k, "")).strip()]
    if falta:
        raise ValueError(f"faltan campos en la especificación: {', '.join(falta)}")
    n = n_pruebas(spec)
    L = [f"# {spec['titulo']} (pre-registro, {hoy})", "",
         f"Estado: PRE-REGISTRO. {n} prueba{'s' if n != 1 else ''}. Familia `{spec['familia']}`. Etapa {spec['etapa']}. {spec['estado']}",
         f"North Star sha256 `{north_star_sha256(root)}`."]
    if spec.get("origen"):
        L.append(f"- Origen: {spec['origen']}")
    L += ["", f"Antecedentes: {spec['antecedentes']}"]
    if spec.get("cambio_respecto_a_falla_previa"):
        L.append(f"Cambio respecto a falla previa: {spec['cambio_respecto_a_falla_previa']}")
    L += [f"Potencia previa: {spec['potencia_previa']}",
          f"Diagnóstico de mecanismo: {spec['diagnostico_de_mecanismo']}",
          f"Frecuencia: {spec['frecuencia']}",
          f"Lectura previa: LEER_ANTES_DE_CADA_CORRIDA {version_leer_antes(root)} — §0–§9:"]
    L += [f"- {x}" for x in spec.get("lectura_previa") or []]
    L += [f"K68: {spec['k68']}",
          f"Pregunta 1: {spec['pregunta_1']}",
          f"Pregunta 2: {spec['pregunta_2']}", ""]
    if spec.get("grilla"):
        L += ["## Grilla (congelada)", ""] + [f"- `{k}`: {', '.join(map(str, v))}" for k, v in spec["grilla"].items()] + \
             ["", f"{n} combinaciones = {n} pruebas.", ""]
    L += ["## Regla (congelada)", "", spec["regla"], ""]
    if spec.get("costos"):
        L += ["## Costos (con fuente)", "", spec["costos"], ""]
    L += ["## Justificación económica", "", spec["justificacion_economica"], "",
          "## Cómo podría refutarse", "", spec["como_podria_refutarse"], ""]
    if spec.get("comandos"):
        L += ["## Comandos", "", "```", *spec["comandos"], "```", ""]
    L += ["(Generado por `python tools/preregistro.py nuevo` desde la especificación; el texto es de quien pre-registra.)", ""]
    return "\n".join(L)


def destino(spec: dict, root: Path = ROOT) -> Path:
    return root / spec["carpeta"] / spec.get("archivo", "PREREGISTRO.md")


def nuevo(spec: dict, root: Path = ROOT, escribir: bool = True, hoy: str | None = None) -> tuple[str, list[str]]:
    """Renderiza, escribe y valida (sin exigir commit). Si no valida, borra lo escrito y devuelve los errores."""
    texto = renderizar(spec, root, hoy)
    f = destino(spec, root)
    if f.exists():
        return texto, [f"{f.relative_to(root)} ya existe: un pre-registro no se reescribe (se agrega una adenda)"]
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(texto, encoding="utf-8", newline="\n")
    errores = validar_preregistro(f, repo=root, exigir_commit=False)
    if errores or not escribir:
        f.unlink()
        try:
            f.parent.rmdir()
        except OSError:
            pass
    return texto, errores


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plantilla")
    p = sub.add_parser("nuevo"); p.add_argument("spec"); p.add_argument("--mostrar", action="store_true")
    p = sub.add_parser("contar"); p.add_argument("spec")
    a = ap.parse_args(argv)
    if a.cmd == "plantilla":
        print(json.dumps(PLANTILLA, indent=1, ensure_ascii=False))
        return 0
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    if a.cmd == "nuevo":
        texto, errores = nuevo(spec, escribir=not a.mostrar)
        if a.mostrar:
            print(texto)
        for e in errores:
            print(f"NO VALIDA: {e}")
        if not errores and not a.mostrar:
            print(f"escrito {destino(spec).relative_to(ROOT)} ({n_pruebas(spec)} pruebas): committealo y después `contar`")
        return 1 if errores else 0
    if a.cmd == "contar":
        sys.path.insert(0, str(ROOT / "tools"))
        from registro_global import preregistrado  # noqa: E402  (valida con exigir_commit=True)
        f = destino(spec)
        preregistrado(spec.get("campania") or Path(spec["carpeta"]).name, spec["familia"], n_pruebas(spec), f.relative_to(ROOT).as_posix())
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
