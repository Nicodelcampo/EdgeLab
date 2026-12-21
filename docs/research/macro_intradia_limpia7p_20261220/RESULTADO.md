# Resultado — `macro_intradia_limpia7p_20261220` (`MACRO_INTRADIA_LIMPIA7P`, lectura única en `REP`)

Fecha: 2026-12-20
Estado: RESULTADO
North Star `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Etapa EF3 (`DESC` + **1 única lectura confirmatoria en `REP` de A5**; `EMBARGO`, `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
Frecuencia: `~16` operaciones de pata/mes (`610` ops en `DESC`, `168` ops en `REP`, span de sesiones de `RTY` `2017–2026`, `1` micro/pata, stop barra-a-barra M1 fijo `$150 USD` por pata).
Veredicto: **NO_CONFIRMA_REP** (mantiene signo positivo `1×` y `2×` costo y roza `p_placebo = 0,102`, pero no alcanza significancia en `LibroLord` con `p_mes = 0,248`; las 3 patas de `RTY` se revierten en `REP`).

> **AFECTADO por K73 (2026-12-21)**: las columnas FOMC de us_market_events_calendar_2006_2026.parquet traen reuniones no programadas (5 en is_fomc_day, 18 en is_fomc_statement_day), falta 2012-08-01 en is_fomc_day y 8 anuncios de 2011–2012 salieron a las 12:30, antes de la salida de 13:55; se conocía desde el 2026-11-28 y sólo se había corregido en tools/pre_fomc_limpio_20261127.py. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-21: fuente única edgelab/calendario_fomc.py; sdk.datos.cargar_calendario_eventos corrige las columnas; tests/test_calendario_fomc.py impide leer la columna cruda. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

## Decisión `LibroLord` (1 prueba, sin grilla)

| Campo | Valor |
| --- | --- |
| Familia | `MACRO_INTRADIA_LIMPIA7P` |
| Reserva `t` | `1` (`macro_intradia_limpia7p_20261220`) |
| Nivel reservado | `0.010937333410740489` |
| `p_simes` (`p_mes` unilateral `REP`) | `0.248` |
| Rechazo | `false` |

## Lectura en dos preguntas:

Pregunta 1: en la lectura única confirmatoria de `REP` (`395` sesiones, `19` meses calendario A5 con actividad, `168` ops), la cartera congelada de 7 patas (`1` micro/pata, stop `$150`) rindió **`+$637,76`** (**`+$96,77`** a `2×` costo), `+$3,80/op` (`+0,0253 R/op`), `MDD -$624,69`, `Sh_d_1x = +0,447` (`2× = +0,069`), `Sh_m = +0,496` (`IC90 [-0,68; 1,25]`, `t_mes = 0,62`, **`p_mes = 0,248`**). Frente a `DESC` (`+$8.007,30`, `Sh_d_1x = 1,200`, `p_mes = 0,011`), el efecto se contrae a menos de un tercio y **no confirma** bajo `LibroLord`.

Pregunta 2: frente al placebo de fechas permutadas (`B = 400`), `REP` supera la media nula (`-$363,68`) con **`p_placebo = 0,1022`** (marginal; en `DESC` fue `p_placebo = 0,0025`). En el desglose descriptivo sin selección a posteriori, **toda la pérdida en `REP` provino de las 3 patas de `RTY`** (`-$723,89` acumulados: `FOMC_RTY -$19,81`, `VIX_RTY -$340,48`, `IBS10_RTY -$363,60`), mientras que **las 4 patas de `NQ/YM/ES` conservaron signo positivo tanto en `DESC` como en `REP`** (`+$1.361,64` en `REP`).

## Comparativa `DESC` vs `REP` (cartera 7 patas, `1` micro/pata, stop `$150`)

| Métrica | `DESC` (`1.318` ses, `63` m) | `REP` (`395` ses, `19` m) |
| --- | ---: | ---: |
| Días activos / ops totales | `356` / `610` | `99` / `168` |
| Neto `1×` costo (USD) | `+$8.007,30` | `+$637,76` |
| Neto `2×` costo (USD) | `+$5.831,26` | `+$96,77` |
| Neto / día activo (USD) | `+$22,49` | `+$6,44` |
| Neto / op (`R_medio_op`) | `+$13,13` (`+0,0875 R`) | `+$3,80` (`+0,0253 R`) |
| `R_total` / acierto día activo | `+53,38 R` / `56,2 %` | `+4,25 R` / `47,5 %` |
| `MDD` (USD) | `-$723,65` | `-$624,69` |
| `Sharpe` diario (`1×` / `2×`) | `1,200` / `0,885` | `0,447` / `0,069` |
| `Sharpe` mensual (`IC90`) | `1,219` (`[0,66; 1,78]`) | `0,496` (`[-0,68; 1,25]`) |
| `t_mes` / `p_mes` | `2,79` / `0,011` | `0,62` / **`0,248`** |
| Placebo media (USD) / `p_placebo` | `-$1.574,28` / `0,0025` | `-$363,68` / `0,1022` |

### Estabilidad anual (`USD`, `1×` costo)

| Año | `2017` | `2018` | `2019` | `2020` | `2021` | `2022` | `2023` | `2024` | `2025` | `2026` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `DESC` | `-$154,38` | `+$520,98` | `-$277,81` | `+$2.790,76` | `+$851,37` | `+$2.461,49` | `-$367,95` | `+$988,99` | `+$448,76` | `+$745,09` |
| `REP` | `+$76,74` | `-$66,30` | `-$6,05` | `+$35,50` | `-$27,63` | `-$74,37` | `+$92,01` | `-$375,90` | `+$200,49` | `+$783,27` |

## Desglose descriptivo por pata (`DESC` vs `REP`, sin re-selección)

| Pata | `DESC` ops | `DESC` USD/op (`R/op`, `2×`) | `REP` ops | `REP` USD/op (`R/op`, `2×`) | Lectura |
| --- | ---: | ---: | ---: | ---: | --- |
| `F4_FOMC_RTY__GLOBEX` | `41` | `+$21,00` (`+0,140 R`, `+$18,12`) | `10` | `-$1,98` (`-0,013 R`, `-$4,86`) | Se revierte |
| `F6_VIX_RTY__LONDON` | `198` | `+$5,43` (`+0,036 R`, `+$2,71`) | `45` | `-$7,57` (`-0,050 R`, `-$10,25`) | Se revierte |
| `F1_IBS10_RTY__RTH_CLOSE` | `128` | `+$10,59` (`+0,071 R`, `+$7,71`) | `43` | `-$8,46` (`-0,056 R`, `-$11,20`) | Se revierte |
| `F4_FOMC_NQ__GLOBEX` | `41` | `+$70,51` (`+0,470 R`, `+$62,66`) | `10` | `+$44,49` (`+0,297 R`, `+$40,93`) | Sostiene |
| `F4_FOMC_YM__RTH_OPEN` | `41` | `+$5,21` (`+0,035 R`, `+$1,74`) | `10` | `+$14,96` (`+0,100 R`, `+$11,21`) | Sostiene |
| `F1_IBS10_YM__RTH_CLOSE` | `120` | `+$0,09` (`+0,001 R`, `-$3,71`) | `40` | `+$18,84` (`+0,126 R`, `+$15,28`) | Sostiene |
| `F4_FOMC_ES__GLOBEX` | `41` | `+$39,06` (`+0,260 R`, `+$33,43`) | `10` | `+$1,35` (`+0,009 R`, `-$4,42`) | Positivo débil |

## Cierre

No se declara confirmación sobre `REP` ni se seleccionan patas a posteriori sobre este mismo `REP`. La sobre-ponderación de `RTY` elegida en `DESC` es un caso típico de sobreajuste por selección de subconjunto (`-$723,89` en `REP`). El mecanismo subyacente **no queda refutado** (`p_placebo = 0,1022`, `1×` y `2×` positivos, y `4/4` patas de `NQ/YM/ES` positivas en ambos bloques), por lo que queda como **`PISTA_VIVA`** con foco futuro **únicamente** en datos no vistos o forward (especialmente `F4_FOMC_NQ__GLOBEX`, `F4_FOMC_YM__RTH_OPEN` e `IBS10_YM__RTH_CLOSE`), sin repetir variantes sobre `RTY` con stop `$150`. Registrada en `docs/research/FACTORES.jsonl` como `F-MACRO-INTRADIA-LIMPIA7P-REP`.
