# C2VZ_GLOBEX_HOLDOUT_A6: lectura informativa del HOLDOUT A5 de C2VZ_GLOBEX (resultado, 2026-12-09)

Estado: RESULTADO — EF4 informativa (HOLDOUT-A6 §A6-2), pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (familia
`C2VZ_GLOBEX_HOLDOUT_A6`, 1 prueba, padre `C2VZ_INTRADIA`). Apertura registrada en `HOLDOUT_VENTANAS.jsonl` antes de calcular
(`C2VZ_INTRADIA::globex_holdout_A5_informativa_A6_20261209`). TERMINAL sin leer. Runner: `tools/c2vz_globex_holdout_a6.py leer`;
números en [RESULTADO.json](RESULTADO.json) y la serie en [SERIE_HOLDOUT_MENSUAL.csv](SERIE_HOLDOUT_MENSUAL.csv). Lector con el roll
ajustado (K68, corregido antes de leer).

## Veredicto: **NO_CONCLUYENTE**, positivo y chico
| Tramo | Operaciones | R/op neto | R/op bruto | Sharpe mensual | t |
|---|---:|---:|---:|---:|---:|
| REP (2026-11-30) | 563 | +0,034 | +0,084 | 0,53 | 0,86 |
| **HOLDOUT A5** (48 m) | **767** | **+0,018** | **+0,068** | **0,19** | **0,38** |

- IC 90 % del Sharpe −0,76 a 0,96 (bootstrap); MDE al 80 % 1,24. p unilateral 0,35. La potencia previa era 0,28: la lectura no podía
  confirmar el efecto de REP, por eso es informativa.
- La fricción se come ≈ 3/4 del bruto: +0,068 → +0,018 R. El bruto se sostiene (REP +0,084, HOLDOUT +0,068), pero con un stop de 0,5 ATR
  la fricción pesa ≈ 0,05 R por viaje.
- Por índice (neto): YM +0,057, RTY +0,030, NQ +0,006, ES −0,013.

Lectura en dos preguntas: Pregunta 1 NO_CONCLUYENTE (Sharpe 0,19, t 0,38, p 0,35, IC 90 % −0,76 a 0,96, MDE 1,24; meses no usados para
elegir; prueba única). Pregunta 2 no aplica en esta lectura (sólo compradora, declarado antes). `lectura_dos_preguntas.decidir` →
**FORWARD_LO_MAS_SIMPLE**.
Frecuencia: 767 operaciones en 48 meses (16 por mes entre los 4 índices); 24 de 48 meses positivos; +0,29 R por mes.
Diagnóstico de grilla: sin grilla; una regla fija de una noche.
Episodios: R neto por año (3 meses HOLDOUT cada uno): positivos 2013, 2014, 2016 (+14,1), 2018, 2019, 2020 (+13,3), 2021 (+8,8), 2025, 2026
(+15,8); negativos 2011, 2012 (−8,7), 2015, 2017, 2022 (−12,3), 2023 (−9,7), 2024 (−6,4). Peor mes −11,7 R. Alterna rachas de varios años.

## Lectura
- **Suma al libro como candidata nueva, sin peso.** `C2VZ_GLOBEX` queda con posterior 0,18 (P(>0) 0,78, POSIBLE). En la vía de props su peso
  es 0: NQ T+R y RQ5 tienen más media.
- **La frecuencia está, la ganancia por viaje no.** Opera 16 veces por mes dentro del plano diario de las props. Con un stop de 0,5 ATR la
  fricción se lleva casi todo. Un stop más ancho sería otra regla: se decidió antes no ajustarlo mirando datos.
- **No hay razón para pasarla a real.** Sigue en papel. La apertura de `C2VZ_INTRADIA` quedó gastada.

Aporte al referente: se leyó sin forward la única forma de C2_VZ compatible con props. Antes de leer se corrigió el roll de NT8, que caía
dentro del tramo. Da +0,02 R/op neto (no concluyente). La lección para frecuencia: la noche paga en bruto, pero con stops chicos la fricción
se lo come.
