# NQ_LARGOS_APERTURA: resultado de la lectura única del HOLDOUT A5 (2020-01 → 2026-09) (2026-12-05)

Estado: RESULTADO — EF5, apertura única pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) §8, con K27 levantado por Nico («Dale levanta
k27»). Está registrada en `HOLDOUT_VENTANAS.jsonl` y `TRIAL_REGISTRY_GLOBAL.jsonl`. TERMINAL (≥ 2026-10-01) sigue sellado. Runner:
`tools/nq_largos_apertura_a5.py leer`; números en [RESULTADO.json](RESULTADO.json).

## Veredicto: **NO_CONCLUYENTE** (positivo, sin significancia)
- 320 operaciones (el plan esperaba ≈ 342), en 450 sesiones de 21 meses HOLDOUT.
- R neto **+0,072 R/op**, sd 0,81.
- IC 90 % agrupado por día: [−0,018, +0,162]; t diario 1,32, p unilateral 0,093.
- La lectura queda gastada: no se reintenta. Por la regla del embudo, un nulo sin potencia no mata la familia.

| Regla | n | R/op | t | Exceso sobre la exposición | t del exceso |
|---|---:|---:|---:|---:|---:|
| SOM_L | 219 | +0,050 | 0,89 | **+0,005** | 0,09 |
| FRANKLIN_L | 101 | +0,121 | 1,58 | **+0,109** | 1,43 |

Diagnóstico de grilla: sin grilla. Son 2 reglas y 1 salida, congeladas antes de leer, sin perillas. 87 de los 320 días operan las dos
reglas, así que el N efectivo por día es ≈ 233.

Episodios: R neto por año del HOLDOUT (operaciones):

| Año | Operaciones | R/op |
|---|---:|---:|
| 2020 | 38 | −0,110 |
| 2021 | 44 | +0,067 |
| 2022 | 42 | −0,107 |
| 2023 | 55 | +0,110 |
| 2024 | 42 | +0,066 |
| 2025 | 51 | +0,110 |
| 2026 | 48 | +0,300 |

Meses positivos: 13 de 21.

## Lectura
- **SOM_L es exposición, no mecanismo.** Su R (+0,050) es igual al de comprar a las 09:35 todos los días HOLDOUT (+0,045). Por el
  criterio (b) del §4, la parte de SOM es deriva de la apertura de NQ. **Refutación (b) para SOM_L.**
- **FRANKLIN_L conserva su ventaja contra la exposición.** Exceso +0,109 (t 1,43), del mismo orden que en desarrollo (+0,159 desde
  2020). Es la pata que se sostiene, aunque sin significancia: con 101 operaciones el error estándar ronda 0,076.
- **El criterio (c) no se cumple:** el R desde 2020 es > 0. Dos años son negativos (2020 y 2022) y 2023–2026 positivos.
- **Para props:** esto no habilita tamaño real. Franklin compra NQ pasa al forward como pista de mecanismo y SOM_L sale como mecanismo
  propio.

Aporte al referente: se gastó la apertura del holdout, que no confirmó (+0,07 R/op, p 0,09). La lectura separó una regla que es sólo
exposición (SOM_L) de una que conserva su ventaja (FRANKLIN_L, +0,11 de exceso, t 1,4). Esa es la única pata que vale seguir.
