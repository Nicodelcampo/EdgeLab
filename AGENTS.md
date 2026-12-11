# EdgeLab — instrucciones permanentes de sesión

> **Estado de hoy (generado):** `docs/ESTADO_VIVO.md` · **estado narrativo:** `docs/CURRENT.md` · **qué está en papel:** `docs/cartera/EDGES_PROBABLES.md`.  
> **Antes de cada corrida:** `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md` (versión vigente en su título) y la guía de errores `docs/research/ERRORES_Y_GUARDAS_AGENTE_DEBIAN_20261026.md`.  
> **Reglas completas:** `CLAUDE.md` (una sola vigente, la de `foundation`). **Rama viva:** `foundation/f0b-compatibility-probe`.  
> **Índices:** `docs/INDEX.md` · herramientas `docs/HERRAMIENTAS.md` · módulos `docs/MODULES.md` · protocolo `docs/DOCUMENTATION_PROTOCOL.md`. `PROJECT_INDEX.md` y `docs/BRANCH_REGISTRY_2026-09-02.md` son del 2-sep (históricos). Estado de Kaggle y del repo: `docs/ESTADO_Y_PENDIENTES.md`.

El referente canónico es `docs/NORTH_STAR.md`; sha256 del cuerpo anterior al marcador: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345` (`edgelab.research.preflight.north_star_sha256`; `tests/test_north_star_hash.py` exige que este archivo lo cite). Las enmiendas firmadas por Nico están en `docs/incidents/AMENDMENT_*.md` y mandan sobre el texto del North Star en lo que cambian. Si Notion, memoria del chat y repo divergen, manda el repo. Un spec o manifest congelado manda sobre un resumen general para el objeto que gobierna.

## Enmiendas y avisos vigentes (al 2026-12-11)

- **HOLDOUT-A4** (2026-10-22): una sola frontera, `2026-10-01`, para todos los instrumentos; todo lo posterior es holdout sellado (forward).
- **HOLDOUT-A5** (2026-11-17): holdout intercalado para campañas nuevas, por año 7 meses DESC, 2 REP y 3 HOLDOUT (`edgelab/holdout.py`, `docs/incidents/AMENDMENT_HOLDOUT-A5_2026-11-17.md`).
- **LECTURA-A1** (firmada el 2026-12-08): todo resultado responde dos preguntas, «¿gana?» (serie neta en meses no usados para elegir, familia de BH) y «¿de dónde?» (placebos de dirección y de momento, exposición equivalente). Las líneas `Pregunta 1:` y `Pregunta 2:` del pre-registro son obligatorias (`docs/incidents/AMENDMENT_LECTURA-A1_2026-12-08.md`).
- **HOLDOUT-A6** (firmada el 2026-12-09): relectura por integridad (≤ 2, α/2^(i−1)), lectura informativa sin potencia y apertura combinada (`docs/incidents/AMENDMENT_HOLDOUT-A6_2026-12-09.md`).
- **Aperturas y P&L:** desde el 2026-10-20 los aprueba el agente con pre-registro publicado, doble revisión y guardas (`docs/DECISIONES_20261020.md`). `AUTONOMIA-A1` sigue como PROPUESTA.
- **Errores con resultados afectados (K66–K72):** el registro legible por código es `config/errores_afectados.json`; esos resultados no sostienen evidencia, ejecución ni forward. K66 (financiación de ETF apalancados) está remedido en `docs/research/k66_remedicion_20261130`; K68 (roll de NT8), K69 (caché de USDJPY), K70 (corrección sin propagar), K71 (lectura indirecta sin roll) y K72 (guarda estricta del roll) en la guía de errores. Antes de cerrar un K: `python tools/grafo_integridad.py afectados --codigo <archivos corregidos> --corregido-en <commit>`.
- **Retiradas:** las carteras v2, v3 y B están refutadas (forward −18,3 R y −25,1 R; T sin señal en la historia larga) y ya no figuran como vigentes (`docs/cartera/CANASTAS_VIGENTES.md`).
- **Búsqueda a ciegas congelada** (2026-12-11, `docs/research/HANDOFF_PLAN_NICO_20261211.md`): hipótesis con antecedente antes que barridos.

## Objetivo rector

Encontrar edges netos, robustos y ejecutables. Prioridad:

1. expectativa económica neta;
2. validez fuera de muestra;
3. robustez estadística;
4. ejecutabilidad real;
5. control de riesgo;
6. paridad, determinismo, trazabilidad y visor como medios.

Paridad exacta, infraestructura, una zona o un backtest aislado no son un edge.

## Estado al 2026-09-02 (histórico: lo vigente está arriba y en `docs/ESTADO_VIVO.md`)

- Rama primaria: `foundation/f0b-compatibility-probe`; resolver el HEAD remoto al comenzar. No fijarlo por memoria porque avanzó durante la auditoría.
- 60 ramas remotas observadas, 17 PR abiertas, 0 ramas protegidas.
- Línea crítica actual: régimen contractual NQ y paridad/lifecycle de aVolClusterPOI NQ.
- Manifiesto NQ v1: `PROVISIONAL_INVALID_CALENDAR / DO_NOT_USE_FOR_EF0`.
- Scan NQ v2: 119.153.201 filas, `ABSTAIN_COMPLETENESS_EVIDENCE_REQUIRED`, 0 rolls certificados.
- Sensibilidad diagnóstica P-68: los cuatro rolls provisionales son idénticos con weekdays y con weekdays menos nueve feriados; ratios idénticos a 6 decimales. Esto no certifica el manifiesto.
- El volumen del scan v2 ya excluye mantenimiento. La normalización NQ 09-26 no era una tarea pendiente.
- Calendario CME: **resuelto 2026-09-02 (`4f365bf`)**. Fuente oficial capturada y hasheada vía el endpoint JSON de cmegroup.com (el WAF sólo bloquea curl/fetch directo). 322 sesiones 2025-08-01..2026-06-18. Pendiente: Juneteenth 2026-06-19 sin adjudicar.
- NQ 09-26: 363.601 ticks en 16:00–17:00 CT sobre 9 días. Dos hipótesis descartadas; plantilla NT8 distinta es dominante pero `root_cause_status=UNRESOLVED`.
- Paridad aVolClusterPOI NQ 06-26: FAIL, con 19 `GEOMETRY_DIFF`, 57 `MISSING_IN_NT8` y 48 `MISSING_IN_PYTHON`; primero alinear el borde de ~3 ticks.
- EF0 sigue bloqueado. Outcomes y P&L los autoriza el agente autónomo (decisión de Nico 2026-10-20, `docs/DECISIONES_20261020.md`) con pre-registro publicado, doble revisión y guardas; la apertura del holdout también la aprueba el agente, por protocolo (`edgelab/autopilot/holdout_apertura.py`).
- `audit/notion-ai-sltp-p2b-provenance-20260830`: `FROZEN_READ_ONLY / DO_NOT_MERGE / DO_NOT_DELETE`.
- `CAMPAIGN_OUTCOMES_OPENED=false` nunca se usa como afirmación global: `PREEXISTING_OUTCOME_EXPOSURE=YES`.

## Primer comando y preflight de cada sesión

```powershell
git remote -v
git fetch --all --prune
git rev-parse --show-toplevel
git rev-parse HEAD
git worktree list
git status --short --untracked-files=all
.venv\Scripts\python tools\estado.py
```

El remoto reciente se llamó `github`, no `origin`. Detectarlo. Si falta el entorno, reconstruirlo desde `requirements/core-bridge-dev.lock`; no relajar pins para obtener verde.

Antes de medir:

- confirmar rama, HEAD y root;
- confirmar un solo escritor por worktree;
- inventariar recursivamente cualquier directorio `??`;
- verificar que no haya otro proceso activo sobre los mismos outputs;
- resolver cada dato local por manifest/hash, no por nombre o ruta recordada.

## Reglas de integridad

- Una worktree por campaña que escribe; un solo escritor por directorio.
- Todo artefacto publica `head_start`/`head_end`, dirty/clean, datos, ventana y hashes.
- Un `code_commit` sobre árbol dirty no prueba qué código corrió.
- No usar `git clean` durante forense.
- Cuarentena: inventario → copia → hash origen/copia → recién después retiro.
- No mover ni renombrar paths ya citados sólo por estética.
- No modificar parquets reales ni particiones publicadas.
- Todo WARN/FAIL requiere causa raíz; no ampliar tolerancias después de ver resultados.
- Todo cambio de semántica de validación requiere decisión explícita de Nico.
- Verificar cada commit inmediatamente con su estadística de archivos.
- No borrar, cerrar ni mergear ramas sin verificar `docs/BRANCH_REGISTRY_2026-09-02.md`, ancestry, patches y decisión explícita.

## Firewall de outcomes y holdout

Holdout: frontera única `2026-10-01` (HOLDOUT-A4), intercalado A5 para campañas nuevas y relecturas según HOLDOUT-A6 (ver «Enmiendas y avisos vigentes» arriba y `edgelab/holdout.py`). La enmienda `HOLDOUT-A3` (2026-09-27: descubrimiento hasta `2026-03-31`, replicación `2026-04-01 → 2026-09-30` con una sola apertura por familia) quedó reemplazada por A4 y A5; su texto sigue en `docs/incidents/AMENDMENT_HOLDOUT-A3_2026-09-27.md`.

- Prohibido usarlo para elegir dirección, parámetros, contexto, entradas/salidas, costos o candidatos.
- Una validación target-free no autoriza outcomes.
- Antes de cualquier búsqueda sobre retornos/P&L: manifest de campaña, número efectivo de hipótesis, riesgos, datos faltantes y aprobación (desde el 2026-10-20 la da el agente con las guardas de `docs/DECISIONES_20261020.md`).
- MAE/MFE, TP/SL, WinRate, Net, retornos futuros y cualquier rescate post-hoc son outcomes.
- No trasladar costos ni parámetros entre instrumentos sin justificación y preregistro.

## Camino crítico NQ

1. Obtener y hashear horarios oficiales CME Equity Index aplicables al período.
2. Completar cobertura de fuente por contrato y trade date.
3. Producir evidencia de completitud aprobable; no usar minutos activos como prueba.
4. Reconstruir el manifiesto y verificar que sobrevivan los cuatro rolls diagnósticamente robustos.
5. Reconstruir desde raw cada intervalo contractual con reset total en el roll.
6. Resolver paridad y lifecycle de aVolClusterPOI.
7. Recién después considerar EF0.

No recortar post hoc el trace existente de NQ 06-26 ni reutilizar su estado a través del roll.

## Ramas y módulos

- Primary: `foundation/f0b-compatibility-probe`.
- Auditoría divergente: congelada; sólo auditoría por merge-base, paths y patches.
- GATE: `research/gate-regime-context`; no operativo.
- Crypto/contextos: `work/crypto-context-foundation-20260824`; módulo separado.
- G2: dos contratos rivales (`fix/g2-a1-*`); no adjudicar por check verde.
- `main`, `backup/*` y `preserve/*` divergen deliberadamente.
- Ver las 60 refs en `docs/BRANCH_REGISTRY_2026-09-02.md`.

## Datos y material externo

`/data/`, parte de `runs/`, oráculos reales y cuarentenas son local-only por diseño. Su ausencia de un clon no significa inexistencia. Leer:

- `docs/REPOSITORY_VISIBILITY_AUDIT_2026-08-24.md`;
- `docs/EXTERNAL_ARTIFACTS_MANIFEST_2026-08-24.json`;
- `docs/incidents/INCIDENTE_OUTCOMES_UNTRACKED_2026-08-24.md`.

Nunca versionar credenciales o secretos para hacerlos visibles. Visibilidad significa manifest, identidad, procedencia y responsable; no necesariamente payload.

## Rituales permanentes

- Todo checkpoint termina con **`Aporte al referente: …`**.
- Toda población enumera antes su event-space y alternativas.
- Separar evento de estado.
- Cadena: geometría/lifecycle → información → P&L bruto → edge neto/replicado.
- Todo nulo publica MDE, canal direccional, canal no direccional y distribución.
- Toda muerte tiene alcance preciso.
- Fuente antes que recuerdo; integridad antes que interpretación.
- Registro MEDIDO/NO MEDIDO se actualiza en el mismo commit que el resultado.

## Punteros

- `PROJECT_INDEX.md`
- `AUDITOR_START_HERE.md`
- `docs/CURRENT.md`
- `docs/PROJECT_CHRONOLOGY_2026-09-02.md`
- `docs/BRANCH_REGISTRY_2026-09-02.md`
- `docs/OPEN_IDEAS_INDEX_2026-09-02.md`
- `docs/NORTH_STAR.md`
- `PENDIENTE.md`
- `docs/REPOSITORY_VISIBILITY_AUDIT_2026-08-24.md`
- `docs/edge_validation_contract.md`
- `docs/nt8_indicator_parity_contract.md`
- `docs/incidents/`

Los documentos del 24 y 28 de agosto preservan historia, pero ya no son el punto de entrada vigente.

## Aporte al referente

Las instrucciones de sesión apuntan al corte real del 2-sep, conservan los firewalls y distinguen robustez diagnóstica de certificación contractual.