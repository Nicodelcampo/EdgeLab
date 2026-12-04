# BUILDER_V2_VALIDACION: resultado (2026-12-04)

Estado: RESULTADO — EF3, EURUSD H1, 2012-01-01 → 2026-09-29, 2.165 días hábiles DESC de A5. Pre-registro `PREREGISTRO.md` (14 pruebas,
BH q 0,10), módulo `tools/builder_v2_validacion_20261203.py` (commiteado antes de correr). REP, HOLDOUT y TERMINAL sin leer.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Datos: `RESULTADO.json`.

Controles previos (sin retornos): la firma de las 396 estrategias, leída de cada `.sqx` con el parser del extractor, coincide con el
manifiesto de la sesión local (0 discrepancias); la hora EST+07 → Nueva York (−7 h) deja 0 aperturas en el fin de semana de FX (6.497 sin
el desfase). Fricción canónica de 6E: 2,08 pips por viaje.

| Mecanismo | Estrategias | Clústeres | Sharpe anual | t (NW) | p | Sharpe del nulo (misma firma) |
|---|---:|---:|---:|---:|---:|---:|
| ATR+BB_BAND+BREAKOUT_HL · TP amplio | 21 | 13 | +0,36 | 1,03 | 0,15 | −0,18 |
| BB_BAND · cierre por hora | 49 | 31 | +0,30 | 0,88 | 0,19 | −0,24 |
| ATR+BREAKOUT_HL+MACD · TP amplio | 8 | 4 | +0,28 | 0,83 | 0,20 | +0,14 |
| ATR+BB_BAND+KC_CHANNEL · trailing | 7 | 4 | +0,24 | 0,65 | 0,26 | −0,49 |
| BB_BAND+KC_CHANNEL · cierre por hora | 33 | 21 | +0,20 | 0,59 | 0,28 | −0,41 |
| BB_BAND+BREAKOUT_HL · cierre por hora | 7 | 7 | +0,18 | 0,53 | 0,30 | +0,01 |
| ATR+BREAKOUT_HL+PSAR · TP amplio | 2 | 2 | +0,17 | 0,49 | 0,31 | sin nulo |
| BB_BAND+BREAKOUT_HL+RANGE_EXP · trailing | 12 | 9 | +0,15 | 0,40 | 0,34 | −0,04 |
| ATR+BREAKOUT_HL+KC_CHANNEL · TP amplio | 10 | 6 | +0,15 | 0,42 | 0,34 | −0,47 |
| ATR+BB_BAND+BREAKOUT_HL · cierre por hora | 17 | 16 | +0,13 | 0,39 | 0,35 | −0,01 |
| ATR+BREAKOUT_HL+MACD · trailing | 5 | 5 | +0,07 | 0,19 | 0,42 | −0,41 |
| ATR+MACD · cierre por hora | 38 | 23 | +0,02 | 0,05 | 0,48 | −0,47 |
| BB_BAND+BREAKOUT_HL+RANGE_EXP · TP amplio | 7 | 7 | +0,00 | 0,01 | 0,50 | −0,43 |
| ATR+BB_BAND+BREAKOUT_HL · trailing | 10 | 7 | −0,06 | −0,18 | 0,57 | −0,13 |

(Todas las firmas son «entrada STOP, simétrica».)

## Veredicto
- **0/14 nominados.** Ningún mecanismo pasa BH; el mejor tiene p 0,15. No se abre REP.
- **NO_CONCLUYENTE, no refutado.** El pre-registro declaró que sólo había potencia para Sharpe ≥ 0,8 (un Sharpe de 0,3 da t ≈ 0,9). Lo
  medido está justo en esa zona: 13 de 14 canastas positivas, mediana Sharpe +0,16 neto de costos, y en 13 de 13 con control la canasta
  real supera a la del nulo de la misma firma (los nulos dan en su mayoría −0,1 a −0,5).
- Esa regularidad **no es una prueba**: las 14 canastas son rupturas sobre el mismo EURUSD y están correlacionadas; contar 13/14 como
  independientes sería inventar evidencia. Lo honesto: lo que el Builder eligió en 2003–2011 conserva un Sharpe chico y positivo
  fuera de muestra, del orden que no se puede distinguir de cero con 8 años de datos DESC. Lo que en 2009–2011 parecía Sharpe 0,8 era,
  sobre todo, selección.

Diagnóstico de grilla: no aplica — estrategias congeladas del Builder, sin re-optimizar; por mecanismo, estrategias, clústeres independientes
(ρ ≤ 0,60 en 2009–2011) y días con operación (750 a 18.217) en `RESULTADO.json`.
Episodios: meses positivos 46–55 % por mecanismo; peor mes −4,1 a −6,9 (unidades de desvío diario 2009–2011); el mejor año concentra
19–53 % de la ganancia positiva.

## Siguiente
- No re-optimizar ni elegir el mejor de esta tabla (sería selección sobre 2012+).
- Si se quiere seguir con el carril, la única pregunta con potencia es una sola hipótesis pre-registrada para la **canasta de las 14**
  (rupturas con orden stop en EURUSD H1), con el mismo método, en los meses REP: un Sharpe de 0,15–0,2 necesita décadas para
  distinguirse de cero, así que su valor sería como diversificador en una cartera, no como edge propio.

## Adenda (2026-12-04): la pregunta del motor, no la del mecanismo — EXPLORATORIO, no pre-registrado

Nico reformuló el objetivo: validar el **motor** (Builder + extractor) como generador de reglas por encima del azar, con volumen y
diversidad. Esta comparación se hizo después de ver la tabla de arriba, sobre los mismos días DESC: es exploratoria y su confirmación va a
los meses REP (sin mirar), con un pre-registro propio.

| 2012–2026 DESC, por estrategia | Reales (226) | Nulos (170, misma firma, corridos en EURUSD real) |
|---|---:|---:|
| Sharpe neto, mediana | **+0,13** | −0,14 |
| % con Sharpe neto > 0 | 67 % | 36 % |
| Sharpe bruto, mediana | +0,45 | +0,15 |
| Días con operación, mediana | 478 | 429 |

| Canasta de toda la corrida (representantes de clúster, misma construcción) | Sharpe neto | t |
|---|---:|---:|
| Real (226 estrategias, 134 clústeres) | **+0,21** | 0,61 |
| Nulos b1 … b5 | −0,18 / −0,81 / −0,62 / −0,26 / +0,06 | −0,53 / −2,36 / −1,73 / −0,70 / 0,17 |

Lectura:
- **La señal del motor persiste 15 años después.** Lo que el Builder elige sobre datos reales rinde ≈ +0,27 de Sharpe por estrategia más
  que lo que elige sobre ruido, con frecuencia parecida (no es un artefacto de costos). La caída del nivel (0,8 → 0,13) es lo esperable
  de algo elegido en pocos años; la diferencia contra el nulo es lo que mide al motor.
- **Pero todavía no es prueba.** La unidad independiente es la corrida del Builder, no la estrategia: la real queda primera entre 6
  corridas, y con 5 nulos el mejor p posible es 1/6 ≈ 0,17.
- **El volumen no da diversidad.** 226 estrategias en 134 clústeres dan una canasta de Sharpe 0,21, apenas mejor que una sola: todas cargan
  el mismo factor (ruptura/momentum en EURUSD H1). El motor genera muchas variantes de un mecanismo, no muchos mecanismos.
