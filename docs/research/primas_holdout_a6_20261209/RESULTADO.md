# PRIMAS_HOLDOUT_A6: la canasta de 5 primas da Sharpe 1,02 en 48 meses no usados; la familia de calendario, la mejor del desarrollo, da −0,44 (informativa, 2026-12-09)

Estado: RESULTADO — EF4 informativa (HOLDOUT-A6: A6-3 combinada + A6-2 por potencia 0,30), pre-registrado en [PREREGISTRO.md](PREREGISTRO.md)
(familia de lectura `PRIMAS_HOLDOUT_A6`, 6 pruebas). Apertura de las 5 familias registrada en `docs/research/HOLDOUT_VENTANAS.jsonl`
antes de calcular. TERMINAL sin leer (el tramo desde el 1-oct sigue sellado en Kaggle). Datos: `RESULTADO.json`,
`SERIES_HOLDOUT_MENSUALES.csv`, `POTENCIA.json`, `CORRELACIONES.json`. Herramienta: `python tools/primas_holdout_a6.py leer`.

## Resultado (exceso de caja, 1x costos, roll ajustado por K71)
| Serie (48 meses HOLDOUT A5) | Sharpe | t | p (1 cola) | IC 90 % | Estado (BH q 0,10 sobre 5) | DESC+REP (141 m) |
|---|---|---|---|---|---|---|
| **Canasta de pesos iguales (primaria)** | **1,017** | 2,03 | 0,021 | 0,11 a 2,03 | GANA (α 0,05) | 1,123 |
| FAM_GLOBAL_DUAL_MOM | 1,293 | 2,59 | 0,005 | 0,39 a 2,17 | GANA | 0,657 |
| FAM_ESTAC_METALES_ENERGIA | 0,901 | 1,80 | 0,036 | 0,09 a 1,50 | GANA | 0,747 |
| FAM_CREDITO_FTQ_ROTACION | 0,292 | 0,58 | 0,28 | −0,44 a 1,07 | NO_CONCLUYENTE | 0,618 |
| FAM_BONOS_METALES_MOM_ACTIVO | 0,175 | 0,35 | 0,36 | −0,54 a 1,04 | NO_CONCLUYENTE | 0,80 |
| FAM_CALENDARIO_FLUJOS | −0,440 | −0,88 | 0,81 | −1,35 a 0,56 | NO_CONCLUYENTE | 1,219 |

- Stouffer de las 5 familias: z 1,99, p 0,024. Correlación media entre familias en el holdout 0,32 (0,15 en DESC+REP).
- **La canasta replica** (1,02 contra 1,12 de desarrollo) con IC que excluye cero. Por la regla del pre-registro pasa al nivel que le da la
  posterior, a tamaño de la posterior.
- **El calendario de flujos no replica:** era la mejor familia del desarrollo (1,22; la que el triaje del 8-dic destacaba) y en el
  holdout da −0,44. No se descarta sola (NO_CONCLUYENTE, IC hasta +0,56), pero es la advertencia de la lectura: el ranking de familias del
  desarrollo no predijo el del holdout. Por eso se opera la canasta de las 5 y no las que ganaron acá (regla del pre-registro).
- La potencia de la apertura era 0,30 con la mitad del efecto: la lectura no confirma por sí sola (A6-2); entra a la posterior.

Lectura en dos preguntas: Pregunta 1 GANA (canasta Sharpe 1,017, t 2,03, p 0,021 < 0,05, IC 90 % 0,11 a 2,03, MDE 1,06; meses no usados para
elegir); Pregunta 2 SIN_PLACEBO (las primas cobran por exposición; por LECTURA-A1 eso no las mata); `decidir` → `OPERAR_LO_MAS_SIMPLE`
(la canasta de pesos iguales, sin elegir familias), a tamaño de la posterior porque la apertura es informativa.

Frecuencia: posiciones diarias casi siempre activas en la canasta; 48 meses, 67 % de meses positivos, t mensual 2,03, +0,43 % por mes en
exceso de caja (sin R: retorno de cartera).
Diagnóstico de grilla: sin grilla; 5 reglas fijas con parámetros por defecto, una canasta de pesos iguales.
Episodios: años positivos 12/16 (con los meses HOLDOUT de cada año); peor mes −3,2 % (2022-08), mejor +4,0 % (2026-01); peor año 2022
(−5,2 %); el resultado se apoya en 2020 (+7,1 %), 2025 (+5,0 %) y 2026 (+5,3 %): sin esos tres años la canasta da ≈ +0,08 % por mes (39 meses), así
que el forward tiene que mostrar que no fue un régimen.

## Cómo se usó (decidido antes)
- Libro de evidencia: candidata nueva `PRIMAS_CANASTA` (prior μ0 0,3, τ 0,3), selección DESC+REP 1,12 (no entra a la posterior) y holdout
  48 meses 1,017. Posterior: media 0,49, P(>0) 0,97, cuantil 20 % 0,27 → **PROBABLE** en `docs/cartera/EDGES_PROBABLES.md`.
- Correlaciones medidas en DESC+REP (descriptivo, `CORRELACIONES.json`): Carril 2 0,29, Macro RP 0,31, MVC1 0,32, motor V3-C 0,21,
  cripto y NQ ≈ 0. Entra a las vías `A_SWING_PERSONAL` (0,75 → 0,77) y `E_TODO_CAPITAL_PROPIO` (0,97 → 0,99).
- Forward: las 5 reglas ya están en `tools/forward_mensual.FABRICA_PRIMAS`; el tramo desde el 1-oct está sellado en Kaggle
  (`edgelab-holdout-sellado/primas_diarias`) y lo lee sólo el corredor pre-registrado.

## Cómo podría refutarse (lo que queda)
12 meses de forward de la canasta en exceso de caja ≤ 0, o una caída de −15 % de su presupuesto de volatilidad (freno común).

Aporte al referente: primera lectura de datos no usados de las primas: la canasta replica con Sharpe 1,02 y entra como PROBABLE, con la
advertencia medida de que la mejor familia del desarrollo no replicó; se opera la canasta entera, no las ganadoras.

> **Corrección 2026-12-30 (K77):** la familia de bonos y metales se leyó con cinco fondos en vez de seis (faltaba DBC por un lector mal unido). Recalculada con los seis y permiso de Nico: la canasta da **1,013** en vez de 1,017 y bonos y metales 0,129 en vez de 0,175; ningún veredicto cambia ([RESULTADO](../primas_holdout_corregida_20261230/RESULTADO.md)).
