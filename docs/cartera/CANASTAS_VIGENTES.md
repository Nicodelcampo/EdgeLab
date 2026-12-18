# Canastas vigentes — qué se opera, con qué evidencia y cómo auditarlo

Estado: VIGENTE (GENERADO por `python tools/canastas_vigentes.py --write`; no editar a mano). 0 edges promovidos: nada se opera con dinero real; operar lo decide Nico. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

Lo que hoy está en papel o forward, con su nivel y su tamaño, está en `docs/cartera/EDGES_PROBABLES.md` (`python tools/edges_probables.py --write`). Este documento ya no lista canastas propias: las tres que listaba se refutaron.

## Cómo auditar

- Cada número sale de un archivo committeado; el historial de git dice quién y cuándo lo cambió.
- Aperturas del holdout en `docs/research/HOLDOUT_VENTANAS.jsonl`; pruebas contadas en `docs/research/TRIAL_REGISTRY_GLOBAL.jsonl`.
- Costos: sólo `config/costos/costos_canonicos.json` (`edgelab/costos.py`).

## Retiradas (refutadas, no se operan)

| Canasta | Por qué se retiró | Fuente | Archivo operativo (queda como registro) |
|---|---|---|---|
| Cartera v2 | holdout +14,2 R (p 0,13) y después forward −18,3 R con la regla congelada | docs/DECISIONES_20261208.md; VEREDICTO_M1_20261117 | `docs/research/cartera_20261116/CARTERA_V2_OPERATIVA.json` |
| Cartera v3 | forward −25,1 R con la regla congelada | docs/DECISIONES_20261208.md; VEREDICTO_M1_20261117 | `docs/research/cartera_20261116/CARTERA_V3_OPERATIVA.json` |
| Cartera B (T + Z + R de FundedSync) | Retirada por decisión de cartera. La revisión de T distingue señal bruta débil de ventaja neta antes de 2020, sin rehabilitar B. | docs/research/HANDOFF_PLAN_NICO_20261211.md §7 y docs/research/m1_largo_20261117/RESULTADO_T_2020.md §1 | `docs/research/fundedsyncstack_20261115/CARTERA_B_OPERATIVA.json` |

Las tablas por regla y la simulación en LucidFlex de estas canastas están en la versión de este archivo anterior al 2026-12-11 (historial de git) y en `docs/research/propfirm_lucidflex_20261117/CANASTAS_LUCID.json`.

## Lo que NO está demostrado (leer antes de operar)

- Ningún edge está promovido: lo que está en papel decide en el forward, con la regla congelada.
- Una media de desarrollo de reglas elegidas entre muchas es optimista: la expectativa honesta está entre cero y la contraída.
- La vida de una ventaja en este dominio (NQ/ES intradía) todavía no está medida (paso 1b de `docs/research/urgencia_vs_evidencia_20261117/PROPUESTA.md`).
