# EdgeLab

Sistema para encontrar, validar y desplegar edges de trading en futuros CME: **expectativa neta, válida fuera de muestra, robusta y ejecutable**, rechazando los falsos antes de arriesgar capital.

Estado: **0 edges promovidos** (`EDGES_DISCOVERED.md`). Objetivo rector: `docs/NORTH_STAR.md`.

## Empezar (en este orden)
1. **`CLAUDE.md`** (espejado en `AGENTS.md` y `GEMINI.md`) — contexto maestro unificado de sesión y reglas duras.
2. **`docs/ESTADO_VIVO.md`** — snapshot vivo y compacto del proyecto (autogenerado).
3. **`python -m edgelab inicio`** — primer comando de cada sesión (estado del árbol, campañas sin cerrar y pistas vivas).
4. **`docs/RECURSOS_EDGELAB.md`** y **`docs/SDK_QUICKSTART.md`** — directorio vivo de CLI, SDK, datasets y condiciones.
5. **`docs/MODULES.md`** / **`docs/INDEX.md`** / **`docs/INDEX.csv`** — módulos (desde `config/modules.json`) y catálogo de documentación.
6. **`docs/research/CONTEXTO_PARA_PROPONER.md`** — contexto anti-repetición para proponer ideas nuevas.
7. _Referencia histórica (oct-2026):_ `docs/research/HANDOFF_2026-10-14_DATOS_L2_Y_INTEGRACION.md`, `docs/PRODUCT.md`, `docs/PENDIENTES_DE_NICO_20261014.md`, `docs/ESTADO_Y_PENDIENTES.md`, `PENDIENTE.md`.

Verificaciones del producto: `python tools/indices.py --check`, `python tools/check_modules.py` y `python tools/docs_index.py --check`.

## Reglas que no se negocian
- Sin P&L, retornos ni holdout sin OK explícito de Nico, con manifiesto y número efectivo de hipótesis.
- Lo que decide algo vive en el repo, en Markdown. Chat, Notion y Drive son espejos.
- Los datos crudos, parte de `runs/`, oráculos reales y cuarentenas son local-only: que falten en un clon no prueba que no existan.

**Rama viva:** `foundation/f0b-compatibility-probe` (única línea: `main` se integró y se alineó el 2026-10-14, ver `docs/DECISIONES_20261014.md`). Ramas auxiliares y qué les falta integrar: `docs/BRANCH_REGISTRY_20261014.md`.
