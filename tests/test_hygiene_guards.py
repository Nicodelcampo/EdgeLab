"""Guardas rápidas de higiene arquitectónica, esquemas, hooks y coherencia CLI/SDK."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

# Baseline congelado al 2026-12-20: no agregar nuevos scripts fechados sueltos en la raíz de tools/
# 132 → 141 el 2026-12-21: 9 herramientas del 19/12 venían en otra rama, anteriores al tope, y sus pre-registros citan la ruta.
MAX_TOOLS_RAIZ_FECHADOS = 141


@pytest.mark.guard
def test_schemas_edge_brain_en_paridad_exacta():
    src = ROOT / "edgelab" / "edge_brain" / "schemas"
    dst = ROOT / "schemas" / "edge_brain"
    src_files = sorted(p.name for p in src.glob("*.json"))
    dst_files = sorted(p.name for p in dst.glob("*.json"))
    assert src_files == dst_files and len(src_files) > 0
    difs = [
        name
        for name in src_files
        if (src / name).read_bytes().replace(b"\r\n", b"\n")
        != (dst / name).read_bytes().replace(b"\r\n", b"\n")
    ]
    assert not difs, f"Esquemas desincronizados entre edgelab/edge_brain/schemas y schemas/edge_brain: {difs}"


@pytest.mark.guard
def test_hook_guard_agente_bloquea_sellado_y_generados():
    import hook_guard_agente as HG

    # Lecturas/comandos sobre rutas selladas -> bloqueados
    ok1, msg1 = HG.evaluar_evento({"tool_name": "Read", "tool_input": {"file_path": "E:/Datos/HOLDOUT_SELLADO/es.parquet"}}, ROOT)
    assert not ok1 and "HOLDOUT" in msg1

    ok2, msg2 = HG.evaluar_evento({"tool_name": "Bash", "tool_input": {"command": "ls SERIES_HOLDOUT_20261001"}}, ROOT)
    assert not ok2 and "HOLDOUT" in msg2

    # Edición directa de archivos generados -> bloqueada
    ok3, msg3 = HG.evaluar_evento({"tool_name": "Edit", "tool_input": {"file_path": str(ROOT / "CLAUDE.md")}}, ROOT)
    assert not ok3 and "autogenerado" in msg3

    ok4, msg4 = HG.evaluar_evento({"tool_name": "Write", "tool_input": {"file_path": "docs/ESTADO_VIVO.md"}}, ROOT)
    assert not ok4 and "autogenerado" in msg4

    # Lectura/edición normal de código fuente -> permitida
    ok5, _ = HG.evaluar_evento({"tool_name": "Edit", "tool_input": {"file_path": "edgelab/cli_workflow.py"}}, ROOT)
    assert ok5

    ok6, _ = HG.evaluar_evento({"tool_name": "Read", "tool_input": {"file_path": "CLAUDE.md"}}, ROOT)
    assert ok6


@pytest.mark.guard
def test_sdk_y_cli_coherentes():
    import argparse

    import edgelab.sdk as sdk_pkg
    from edgelab.cli_workflow import construir_parser

    assert "cierre_campana" in sdk_pkg.__all__
    assert "regla_fija" in sdk_pkg.__all__
    for mod in sdk_pkg.__all__:
        assert hasattr(sdk_pkg, mod), f"edgelab.sdk no exporta {mod}"

    sub = next(a for a in construir_parser()._actions if isinstance(a, argparse._SubParsersAction))
    esperados = {
        "inicio",
        "buscar",
        "indexar-investigacion",
        "encaje",
        "contexto-ideas",
        "triage",
        "m1-a-parquet",
        "puerta",
        "movimiento",
        "potencia",
        "cerrar",
        "cuenta",
        "doctor-datos",
        "nueva-campana",
        "bloquear",
        "auditar",
        "recursos",
    }
    assert esperados <= set(sub.choices.keys()), esperados - set(sub.choices.keys())


@pytest.mark.guard
def test_tools_raiz_sin_scripts_fechados_nuevos():
    import re

    out = subprocess.run(["git", "ls-files", "tools/*.py"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    fechados = [p for p in out.splitlines() if re.match(r"^tools/[^/]*2026[^/]*\.py$", p)]
    assert len(fechados) <= MAX_TOOLS_RAIZ_FECHADOS, (
        f"Se agregaron scripts fechados en la raíz de tools/ ({len(fechados)} > {MAX_TOOLS_RAIZ_FECHADOS}): "
        "ubicar lógica reusable en edgelab/ o scripts de campaña en subcarpetas."
    )
