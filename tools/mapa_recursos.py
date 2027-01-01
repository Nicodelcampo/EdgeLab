#!/usr/bin/env python3
"""Generador de `docs/RECURSOS_EDGELAB.md` — directorio único y visible de todos los recursos de EdgeLab."""
from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.cli_workflow import construir_parser  # noqa: E402
from edgelab.research import catalogo_condiciones as CC  # noqa: E402
OUT_PATH = ROOT / "docs" / "RECURSOS_EDGELAB.md"


def comandos_cli() -> list[str]:
    """Filas de la tabla de comandos, leídas del parser del CLI (un comando nuevo aparece solo)."""
    sub = next(a for a in construir_parser()._actions if isinstance(a, argparse._SubParsersAction))
    ayuda = {c.dest: c.help for c in sub._choices_actions}
    filas = []
    for n, p in sub.choices.items():
        uso = " ".join(p.format_usage().replace("\n", " ").split()[1:]).replace("[-h] ", "").replace("[-h]", "").strip()
        filas.append(f"| `{uso.replace('|', '/')}` | {ayuda[n]} |")
    return filas


def modulos_sdk(root: Path) -> list[str]:
    """Descubre dinámicamente todos los módulos en `edgelab/sdk/*.py` para evitar puntos ciegos."""
    sdk_dir = root / "edgelab" / "sdk"
    filas: list[str] = []
    for f in sorted(sdk_dir.glob("*.py")):
        if f.name == "__init__.py":
            continue
        doc = ""
        try:
            mod = ast.parse(f.read_text(encoding="utf-8"))
            raw = ast.get_docstring(mod) or ""
            doc = raw.strip().splitlines()[0] if raw.strip() else ""
        except (OSError, SyntaxError):
            doc = ""
        doc = doc.replace("|", "/").strip()
        if len(doc) > 140:
            doc = doc[:137].rstrip() + "…"
        filas.append(f"| `edgelab.sdk.{f.stem}` | {doc or '-'} |")
    filas.append(
        "| `edgelab.propfirm.cuenta` | Cuentas prop por saldo (HyroTrader, FTMO, The5ers, FundedNext) con `guia_prop` consultiva no-descartante. Config: `config/propfirms/cuentas_saldo_fijo.json` |"
    )
    return filas


def generar_markdown(root: Path | None = None) -> str:
    base = Path(root) if root is not None else ROOT
    ds_cfg = json.loads((base / "config" / "datasets_locales.json").read_text(encoding="utf-8"))
    ds_rows = ds_cfg.get("datasets", [])
    edges_cfg = json.loads((base / "config" / "cartera" / "edges_probables.json").read_text(encoding="utf-8"))
    edges = edges_cfg["operativa"]

    md = [
        "# Recursos Unificados de EdgeLab — Inventario Vivo",
        "",
        "Estado: VIGENTE (GENERADO por `python tools/mapa_recursos.py --write`; no editar a mano).",
        "",
        "Este directorio concentra en una sola lectura los datasets autorizados (y fronteras selladas), módulos `edgelab.sdk`, subcomandos `python -m edgelab`, condiciones causales y herramientas operativas.",
        "",
        "## 1. CLI Unificado (`python -m edgelab`)",
        "| Comando | Función |",
        "|---|---|",
        *comandos_cli(),
        "",
        "## 2. Módulos del SDK (`edgelab.sdk`)",
        "| Módulo | Uso principal |",
        "|---|---|",
        *modulos_sdk(base),
        "",
        "## 3. Datasets Locales y Fronteras Selladas (`config/datasets_locales.json`)",
        "_(Para chequear existencia real en esta PC usar `python -m edgelab doctor-datos`.)_",
        "",
        "| Dataset ID | Ruta | Corte temporal | Acceso agente | Lector recomendado |",
        "|---|---|---|---|---|",
    ]
    for it in ds_rows:
        md.append(
            f"| `{it['id']}` | `{it['ruta']}` | `{it['corte_temporal']}` | `{it['acceso_agente']}` | `{it.get('lector_recomendado', '')}` |"
        )

    md += [
        "",
        "## 4. Condiciones Causales Registradas",
        f"- **Catálogo base (`catalogo_condiciones.CONDICIONES`):** `{len(CC.CONDICIONES)}` condiciones (`COMUNES`: {len(CC.COMUNES)}, `POR_MERCADO`: {len(CC.POR_MERCADO)}).",
        f"- **Extensión perfil y RVOL (`CONDICIONES_PERFIL_RVOL`):** `{', '.join(CC.CONDICIONES_PERFIL_RVOL.keys())}`.",
        "",
        "## 5. Operación, Visualización y Cierre",
        f"- **Edges operativos listados en `edges_probables.json`:** `{len(edges)}` entradas (ver tabla completa en `docs/cartera/EDGES_PROBABLES.md`).",
        "- **Boleta diaria Núcleo 3P:** `python tools/boleta_diaria_nucleo3p.py --capital <USD> --modo <etf|futuros> --fecha <AAAAMMDD>` (`edgelab/live_swing/`).",
        "- **Monitoreo secuencial e-proceso:** `python tools/forward_nucleo3p_eproceso.py` (`docs/forward/MONITOREO_NUCLEO3P_TERMINAL.md`).",
        "- **Gráficos aislados (`viz/`):** `python viz/curvas_edgelab.py` (fuera de `edgelab/` y `tools/` para cumplir `test_dependencias_lock.py`).",
        "- **Sincronización contexto IA y cierre:** `python tools/sincronizar_contexto_ia.py --check` / `python tools/cierre.py`.",
        "",
    ]
    return "\n".join(md)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Genera docs/RECURSOS_EDGELAB.md")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    txt = generar_markdown(ROOT)
    if args.write:
        OUT_PATH.write_text(txt, encoding="utf-8")
        print(f"ok {OUT_PATH.relative_to(ROOT).as_posix()}")
    else:
        print(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
