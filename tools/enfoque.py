#!/usr/bin/env python3
"""El enfoque de trabajo de Nico, para que llegue al agente en cada mensaje. Lo llaman los ganchos por mensaje de Claude (`.claude/settings.json`), Codex (`.codex/hooks.json`) y Gemini CLI (`.gemini/settings.json`);
AGENTS.md, CLAUDE.md y GEMINI.md lo llevan escrito arriba para los que no corren ganchos. El texto se edita sólo en `config/enfoque.md`. Uso: enfoque.py EVENTO -> JSON. Si algo falla no frena el mensaje."""
import json
import sys
from pathlib import Path


def salida(evento: str, raiz: Path) -> dict:
    from relevo import aviso
    contexto = (raiz / "config" / "enfoque.md").read_text(encoding="utf-8").strip()
    if cambios := aviso():
        contexto += "\n\n" + cambios
    return {"hookSpecificOutput": {"hookEventName": evento, "additionalContext": contexto}}


if __name__ == "__main__":
    try: print(json.dumps(salida(sys.argv[1], Path(__file__).resolve().parents[1])))
    except (OSError, IndexError): print("{}")
