#!/usr/bin/env python3
"""Generador de `docs/RECURSOS_EDGELAB.md` — directorio único y visible de todos los recursos de EdgeLab."""
from __future__ import annotations

import argparse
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
        "| `edgelab.sdk.datos` | Lectura segura `< 2026-10-01`: `cargar_sesiones_nt8`, `sesiones_y_velas_nt8`, `cargar_sesiones_dukascopy_m1`, `cargar_vix_dtb3_causal`, `cargar_calendario_eventos`, `inventario_datos` |",
        "| `edgelab.sdk.indicadores` | Indicadores causales y perfil de volumen: `calcular_tod_rvol`, `perfil_rth_diario`, `calcular_lat_mapa_compuesto`, `condiciones_perfil_y_rvol` |",
        "| `edgelab.sdk.costos_swap` | Fricción canónica K33 + financiamiento overnight CFD y carry T-Bills (`swap_overnight_r`, `carry_anual_venue`) |",
        "| `edgelab.sdk.stats` | `bh_fdr`, `bootstrap_p_mensual`, `sharpe_ic90_bloques`, `mdd_acumulado`, `neff_correlacion` |",
        "| `edgelab.sdk.cartera` | Combinación ex-ante `1/SD` (`combinar_ex_ante_1sd`), `correlacion_cola_izquierda`, `estres_episodios_mensual` |",
        "| `edgelab.sdk.gobernanza` | `plantilla_preregistro`, `verificar_preregistro`, `bloquear_campana`, `registrar_apertura_segura` |",
        "| `edgelab.sdk.regla_fija` | Campaña de reglas fijas: el agente escribe `operaciones()` y `correr` mide, decide (BH, placebo, costo, época, episodios) y guarda |",
        "| `edgelab.sdk.cierre_campana` | Cierre desde `LECTURA.json` con números citados del JSON; `abiertas()` lista las campañas sin cerrar |",
        "| `edgelab.propfirm.cuenta` | Cuentas prop por saldo (HyroTrader, FTMO): reglas en `config/propfirms/cuentas_saldo_fijo.json`, un solo simulador calibrado. Todas las firmas y cómo rotarlas: `config/propfirms/canon_cuentas.json` y `docs/cartera/CUENTAS_Y_ROTACION.md` |",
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
