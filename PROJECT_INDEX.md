# EdgeLab — índice histórico de referencia (corte 2026-09-02)

> **Nota (2026-12-20):** Este archivo conserva el índice histórico del 2026-09-02. **Entrada vigente:** `CLAUDE.md` (o `AGENTS.md`/`GEMINI.md`), `docs/ESTADO_VIVO.md` y `python -m edgelab inicio`. Directorio vivo: `docs/RECURSOS_EDGELAB.md`.

Rama de integración: `foundation/f0b-compatibility-probe`. Resolver el HEAD remoto al entrar.

Este índice ordena el repositorio sin mover, mergear ni borrar historia. Autoridad: spec/manifest congelado del objeto > `PENDIENTE.md` > `docs/CURRENT.md` > estos índices > resúmenes históricos.

## Lectura corta (vigente + archivo 2026-09-02)

0. **`CLAUDE.md` / `docs/ESTADO_VIVO.md` / `python -m edgelab inicio`** — entrada vigente del repositorio. (Handoff histórico oct-2026: `docs/research/HANDOFF_2026-10-14_DATOS_L2_Y_INTEGRACION.md`.)
1. `docs/CURRENT.md` — estado vivo y bloqueo actual.
2. `docs/OPEN_IDEAS_INDEX_2026-09-02.md` — ideas, investigaciones y condiciones de reentrada.
3. `docs/PROJECT_CHRONOLOGY_2026-09-02.md` — cronología desde la baseline hasta P-68.
4. `docs/BRANCH_REGISTRY_2026-09-02.md` — 60 ramas, 17 PR y cadenas.
5. `PENDIENTE.md` — decisiones P-NN y deuda operativa detallada.
6. `docs/research/LEER.md` — rutas de evidencia por objeto.

## Estado rector

- 4 rolls NQ provisionales sobrevivieron la sensibilidad con/sin nueve feriados y conservaron ratios a 6 decimales.
- 0 rolls están certificados: el análisis asumió completitud para aislar calendario.
- El volumen del scan v2 ya excluye mantenimiento; no falta normalizar NQ 09-26 para el cálculo de rolls.
- Calendario CME **resuelto** (`4f365bf`): horas oficiales por producto capturadas con URL + SHA-256 desde el endpoint JSON de cmegroup.com, 322 sesiones 2025-08-01..2026-06-18 (`docs/research/cme_equity_index_calendar_20260902/`). Faltan: cobertura de fuente, evidencia de completitud aprobada, y Juneteenth 2026-06-19 sin adjudicar.
- EF0 permanece bloqueado.
- Outcomes, P&L y holdout requieren autorización explícita separada.
- La rama de auditoría divergente permanece `FROZEN_READ_ONLY / DO_NOT_MERGE / DO_NOT_DELETE`.

## Mapas por objeto

| Objeto | Entrada |
|---|---|
| Estado vivo | `docs/CURRENT.md` |
| Cronología | `docs/PROJECT_CHRONOLOGY_2026-09-02.md` |
| Ramas y PR | `docs/BRANCH_REGISTRY_2026-09-02.md` |
| Ideas y trabajo abierto | `docs/OPEN_IDEAS_INDEX_2026-09-02.md` |
| Decisiones formales | `PENDIENTE.md` |
| Hipótesis observacionales | `docs/HIPOTESIS_PENDIENTES.md` |
| Régimen NQ | `docs/research/CONTRACT_REGIME_STANDARD_2026-09-01.md` |
| Sensibilidad P-68 | `docs/research/nq_contract_regime_v2_20260902/nq_regime_sensitivity_v1.json` |
| Diagnóstico NQ 09-26 | `docs/research/nq0926_maintenance_diagnostic_20260902/README.md` |
| Paridad AVolClusterPOI NQ | `docs/research/AVOLCLUSTERPOI_PARITY_NQ0626_HANDOFF_2026-09-01.md` |

## Aporte al referente

El acceso canónico distingue estabilidad diagnóstica, certificación pendiente y líneas históricas sin transformar una en otra.