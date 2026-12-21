Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Inventario maestro de auditoría — `E:\EdgeLab-rev1206` (2026-12-20)

> **Alcance:** 100 % READ-ONLY sobre `HEAD f8124a266` (rama `foundation/f0b-compatibility-probe`). Cero archivos modificados, cero lectura de `HOLDOUT`, `TERMINAL` ni `*SELLADO*`. Consolidado a partir de 6 agentes auditores en paralelo.

---

## 1. Mapa cuantitativo global del repositorio

| Área | Escala exacta | Diagnóstico estructural |
|---|---|---|
| `edgelab/` (22 subpaquetes + módulos raíz) | `540+` `.py` (`research/`: **307** `.py`, 63.387 LOC) | Núcleo muy capaz pero mezclado con código de campaña (`avzvol_*`, `ideas_baratas_t1..t4`, `u1_*`, `luximb_*`, `intento_fallido*`) y duplicaciones v1/v2. |
| `tools/` | **1.133** `.py` (206.604 LOC) | **84,6 % en raíz plana** (959 archivos, 360 prefijos distintos, 231 singletons). Explosión ×20 en scripts fechados (`2026-09`: 4 → `2026-12`: 81; total 132). |
| `docs/research/` | **507** carpetas + **748** archivos sueltos + **2.894** `.json` internos | Punto de inflexión en nov-2026 (`226` carpetas con `PREREGISTRO.md + RESULTADO.md`), pero **183 carpetas** y **729/745 archivos sueltos** no figuran en `FACTORES.jsonl`. |
| `tests/` | **648** `.py` (16 subcarpetas + raíz) | Suite completa tarda 24–34+ min; **sin marker `guard`/`slow`**, solo 2 markers (`vectorbt`, `causalidad_real`). |
| `.github/workflows/` | **7** workflows YAML | `ci.yml` canónico (matriz 2 jobs); `cpu-runtime.yml` duplica la suite entera; 3 workflows legados (uno roto por diseño: 2 suites en 45 min). |
| `config/` | **16+** archivos de gobernanza/baselines | Gran volumen de deuda congelada: clones (161), defaults (113), imports (77), simuladores sin calibrar (26), lectores nonadj (72), `preregistros_sin_*` (1.211 entradas), `resultados_sin_*` (896). |
| Raíz / peso muerto | **`sqx/fabrica`**: **19.721 archivos / 2,17 GB**; `archive/`: 214 MB | Además en raíz: `pyarrow-20.0.0-cp313-...whl` (40,3 MB), `test.py`, 2 `ExportBlock-*` de Notion, `AMejorasIndicadoresVectorbt/`, `indicadores_nt8_revisados_2026-07-25 (1)/`. |

---

## 2. Resumen por dominio (6 agentes)

### Agente 1 — Gobernanza, CLI, SDK y Contexto
- **`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`:** idénticos por SHA256 (`5.312 B`), generados por `tools/sincronizar_contexto_ia.py`.
- **Drifts detectados:**
  - `README.md` (congelado `2026-10-14`, dice `0 edges promovidos`) y `PROJECT_INDEX.md` (`2026-09-02`) contradicen `CLAUDE.md`.
  - `edgelab/cli_workflow.py` tiene **16 subcomandos**, pero `CLAUDE.md` omite 4 (`encaje`, `contexto-ideas`, `m1-a-parquet`, `triage`) y el docstring interno omite 5 (+ `recursos`).
  - `edgelab/sdk/__init__.py` expone 6 de 8 módulos (faltan `regla_fija` y `cierre_campana`).
  - `pyproject.toml`: comentario L26 dice `NO se empaqueta validation/`, pero L32 incluye `"validation*"`; declara `typer` pero el CLI usa `argparse`.
  - `.agents/skills/` vs `.claude/skills/`: 4/5 difieren en hash por CRLF/LF; el espejo elige ganador por `st_mtime`.
  - `.claude/settings.json`: solo hook `SessionStart` (fallback hardcodeado a `E:/EdgeLab/.venv`), **sin hooks `PreToolUse`** para bloquear `HOLDOUT`/`TERMINAL`/`*SELLADO*` ni edición directa de salidas generadas.

### Agente 2 — Motor de descubrimiento y bucles (9 subpaquetes)
- **Inventario:** `discovery/` (21), `generador_prior/` (16), `metasimu/` (16), `edge_brain/` (22), `edge_factory/` (4, residual), `autopilot/` (33 `.py`, 286 configs), `funnel/` (20 — el más conectado del repo), `regimes/` (2, 0 tests), `stats/` (5, subutilizado).
- **Solapamientos críticos:**
  - **6 familias de generadores** coexistiendo (`autopilot/generate.py`, `generador_prior/`, `metasimu/generador.py` + `generador_v2.py`, `discovery/banco_generadores.py`, `research/generador_viable.py`, `fabrica_primas_prop*` / `cripto_builder_*`).
  - **7+ motores estadísticos / FDR** sin fuente única (`edgelab/stats/`, `edgelab/sdk/stats.py`, `funnel/{escalera,libro_lord,multiplicity,secuencial}.py`, `autopilot/fdr.py` `AlphaInvesting`, `discovery/scan.py`, etc.).
  - **Duplicación v1 vs v2** en `metasimu/` (`datos`/`motor`/`generador` vs `*_v2`).
- **Bucles de retroalimentación:**
  - **Único bucle cerrado operativo:** interno a `autopilot/` (`daemon -> evidence_runtime + selector Thompson`).
  - **Bucles rotos:** `autopilot -> edge_brain` (`DurableHippocampus`) es **write-only**; `generador_prior/` no consume `evidence_runtime`, `runs.sqlite` ni `FACTORES.jsonl`; `no_repetir.json` está aislado de los 9 subpaquetes; `meta_analisis.py -> FACTORES.jsonl` no retroalimenta al generador.
- **11 módulos con 0 consumidores activos** y **4 configs `plantillas_*.json`** sin referencias `.py`.

### Agente 3 — Datos, Propfirms, Puentes y Raíz
- **Subpaquetes:** `bridge/` (46, muy maduro, 12.164 L), `data/` (26, capa base), `kaggle/` (19, contrato v2 pero acopla 7 `avzvol_*`), `propfirm/` (8), `cartera/` (10), `external/` (7, stub Kronos/firewall causal), `live_swing/` (3), `equivalence/` (2), `gex/` (1, 0 tests).
- **Propfirms fragmentadas:** 9 JSON en `config/propfirms/` + al menos **6 simuladores en `edgelab/`** (`propfirm/{ev,cuenta}`, `simulador_unificado_prop`, `motor_prop_retiros`, `motor_swing_prop`, `cripto_simulador`, `fabrica_*`) + decenas de copias en `tools/`.
- **Drift de datos/costos:**
  - Todos los 11 datasets registrados en `config/datasets_locales.json` existen.
  - Pero **18+ carpetas en `data/` no están registradas** (casi todo cripto `um_1m`, `1h_prop`, `spot_*`, `pit_1d`, `ofi_1d`, `metrics_w1`, `fabrica_primas_prop_v2`, etc.) y hay **3 archivos `.py` sueltos dentro de `data/`** (`franklin_kernel.py`, `fundedsync_kernel.py`, `som_kernel.py`).
  - `costos_canonicos.json`: `pendiente_de_Nico` sigue listando 7 futuros como no medidos (`6J, MCL, MHG, NKD, SIL, EMD, M2K`) aunque ya tienen spread medido del `2026-12-17` (solo falta `QG` y verificar comisión `EMD`).
  - `config/cuentas_activas.json`: congelado al `2026-11-25`.
- **Higiene de raíz:** `sqx/fabrica` (2,17 GB, 19.677 archivos), `archive/` (214 MB), `artifacts/` (98 MB), `corpus/` (43 MB), `patches_for_review/` abiertos desde nov-8, y basura suelta (`pyarrow-20.0.0-cp313-...whl` 40 MB, `test.py`, `ExportBlock-*`, `indicadores_nt8_revisados_2026-07-25 (1)/`).

### Agente 4 — `edgelab/research/` (307) + `tools/` (1.133) y Baselines
- **`edgelab/research/` (307 `.py`):** 240 en raíz + 67 en 8 subdirs; **31/239 módulos raíz tienen fan-in = 0**.
  - Top núcleos reutilizables (API estable candidata): `embudo_runners` (79), `grilla_generica` (63), `indicadores` (49), `holdout_ventanas` (37), `m1_intradia` (32), `areas_expansion` (30), `regimen_sesion` (30), `sqx_catalogo` (28), `preflight` (27), `eventos` (21), `g2` (17), `diagnostico_grilla` (16), `tablas` (15), `ejecucion` (14), `fuentes_ticks` (14).
  - Candidatos a congelar/archivar: `intento_fallido*`/`segundo_intento*` (9), `f28/f29/f210` (8), familias monolíticas cerradas (`u1_*` 14, `luximb_*` 13, `espejo_*` 9, `hft_*` 9, `vtau_*` 8) y los 36 experimentos sueltos en raíz.
- **`tools/` (1.133 `.py`):** 959 en raíz plana, 132 fechados `*2026*`, 54 con sufijos `_v2/_old/_tmp/_final`, 196 de campañas puntuales no fechadas.
- **Baselines de deuda:**
  - `clones_baseline.json`: **54 grupos / 161 funciones** (90,7 % en `tools/`, ej. `session_end_vec` ×17, `absorb` ×14, `load_ticks` ×10).
  - `simuladores_baseline.json`: **54** (`26 legacy` sin calibrar = 48,1 %, `28 calibrados`).
  - `imports_baseline.json`: **77** (`scipy` = 46 entradas).
  - `defaults_baseline.json`: **113** (67 en `edgelab/research/`).
  - `lectores_nonadj_sin_revisar.json`: **72** (66 en `tools/`, 6 en `edgelab/`).

### Agente 5 — Documentación, Memoria y Factores
- **`docs/research/` (507 carpetas + 748 sueltos):**
  - `226` con `PREREGISTRO.md + RESULTADO.md` exactos.
  - **`31` con `PREREGISTRO.md` sin `RESULTADO.md`** (14 con cierre alternativo, **17 verdaderamente abiertas/colgadas**).
  - `32` con `RESULTADO.md` sin `PREREGISTRO.md`; `218` sin ninguno de los dos.
  - `tablas/` tiene 20 subcarpetas; **4 no están en `FACTORES.jsonl`** (`ORB-A5`, `ORB-V2-MC`, `ORO-A5`, `REV-EXTREMOS-MC`) y 6 campañas `pre_only` de dic-2026 tienen sus resultados bajo nombres cortos distintos en `tablas/`.
- **`FACTORES.jsonl` (488 entradas, 0 corruptas):** `NO_REPETIR`: 162 (154 activas), `PISTA_VIVA`: 131, `PALANCA_DE_DISENO`: 81, `EN_SEGUIMIENTO`: 78, `SIN_FACTOR`: 19, `PROPUESTO_META`: 13, `MEDIDO`: 4 (**estas 4 con esquema divergido**).
- **Pérdida silenciosa de memoria:**
  - **183 / 507** carpetas (sobre todo 110/111 de ago–oct) y **729 / 745** archivos sueltos (97,9 %) **no están referenciados en `FACTORES.jsonl`**.
  - **`CONTEXTO_PARA_PROPONER.md`** solo muestra las **40 pistas más recientes** (oculta **135 activas**) y lista `147 NO_REPETIR` cuando hay `154` activos.
  - **`2.894` `.json` internos** sin índice agregado.
  - **Índices desfasados:** `docs/INDEX.md` apunta al handoff `2026-12-11`; `docs/INDEX.csv` omite los 3 commits de `mercados_sinteticos_20261218` (que además referencian código en rama separada `codex/trz-motor`).

### Agente 6 — Tests, CI/CD, Schemas y Locks
- **`tests/`:** **648 `.py`** (329 `research`, 164 raíz, 63 `bridge`, 27 `data`, etc.), `60 unittest`, `55 subprocess`. Sin tiers `guard`/`slow`.
- **Workflows:** `ci.yml` canónico (matriz 2 jobs, 45m). `cpu-runtime.yml` repite la suite completa (desperdicia ~30 min/PR). `research-ops.yml` testea Python 3.13 + `jsonschema==4.23.0` (contra `pyproject.toml`). `ym-prerange-session-window.yml` roto por diseño (2 suites en 45m). `lux-imb-geometry.yml` y `publish-reconciled-custody-manifest.yml` legados.
- **Guardas reales activas:** Holdout/A5/A6/Terminal, K68/roll NT8, K28 simuladores, K30/K32/K63 preregistro+registro global, `test_factores.py`, `test_persistencia_contexto.py`, `test_codigo_parsea.py`, `test_dependencias_lock.py`, `test_control_guard.py`, `test_kaggle_kernel_guard.py`, `test_K33`.
- **Brechas ciegas SIN guarda:**
  - **29 / 35 schemas de `edge_brain` DIVERGIDOS** entre `schemas/edge_brain/` y `edgelab/edge_brain/schemas/`.
  - **Encoding/mojibake:** 0 guardas (`test_codigo_parsea.py` y `test_dependencias_lock.py` tragan `UnicodeDecodeError`).
  - **K61 transversal:** sin escaneo repo-wide (solo 2 tests puntuales).
  - **`notebooks/kaggle/` (78 archivos, 44 `.py`):** completamente fuera de `test_codigo_parsea`, `K28`, `K68` y `dependencias_lock`.
  - **Lockfiles fragmentados:** `core-bridge-dev.lock` carece de `jsonschema` (parche temporal `jsonschema-ci.lock` desde sep-2026); `core-py312.lock`/`cpu-dev-py312.lock` usan `--extra funnel` inexistente en `pyproject.toml`.
