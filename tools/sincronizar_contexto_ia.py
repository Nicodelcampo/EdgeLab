#!/usr/bin/env python3
"""§2.1 — Sincroniza AGENTS.md, CLAUDE.md, GEMINI.md y espeja .agents/skills <-> .claude/skills.

Uso:
  python tools/sincronizar_contexto_ia.py --write
  python tools/sincronizar_contexto_ia.py --check
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.research.preflight import north_star_sha256  # noqa: E402

DESTINOS = ("AGENTS.md", "CLAUDE.md", "GEMINI.md")


def plantilla_maestra(root: Path | None = None) -> str:
    base = Path(root) if root is not None else ROOT
    ns = north_star_sha256(base)
    return "\n".join([
        "# EdgeLab — Contexto Maestro Unificado de Sesión",
        "",
        f"> **North Star (`docs/NORTH_STAR.md`)** · `SHA256-BODY-ABOVE`: `{ns}`.",
        "> **Snapshot vivo (<=150 líneas):** `docs/ESTADO_VIVO.md` · **SDK 1 página:** `docs/SDK_QUICKSTART.md` · **Recursos:** `docs/RECURSOS_EDGELAB.md`.",
        "> **Estado y pendientes:** `docs/ESTADO_Y_PENDIENTES.md`.",
        "> **Protocolo completo:** `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md` · **Guardas K:** `docs/research/ERRORES_Y_GUARDAS_AGENTE_DEBIAN_20261026.md`.",
        "> **Cartera operativa:** `docs/cartera/EDGES_PROBABLES.md` · **Datasets locales:** `config/datasets_locales.json`.",
        "> **Rama viva:** `foundation/f0b-compatibility-probe` (siempre `git fetch` + integrar cambios antes de `push`).",
        "",
        "## 1. Objetivo y Enmiendas Vigentes",
        "Encontrar edges **netos**, **válidos fuera de muestra**, **robustos estadísticamente** y **ejecutables** en cuentas reales:",
        "1. **HOLDOUT-A4 (`edgelab/holdout.py`):** frontera sellada única `2026-10-01 (20261001)` (`TERMINAL` prohibido para agentes).",
        "2. **HOLDOUT-A5 / A6:** partición intercalada `7 DESC / 2 REP / 3 HOLDOUT`; una sola apertura por familia (`registrar_apertura_a6`).",
        "3. **LECTURA-A1 y MDE-A1:** todo resultado responde `Pregunta 1:` (BH neto) y `Pregunta 2:` (placebos); potencia declarada antes (`MDE80` no bloquea confirmación).",
        "",
        "## 2. Reutilización Obligatoria (`edgelab.sdk` y CLI `python -m edgelab`)",
        "- **NO reescribir** cargadores NT8/Dukascopy/VIX, bootstrap, BH ni plantillas: importar siempre `edgelab.sdk` (`datos`, `indicadores`, `stats`, `costos_swap`, `cartera`, `gobernanza`).",
        "- **Cadena estándar obligatoria** (`docs/research/CADENA_DE_CORRIDA.md`): `tools/tablas.py` (`edgelab/research/tablas.py`, `ejecucion.py`), `tools/antecedentes.py`, `tools/cierre.py`.",
        "- **Costos canónicos (`K33/K34/K66`):** `edgelab/costos.py` (`config/costos/costos_canonicos.json`), incluyendo `swap_overnight_r()` y `carry_anual_venue()`.",
        "- **EdgeLab hace el trabajo mecánico; el agente aporta hipótesis, criterio y lectura.** Si un paso se repite a mano, se extiende el CLI en vez de escribir otro script suelto.",
        "- **CLI único del flujo (lista viva: `python -m edgelab --help`):**",
        "  - `python -m edgelab inicio` (**primer comando de cada sesión**: qué requiere atención, campañas sin cerrar, pistas vivas)",
        "  - `python -m edgelab buscar \"<idea>\" [--familia <FAM>]` (antecedentes + código que ya lo hace; antes de proponer o programar)",
        "  - `python -m edgelab doctor-datos` (audita `config/datasets_locales.json` sin abrir sellados)",
        "  - `python -m edgelab recursos` (mapa rápido + `docs/RECURSOS_EDGELAB.md`)",
        "  - `python -m edgelab potencia --t <t DESC> --meses <meses DESC> --desde AAAA-MM` (antes de abrir REP u HOLDOUT: t esperado y potencia con los meses que quedan; si es baja, no se gasta la lectura)",
        "  - `python -m edgelab movimiento SI:GC --ventana 10:00-15:55` (antes de pre-registrar una idea intradía: movimiento contra costo de un mercado o un par; no mira ganancias ni gasta pruebas)",
        "  - `python -m edgelab nueva-campana <id> --familia <FAM> --idea \"...\"`",
        "  - `python -m edgelab bloquear <id> --familia <FAM> --n-pruebas <k> [--shard]` (usa `--shard` en ramas paralelas para evitar conflictos en `TRIAL_REGISTRY_GLOBAL.jsonl`)",
        "  - `python -m edgelab puerta <id> [--modulo <mod>]` (puerta previa a la corrida)",
        "  - Reglas fijas: la herramienta de la campaña sólo arma las operaciones; `edgelab.sdk.regla_fija.correr` mide, decide y guarda (ejemplo: `tools/valor_relativo_intradia_20261217.py`)",
        "  - `python -m edgelab cuenta <serie.csv> --col <neto> --minimo <min_dia> --plan <PLAN>` (cuentas prop por saldo: HyroTrader, FTMO; no escribir otro simulador)",
        "  - `python -m edgelab cerrar <id> --commit` (el agente completa `LECTURA.json` citando `{{ruta/del/json}}`; EdgeLab arma `RESULTADO.md`, factor, MEDIDO/NO MEDIDO, índices, tests y commit)",
        "  - `python -m edgelab auditar <archivo>`",
        "",
        "## 3. Reglas Duras de Código e Integridad (CI)",
        "- **Entorno:** `.venv` sobre `requirements/core-bridge-dev.lock`. Prohibido importar `matplotlib`, `scipy` o `requests` en `edgelab/` o `tools/` (todo gráfico va en `viz/`).",
        "- **Cero defaults ligados a constantes MAYÚSCULAS** (`test_parametros_por_defecto.py`) y cero funciones llamadas `simular*`/`_sim*` sin calibración K28.",
        "- **Cero copias duplicadas** (`tools/existente.py catalogo --write` y `tests/test_existente.py`).",
        "- **Todo `RESULTADO*.md` nuevo** exige `Frecuencia:`, `Lectura en dos preguntas:` y registro en `docs/research/FACTORES.jsonl` + `config/modules.json` si añade módulos en `edgelab/`.",
        "",
        "## 4. Cartera Operativa Vigente y Ejecución (`Núcleo 3P Confirmado`)",
        "- **Núcleo 3P (`HOLDOUT A5 Sh = 3,07`, `N_eff = 2,71`):** `IBS_US2 (YM+RTY)` + `TEMPORADA_INTL4 (DAX/CAC/JPN/AUS)` + `CRIPTO_COMBO (1D+4H neutral)`.",
        "- **Venues recomendados:** `IBKR ETFs 1x Cash + SGOV + Lighter Post-Only` (`$10k–$75k`) o `IBKR Micro Futuros + SGOV + Lighter` (`>= $75k+`). Evitar CFDs largos (`-6,65%/año` swap) y props intradía (`sin overnight`).",
        "- **Boleta operativa diaria:** `python tools/boleta_diaria_nucleo3p.py --capital <USD> --modo <etf|futuros> --fecha <AAAAMMDD>` (`edgelab/live_swing/`).",
        "- **Cierre obligatorio:** `python tools/cierre.py` antes de todo commit.",
        "",
    ])


def espejar_skills(root: Path | None = None, dry_run: bool = False) -> list[str]:
    """Sincroniza archivos SKILL.md entre .agents/skills y .claude/skills."""
    base = Path(root) if root is not None else ROOT
    dir_a = base / ".agents" / "skills"
    dir_c = base / ".claude" / "skills"
    dir_a.mkdir(parents=True, exist_ok=True)
    dir_c.mkdir(parents=True, exist_ok=True)

    nombres = sorted({p.name for p in dir_a.iterdir() if p.is_dir()} | {p.name for p in dir_c.iterdir() if p.is_dir()})
    cambios: list[str] = []
    for nom in nombres:
        fa = dir_a / nom / "SKILL.md"
        fc = dir_c / nom / "SKILL.md"
        if fa.exists() and not fc.exists():
            cambios.append(f".claude/skills/{nom}/SKILL.md")
            if not dry_run:
                fc.parent.mkdir(parents=True, exist_ok=True)
                fc.write_text(fa.read_text(encoding="utf-8"), encoding="utf-8")
        elif fc.exists() and not fa.exists():
            cambios.append(f".agents/skills/{nom}/SKILL.md")
            if not dry_run:
                fa.parent.mkdir(parents=True, exist_ok=True)
                fa.write_text(fc.read_text(encoding="utf-8"), encoding="utf-8")
        elif fa.exists() and fc.exists():
            ta = fa.read_text(encoding="utf-8")
            tc = fc.read_text(encoding="utf-8")
            if ta != tc:
                src_txt = ta if fa.stat().st_mtime >= fc.stat().st_mtime else tc
                tgt = fc if fa.stat().st_mtime >= fc.stat().st_mtime else fa
                cambios.append(tgt.relative_to(base).as_posix())
                if not dry_run:
                    tgt.write_text(src_txt, encoding="utf-8")
    return cambios


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sincroniza AGENTS.md, CLAUDE.md, GEMINI.md y skills.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)

    texto = plantilla_maestra(ROOT)
    if args.write:
        for rel in DESTINOS:
            (ROOT / rel).write_text(texto, encoding="utf-8")
        espejar_skills(ROOT, dry_run=False)
        print(f"escrito AGENTS.md, CLAUDE.md, GEMINI.md y skills espejadas")
        return 0

    diffs = [rel for rel in DESTINOS if not (ROOT / rel).exists() or (ROOT / rel).read_text(encoding="utf-8") != texto]
    diffs += espejar_skills(ROOT, dry_run=True)
    if diffs:
        print("DESINCRONIZADO:", diffs)
        return 1
    print("OK: contexto IA y skills sincronizados")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
