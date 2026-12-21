Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Dictamen Arquitectónico — EdgeLab (`f8124a266`, 2026-12-20)

> Solo lectura. No se modificó ningún archivo ni se tocó `HOLDOUT`, `TERMINAL` ni `*SELLADO*`. Inventario fuente de los 6 agentes lectores: [inventario_auditoria_edgelab_20261220.md](inventario_auditoria_edgelab_20261220.md).

## 1. Diagnóstico brutal (1 párrafo)
EdgeLab tiene disciplina estadística de hedge fund serio (partición `HOLDOUT-A4/A5/A6`, costos canónicos `K33/K34/K66`, `LibroLord` con lock SO, `Núcleo 3P Sh=3.07` / `N_eff=2.71`, y `0/12.000` falsos positivos en `calib2`), **pero hoy funciona como una fábrica de burocracia y scripts descartables con amnesia crónica**. La patología estructural no es falta de rigor ni de código: es **proliferación horizontal sin convergencia** (`1.133` `.py` en `tools/` — 84,6 % planos y creciendo ×20 en dic —, `6` generadores, `7+` motores FDR, `6+` simuladores prop, `30+` worktrees dispersos, `183/507` carpetas y `729/745` sueltos invisibles para `FACTORES.jsonl`, y bucles de aprendizaje rotos). Al mismo tiempo, `0/26` en M1 OHLC + `0/25` en swing prop + `29/6.000` en `calib2` (`fpr_sup=0.000307`) revelan un doble techo: **espacio M1 OHLC agotado** y **un detector ultra-conservador con gramática pobre** (base `39/96` vs compresión `2/96`).

## 2. Mejorar, cambiar, eliminar/archivar — y qué NO tocar
**Quick wins (1 día, máximo ROI):**
- **Gobernanza y hooks:** agregar `PreToolUse` en `.claude/settings.json` bloqueando `HOLDOUT`/`TERMINAL`/`*SELLADO*` y salidas generadas; quitar fallback hardcodeado `E:/EdgeLab/.venv`; sincronizar `CLAUDE.md` (+4 subcomandos CLI), `edgelab/sdk/__init__.py` (+`regla_fija`, `cierre_campana`), `costos_canonicos.json` (quitar los 7 futuros ya medidos el `2026-12-17`) y normalizar CRLF/LF en `.agents/skills` vs `.claude/skills`.
- **CI y pruebas:** borrar `cpu-runtime.yml` (duplica ~30 min/PR) y `ym-prerange-session-window.yml` (roto por diseño); archivar `lux-imb-geometry.yml` y `publish-reconciled-custody-manifest.yml`; agregar markers `guard`/`slow` en `tests/` (guardas < 60 s en PR, suite pesada nocturna); cubrir `notebooks/kaggle/` (44 `.py`) y añadir guarda de encoding/mojibake (no tragar `UnicodeDecodeError`) + K61 transversal.
- **Memoria:** unificar esquema de las `4` entradas `MEDIDO` en `FACTORES.jsonl`; cerrar/marcar las `17` carpetas con `PREREGISTRO.md` colgado; vincular las `4` subcarpetas de `tablas/` omitidas; actualizar `README.md`, `PROJECT_INDEX.md`, `docs/INDEX.md` y `docs/INDEX.csv` (o generarlos en CI).
- **Congelar `tools/`:** regla dura — cero scripts nuevos `*2026*.py` en raíz plana; todo pasa por `edgelab.sdk.regla_fija` + `campaigns/<id>/` o `tools/archive_2026/`.

**Refactor estructural (semanas 1–3):**
- **Una sola fuente de verdad por capa:** elegir **un** motor estadístico (`funnel/{escalera,libro_lord,secuencial}.py` + `stats/`), **un** simulador prop (`edgelab/propfirm/` + CLI `cuenta`), y **un** schema `edge_brain` (hoy `29/35` divergidos: mover a `schemas/edge_brain/` y eliminar la copia interna).
- **Eliminar duplicados y basura de raíz:** sacar `sqx/fabrica` (`2,17 GB`, 19.721 arch) fuera del repo/LFS, borrar `pyarrow...whl` (`40 MB`), `test.py`, `ExportBlock-*`, `patches_for_review/` vencidos, mover los 3 `.py` sueltos de `data/` a código o `archive/`, y registrar las 18+ carpetas de `data/` en `datasets_locales.json`.
- **Deprecar legado en `edgelab/`:** mover a `edgelab/_legacy/` los 31 módulos de `research/` con `fan-in=0`, familias cerradas (`u1_*`, `luximb_*`, `espejo_*`, `hft_*`, `vtau_*`, `intento_fallido*`, `f28/f29/f210`), `metasimu/*` v1 (dejar solo v2) y `edge_factory/`. Arreglar `pyproject.toml` (`validation*`, quitar `typer` no usado, quitar `--extra funnel` roto de los locks, meter `jsonschema` en `core-bridge-dev.lock`).
- **Poda de worktrees:** consolidar/eliminar los `30+` worktrees obsoletos (incl. `Temp/claude/*`, `prunable` y `detached`) dejando solo ramas vivas explícitas en un manifiesto.

**NO tocar (ya funciona bien):** `edgelab/holdout.py` (`A4/A5/A6`), `edgelab/costos.py`, `edgelab/funnel/libro_lord.py` (lock SO + reservas + idempotencia), `edgelab/bridge/` (46 mód. maduros), `edgelab/live_swing/` (boleta 3P), núcleo estable de `edgelab/research/` (`embudo_runners`, `grilla_generica`, `indicadores`, `holdout_ventanas`, `regimen_sesion`, `preflight`, `tablas`, `ejecucion`, `fuentes_ticks`), `edgelab/sdk/regla_fija.py` y los tests de guarda K28/K30/K32/K33/K63/K68.

## 3. Arquitectura unificada: conectar las piezas sueltas
```mermaid
flowchart TD
    M["Memoria única: FACTORES + NO_REPETIR + research_index.sqlite + edge_brain"] --> P["1. Propuesta multi-agente (Claude / Codex / Gemini) -> HypothesisSpec único"]
    P --> G["2. Pre-gate físico SIN mirar PnL (costos + datasets + regimes + MDE80 + dedup)"]
    G --> D["3. Descubrimiento (discovery/ + metasimu v2 / mercados_sinteticos)"]
    D --> F["4. Embudo único (funnel/: BH/Storey en DESC -> LibroLord en REP/HOLDOUT)"]
    F --> C["5. Cartera y Propfirm (propfirm/ cuenta + corr vs Núcleo 3P)"]
    C --> R["6. Cierre atómico (cli cerrar -> FACTORES + edge_brain + index + Thompson)"]
    R --> M
```
**Cambios clave de acoplamiento:**
- **Matar `autopilot/fdr.py` (`AlphaInvesting`, agotado en `0,0025`)** y enchufar `autopilot` directo a `funnel/libro_lord.py` (con `--shard` por rama y merge canónico).
- **`edge_brain` deja de ser write-only:** `autopilot/selector.py` (Thompson Beta-Bernoulli) lee priors ajustados por `FACTORES.jsonl`, tasa de fallo por `(mecanismo, asset_class, horizonte)` y penalización `no_repetir` — **con piso de exploración en familias vírgenes** (p.ej. ticks/L2, no M1 OHLC).
- **`generador_prior/`** deja de generar a ciegas: consume `research_index.sqlite` + lista de mecanismos cerrados + tabla `movimiento/costo` + cobertura de `regimes/`.
- **Multi-agente con roles ortogonales (no 3 agentes repitiendo el mismo M1 OHLC):** **Codex/Astra** = infraestructura, motor `trz-motor` + calibración sintética (`relevo_intra.py`); **Claude** = diseño de mecanismos, controles estadísticos y auditoría causal; **Gemini** = tamiz rápido/exploración en espacios nuevos y extracción de literatura/datos. Todos entran por el mismo `HypothesisSpec` y `edgelab bloquear --shard`.

## 4. Ciclos en espiral de verdad (fases, gates, aprendizaje y multiplicidad)
Cada **vuelta de espiral** opera a nivel de **Mecanismo** (no de script ni de variante de parámetro):
1. **Fase A — Mapa de densidad (0 pruebas, 0 α):** `regimes/` + `movimiento/costo` + frecuencia de eventos por plantilla (DESC real vs sintético). **Gate automático:** si `movimiento_neto / costo < umbral` o `N_DESC` no alcanza `MDE80` para `0,10 R`, **aborta** sin gastar pruebas ni escribir campaña.
2. **Fase B — Calibración del instrumento (`mercados_sinteticos`):** antes de minar, el detector debe (i) redescubrir los controles positivos reales (`IBS`, `temporada`, `Franklin`, `noche/día`) en DESC, (ii) mostrar recuperación en el rango real `0,05–0,15 R` (no `0,55`), (iii) pasar discriminador real-vs-sintético con **bloques de 20–60 días emparejados por régimen** y reflejo por tramos (`15–60 min`/sesión, no minuto a minuto) y (iv) reportar FP absoluto en `R_neto > 0` (no solo delta vs base perdedora — corrige el sesgo de V6). **Gate:** no se promueve ninguna mejora del motor si sube FP en mundos nulos o confirmaciones en mundos que se apagan.
3. **Fase C — Tamiz DESC (`BH/Storey q=0,10`, o `knockoffs`):** una hipótesis multi-mercado se estima jerárquicamente (1 mecanismo en `K` mercados poco correlacionados, `N_eff` descontado = 1 prueba, no `K` sueltas). **Salidas obligatorias (3, nunca 2):** `NOMINADA`, `REFUTADA` (cota superior < efecto útil), `SIN_POTENCIA` (queda estacionada, **no** se declara falsa).
4. **Fase D — Confirmación (`REP` → `HOLDOUT`):** gate `edgelab potencia` antes de abrir; `LibroLord.reservar()` **antes** de mirar; además exigir **criterio de deterioro** (pendiente no decreciente en DESC y `R_REP ≥ 0,5 × R_DESC`). En forward: `e-proceso` secuencial para apagar apenas muere.
5. **Fase E — Retroalimentación dual (éxitos Y fracasos):**
   - *Éxito:* entra a `cartera/` solo por aporte marginal (`ΔSharpe`, corr vs `Núcleo 3P`, encaje prop/propio) y se vuelve nuevo control positivo real del banco sintético.
   - *Fracaso:* etiqueta **estructurada** de causa raíz (`SIN_MOVIMIENTO_COSTO`, `NO_GENERALIZA_MERCADOS`, `DECAE_EN_TIEMPO`, `SOLO_UN_REGIMEN`, `CONFOUNDED_PLACEBO`, `SIN_POTENCIA`). Actualiza priors del `selector` Thompson y bloquea **variantes superficiales** del mismo mecanismo en `no_repetir`, sin contaminar mecanismos genuinamente distintos.

**Presupuesto de multiplicidad en espiral (2 niveles claros):**
- **Minería autónoma masiva (`trz-motor`):** `α ≤ 0,0004` empírico (calibración `calib2` actual, pero solo sobre candidatas que ya superaron `R_neto > 0`).
- **Confirmaciones por mecanismo (multi-agente):** **un único `LibroLord` (`α = 0,05` global)** con secuencias `gamma` por rama macro (`ticks_L2`, `cripto_estructura`, `cross_asset_swing`) reservadas por acta. **Nunca** `AlphaInvesting` (muere en racha negativa). *Clave:* gastar menos pruebas con pre-gates físicos ahorra más potencia que cualquier corrección FDR.

## 5. Cómo NO volver a perder información nunca
1. **Índice maestro reconstruible (`research_index.sqlite`), no markdown manual:** script único en CI/pre-push que indexa automáticamente las `507` carpetas, `748` sueltos, resúmenes de los `2.894` `.json`, `FACTORES.jsonl`, `LIBRO_LORD.json`, `TRIAL_REGISTRY_GLOBAL.jsonl` y `autopilot/runs.sqlite`. Cada entrada lleva `(id, mecanismo, asset_class, horizonte, estado, n_pruebas, R_neto, causa_fallo, branch, sha, ruta)`.
2. **Eliminar la ceguera de `CONTEXTO_PARA_PROPONER.md`:** reemplazar el recorte fijo a `40` pistas por `edgelab buscar "<idea>"` sobre `research_index.sqlite` (BM25 + filtro por `mecanismo`/`asset_class`), devolviendo **100 % de `NO_REPETIR` relevantes** + **top-K `PISTA_VIVA` relevantes** + alertas de ramas activas.
3. **Rescate único (backfill de 1 día):** ingestar los `183` directorios huérfanos (agosto–octubre), `729` archivos sueltos y `2.894` `.json` al índice con estado `LEGACY_RESCATADO` (sin re-testear, solo para no repetir trabajo y minar pistas olvidadas como `ORB-A5`/`ORO-A5` si alguna tiene `SIN_POTENCIA`).
4. **Registro vivo de ramas/worktrees:** `docs/RAMAS_ACTIVAS.json` actualizado por hook/CI; ninguna investigación en rama paralela (`codex/trz-motor`, `mercados_sinteticos`) puede cerrarse sin publicar un manifiesto corto en el índice antes de podar el worktree.
5. **Reconciliación estricta en `cli cerrar`:** ningún PR se mergea si agrega un `RESULTADO*.md` o `.json` de campaña sin fila en `FACTORES.jsonl` + entrada en `research_index.sqlite`.

## 6. Plan de los próximos 30 días (por Valor Esperado real)
**Qué ABANDONAR ya (0 días más):**
- **Reglas OHLC M1 en futuros líquidos** (`0/26` DESC; espacio empíricamente seco frente al spread real).
- **Swing prop forzando estrategias diarias dentro de reglas intradía sin overnight** (`0/25`; pelea contra la física del contrato).
- **Optimizar `trz-motor` V6 para "mejorar perdedoras"** (fabrica falsos deltas) y **parchar `tools/` plano** o los 5 simuladores prop legacy.
- **No sobre-invertir en `ID44` para HyroTrader:** `p=0.059`, `sin 2024 Sh=0.597` — es señal débil concentrada en un solo año; **no** fuerces una cuenta prop sobre un edge marginal. Solo déjala en cuarentena/seguimiento.

**Prioridades ejecutables (en orden de EV):**
1. **Días 1–5 — Higiene y rescate de memoria (desbloquea a los 3 agentes):** hooks `PreToolUse`, borrar CI duplicado/roto, arreglar `costos_canonicos.json`, unificar schema `edge_brain` y `LibroLord`, podar worktrees muertos y construir `research_index.sqlite` + backfill de las `183` carpetas/`729` sueltos. Congelar `tools/`.
2. **Días 3–10 — Capital real hoy (`ID17`, EV seguro e inmediato):** verificar costos reales Binance/Lighter, correlación/capacidad/concentración y deterioro dentro de DESC de **`ID17`** (`Sh=1.276`, corr `+0.035` vs `CRIPTO_COMBO`). Si pasa `potencia`, **reservar `LibroLord` y confirmar en `REP`** — un edge ortogonal al `Núcleo 3P` vale mucho más que forzar una prop dudosa. Paralelamente, activar `forward e-proceso` sobre `Núcleo 3P`.
3. **Días 5–18 — La única bala seria para intradía/prop (`relevo_intra.py` ticks/L2):** correr pre-gate `movimiento/costo` + frecuencia (0 α) sobre los pares densos descubiertos (`NQ→YM` `2.27`, `NQ→RTY` `2.20`, `ZN→ZB` `2.06`, `GC→SI` `1.62` ev/ses) — **olvidar `ES↔NQ` (`0.22`)**. Si hay margen neto post-spread/latencia real, preregistrar 1 sola campaña jerárquica multi-par en DESC; si también muere, **pivot formal**: asumir que el EV de Nico está en edges de baja rotación/cross-asset (capital propio + props que permitan overnight) y cerrar la etapa intradía prop.
4. **Días 10–25 — Unir `trz-motor` (Astra) + `mercados_sinteticos` (Claude):** fijar el **generador por remuestreo real (bloques 20–60 d por régimen, reflejo por tramos)** + discriminador + controles positivos reales (`IBS`, `temporada`, `Franklin`, `noche/día`) en `0,05–0,15 R`. **Objetivo único de Astra:** dejar de subir FP en V6 y atacar el cuello de botella real (`base 39/96` vs `compresión 2/96`) ampliando la **gramática de mecanismos** (cross-asset, microestructura, eventos/flujos), no las variantes de velas M1.
5. **Días 20–30 — Segunda frontera no-M1:** con `research_index.sqlite` vivo, rescatar pistas `SIN_POTENCIA` / no-OHLC (funding/basis/liquidaciones cripto, relaciones cross-asset multi-sesión, microestructura/flujo y eventos calendario) y correr la primera vuelta **completa** de la espiral con los 3 agentes conectados por `HypothesisSpec` + `LibroLord --shard`.

**Veredicto final para Nico:** Hoy EdgeLab tiene una **ventaja real confirmada (`Núcleo 3P`) + 1 candidata fuerte ortogonal (`ID17`) + 1 frente intradía realmente no explorado (lead-lag ticks/L2 fuera de ES/NQ)**. Todo el tiempo gastado en más reglas M1 OHLC, más scripts fechados en `tools/` o en empujar `ID44` en propfirms tiene EV negativo. El salto 10× está en **limpiar la memoria, expandir qué puede imaginar el motor (no su rigor estadístico) y cerrar una sola espiral conectada**.
