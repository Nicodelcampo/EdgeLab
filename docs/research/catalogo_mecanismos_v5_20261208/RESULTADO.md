# CATALOGO_MECANISMOS_V5: resultado (2026-12-08)

Estado: RESULTADO — EF2. Pre-registro `PREREGISTRO.md` (enmiendas 1 y 2 antes de correr). Contado en el registro global con 3 pruebas.
- Módulo de la corrida commiteado antes de correr: `tools/corrida_mecanismos_v5.py` (commit `4b4bba25`, 5 tests).
- Antes de ese commit sólo se simuló ES para medir el tiempo: 50 s y 20.975 operaciones; no se miraron resultados.
- Datos: sólo meses DESC de A5, con 16 activos D1, de 2006 a 2025-07. REP, HOLDOUT A5, embargo y TERMINAL sin leer. Los placebos tampoco
  los leen.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Salidas:
  - `RESULTADOS.json`: pruebas, descriptivos, elecciones por origen y los 400 Sharpe de placebo;
  - `PAISAJE_CELDAS.json`: las 2.386 celdas;
  - operaciones en `data/corridas/catalogo_mecanismos_v5/` (local).

> **AFECTADO por K73 (2026-12-21)**: las columnas FOMC de us_market_events_calendar_2006_2026.parquet traen reuniones no programadas (5 en is_fomc_day, 18 en is_fomc_statement_day), falta 2012-08-01 en is_fomc_day y 8 anuncios de 2011–2012 salieron a las 12:30, antes de la salida de 13:55; se conocía desde el 2026-11-28 y sólo se había corregido en tools/pre_fomc_limpio_20261127.py. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-21: fuente única edgelab/calendario_fomc.py; sdk.datos.cargar_calendario_eventos corrige las columnas; tests/test_calendario_fomc.py impide leer la columna cruda. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

## Veredicto: NO_LANZAR. Elegir as-of entre 2.386 celdas no supera a sus placebos ni a la canasta fija

| Prueba (estadístico: Sharpe anual de la serie mensual fuera de muestra, 105 meses DESC 2011–2025) | Real | Placebos (media / p95) | p | BH q 0,10 |
|---|---:|---:|---:|:---:|
| P1 DIRECCIÓN: lado al azar, 200 placebos que repiten la elección | +0,31 | −0,17 / +0,36 | 0,080 | no |
| P2 MOMENTO, mismo lado: movimiento de otra sesión DESC, 200 placebos | +0,31 | +1,09 / +1,58 | 1,000 | no |
| P3 contra la canasta fija de 482 celdas SIN_FILTRO con prior (dif. de Sharpe; IC 90 % −0,34 a +0,80) | +0,31 contra +0,14 | | 0,316 | no |

- **Proceso:** Sharpe +0,31, con IC 90 % de −0,20 a +0,92 (bootstrap estacionario, bloque de 3 meses). t mensual 0,91 y 55 % de meses
  positivos.
- **Potencia:** el MDE pre-registrado es 0,72–0,90 de Sharpe anual. Un proceso de 0,3–0,5 no se detectaría con 105 meses.
- **Lectura del pre-registro:** el p alto de P1 y de P3 es NO_CONCLUYENTE, no refutación del catálogo. P2 no queda abierta: el proceso no
  supera ni al placebo que conserva el lado.

Frecuencia: 20.29 ops/mes, +0.204 R/mes (+0.010 R/op), t mensual 0.91, 55 % de meses positivos, 105 meses
- Canasta fija, la variante más frecuente que el pre-registro declara:
  - 518,8 ops/mes, +4,15 R/mes (+0,008 R/op);
  - t mensual 0,42 y 36 % de meses positivos.
- Ninguna de las dos rinde por mes con consistencia.
- K = 20 (descriptivo): Sharpe +0,01 y t 0,04. Más celdas no mejora.

## Qué se aprendió

1. **El momento elegido no agrega sobre uno al azar con el mismo lado.** El diagnóstico es descriptivo y no es una prueba: se calculó sobre
   las 2.108 operaciones de las celdas elegidas en sus años fuera de muestra, con 20 semillas del placebo.

   | Por operación | Real | Placebo P2 |
   |---|---:|---:|
   | Bruto medio | +0,016 R | +0,022 R |
   | Operaciones que tocan el stop (16 %) | −1,00 R | −0,01 R |
   | Operaciones que no lo tocan | +0,21 R | +0,03 R |

   - La media es casi igual. El placebo gana en Sharpe por menor dispersión: el movimiento pre-registrado `c[j+b] − c[j]` no se trunca
     en el stop.
   - Esa asimetría favorece al placebo. Igual, la media real no le gana a la del azar, así que no hay acierto de momento que rescatar.
   - El 95 % de las operaciones elegidas son largas: lo que el proceso cobra es exposición larga, sobre todo en índices de EE. UU. Es el
     mismo patrón que `F-METODO-HOBBIECODE-D1-SIN-SENAL`.
2. **El proceso decae.**
   - 2011–2019: +32,3 R en 63 meses.
   - 2020–2025: −10,9 R en 42 meses.
   - Episodios: el proceso eligió 52 celdas distintas de 23 mecanismos en 13 instrumentos.
     - Desde 2014 repite casi siempre YM PRE_FERIADO, NQ RSI2/RSI5, ES Z3_MR TEND_SMA200 y ZN TESOROS_FIN_MES.
     - Las elecciones por año están en `RESULTADOS.json` → `descriptivos.elecciones`.
3. **Los contextos no le ganan a su gemela de forma limpia.**
   - De 150 elecciones, 67 son con contexto: 53 TEND_SMA200, 9 VIX_ALTO y 5 COMPRESION_ATR.
   - En ningún caso se eligió también la gemela SIN_FILTRO, así que el contexto reemplaza a la gemela, no la complementa.
   - Con un proceso sin ventaja sobre sus placebos, eso no es evidencia a favor de los contextos.
   - Sigue vigente `F-FILTROS-CONTEXTO-SIN-FILTRO`.
4. **Combinar no agrega sobre operar todo, y operar todo tampoco gana.**
   - La canasta fija de 482 celdas da Sharpe +0,14.
   - Con todos los contextos (1.727 celdas) da +0,26 (t 0,77).
5. **Carril 2 sellado como referencia:** Sharpe +0,85, t 2,51 y 65 % de meses positivos en los mismos 105 meses.
   - Es descriptivo y no independiente: Carril 2 se descubrió con datos que incluyen estos años.
   - Sigue siendo la única pata con evidencia propia: su confirmación es su HOLDOUT A5 y el forward, no esta corrida.

Diagnóstico de grilla: sin perillas. Hay 2.386 celdas elegibles (2.138 por instrumento y 248 de cartera). El paisaje completo tiene Sharpe
mediano +0,06 en todos los meses DESC, con 57 % de celdas positivas (`PAISAJE_CELDAS.json`). Nunca se usó para elegir fuera del selector.
El N efectivo previo era ≈ 46 celdas y ≈ 8 mecanismos (`AUDITORIA_V5.json`).

Episodios: el R del proceso es positivo en 9 de 15 años de origen. La canasta fija también es positiva en 9 de 15, con años de ±200–370 R
porque las celdas de tendencia están correlacionadas.

## Descriptivos (no cuentan como pruebas)

**Cada mecanismo solo** (celdas SIN_FILTRO con igual peso, 105 meses). Hay 55 mecanismos, así que ningún t sobrevive a la multiplicidad.

| Mecanismo | Sharpe | t |
|---|---:|---:|
| PRE_FERIADO | +0,94 | 2,77 |
| PRICE_DIP | +0,83 | 2,45 |
| C2_VZ | +0,79 | 2,33 |
| C2_VBB | +0,76 | 2,25 |
| TESOROS_FIN_MES | +0,68 | 2,02 |

- **Abajo de todo:**
  - TURN_TUE_L −1,40 (t −4,15), que es la versión MetaSimu del martes de cambio de mes;
  - MON_EFF_L −0,75.
- **Prior:** de los mecanismos sin prior, ninguno queda arriba de +0,07.

**K38, antes y después de la publicación:**
- D7, IBS y RSI2 (2008) bajan de −0,4/+1,7 a −0,6/+0,5. Pero el «antes» son 14 meses y no sostiene inferencia.
- TSMOM 21/63/126/252 (2012) baja de +0,37/+0,64 (42 meses) a −0,33/+0,19 (102 meses).
- PRE_FOMC_D1 (2015) pasa de +0,31 a −0,26.
- Es consistente con primas que se achican al difundirse. Las publicadas antes de 2006 (TOM, PRE_FERIADO, Turtle) no tienen «antes».

**Fricción media en R por familia:**

| Familia | Fricción media |
|---|---:|
| Carril 2 | 0,017 |
| SQX | 0,013 |
| MetaSimu | 0,012 |
| Propios | 0,011 |

La fricción no explica el resultado: el bruto de lo elegido es +0,016 R por operación.

**Placebo P2, uso de sesiones:**
- 192.890 operaciones tomaron una sesión del mismo año.
- 1.603 tomaron una de otro año: su tramo de b sesiones no cabía en un bloque DESC de ese año.
- 72 quedaron sólo con la fricción. Esto sigue la aclaración del módulo, forzada por «REP y HOLDOUT no se leen».

## Lectura contra cero (pregunta de Nico después de ver; descriptiva, no cambia el veredicto)

Nico preguntó: «un mecanismo real puede ser peor que el mejor placebo, ¿no?». Sí:
- Los placebos responden **de dónde** viene la ganancia (acierto de lado o de momento contra exposición). No responden **si** se gana.
- Una prima de riesgo cobra por estar expuesta: beta larga, calendario de flujos, volatilidad vendida. Un placebo que conserva el lado y el
  tiempo en el mercado cobra la misma prima, así que la regla no le gana, aunque gane plata.
- En ese caso la respuesta operable no es descartar la prima. Es operar la forma más simple que la captura, porque el mejor placebo también
  se puede operar.

Contra cero, este proceso tampoco gana:

| Serie | Sharpe | IC 90 % | t | p unilateral contra 0 (t con 104 g. l.) |
|---|---:|---:|---:|---:|
| Proceso | +0,31 | −0,20 a +0,92 | 0,91 | ≈ 0,18 |
| Canasta fija | +0,14 | | 0,42 | ≈ 0,34 |

La lectura de NO_LANZAR no cambia por mirar contra cero. Con MDE 0,72–0,90, una prima de 0,3 tampoco se distinguiría de cero acá.

## Qué NO cubre (alcance de la muerte)

- **Cubre** este catálogo de 55 mecanismos D1 con su lado y su salida de origen, en los 16 activos y 5 contextos declarados, con el selector
  Top-10 por t y sus topes.
- **No cubre:**
  - otros selectores (por ejemplo, regenerar con decaimiento o con un piso de t);
  - horizontes H4 ni intradía (`MAPA_HIPOTESIS.md` §4);
  - Carril 2 como canasta sellada, que tiene su propio camino;
  - un placebo de momento que trunque en el stop. Ese sería un pre-registro nuevo: acá no se cambió nada después de ver.

## Siguiente

- **No repetir** la elección as-of sobre este catálogo D1.
- **Si se sigue,** lo que quedó arriba solo con prior apunta a fuentes que ya tienen camino propio, sin abrir otra familia:
  - PRE_FERIADO y TESOROS_FIN_MES son calendario de flujos, la pista viva `F-FABRICA-PRIMAS-PROP-V1`, cuya confirmación es su HOLDOUT A5;
  - C2_VZ y C2_VBB son patas de Carril 2.
  - Esta corrida no se usa para elegir entre ellas: el ranking de mecanismos solos es descriptivo.
- **Banda C4** para el proceso (descarte). Carril 2 sigue en su banda por su propia evidencia.
