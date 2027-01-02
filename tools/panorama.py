#!/usr/bin/env python3
"""Genera docs/PANORAMA.md: estrategias con su valor y su puesto, datos y recetas, para el contexto del agente. Sin --write, lo muestra.

`--parte estrategias`, `--parte datos` y `--parte probado` imprimen un tercio ya escrito, sin calcular nada: las llama el gancho que abre la sesión, que corta cada salida en 10.000 caracteres."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))


def parte(cual: str, raiz: Path) -> str:
    a, b = (raiz / "docs/PANORAMA.md").read_text(encoding="utf-8").split("\n## Datos", 1)
    b, c = b.split("\n## Ya probado", 1)
    return {"estrategias": a, "datos": "## Datos" + b, "probado": "## Ya probado" + c}[cual].strip()


if __name__ == "__main__":
    if "--parte" in sys.argv: print(parte(sys.argv[sys.argv.index("--parte") + 1], ROOT)); sys.exit(0)
    from edgelab.research import panorama as P
    t = P.pagina(ROOT)
    if "--write" in sys.argv: (ROOT / "docs/PANORAMA.md").write_text(t, encoding="utf-8", newline="\n"); print("escrito docs/PANORAMA.md")
    else: print(t)
