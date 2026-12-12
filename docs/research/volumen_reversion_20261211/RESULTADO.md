# VOLUMEN_REVERSION, resultado en DESC (2026-12-11)

Pre-registro: `PREREGISTRO.md` (commit 788c34638, contado en `TRIAL_REGISTRY_GLOBAL.jsonl` en 4aafbe33d: 2 pruebas).
Corrida: Kaggle `nicolasbuttaro/edgelab-volumen-reversion-20261211` versión 1, sin internet, script generado por
`tools/kaggle_volumen_reversion_20261211.py` en 788c34638, md5 9375865569f47ca6e54dc6bf26ae9551. Sólo meses DESC, entre 1.900 y 2.760
sesiones por mercado. Números crudos en `RESULTADO.json`.

Regla (la del pre-registro): volumen anormal = log del volumen de la sesión menos la media de las 20 sesiones válidas previas; si supera
el tercil superior de las 60 previas, la sesión siguiente va contra el signo del retorno de hoy. Costo base y adverso de `edgelab/costos.py`.

## Pregunta 1, ¿gana? (LECTURA-A1)

| Canasta | Meses | Neto por mes (desvíos) | t | p bootstrap | BH q 0,10 | Costo adverso | MDE80 | Sharpe anual (IC 90 %) | Lectura |
|---|---|---|---|---|---|---|---|---|---|
| V1 metales y energía (GC SI HG CL NG) | 128 | −0,31 | −2,10 | 0,98 | no | −0,42 | 0,36 | −0,64 (−1,16 a −0,14) | NO_GANA |
| V2 tasas y monedas (ZN ZB 6E 6B) | 141 | −0,18 | −1,28 | 0,90 | no | −0,45 | 0,35 | −0,37 (−0,79 a 0,05) | NO_GANA |

Las dos pierden después de costos y el extremo superior del IC del Sharpe queda debajo de 0,30 (en V1, incluso debajo de cero): con
potencia, no sirve. Los nueve mercados dan neto negativo. Unos 6 eventos por mes por mercado, como pedía el pre-registro.

## Pregunta 2, ¿de dónde? (no mata)

| Canasta | Momento corrido 1 / 5 sesiones | Dirección al azar (300 sorteos) | Largo siempre, misma fracción | Reversión sin filtro de volumen | Reversión con volumen bajo |
|---|---|---|---|---|---|
| V1 | −0,22 / −0,32 | media −0,26, p 0,63 | +0,02 | −0,41 | −0,28 |
| V2 | −0,23 / −0,20 | media −0,43, p 0,07 | −0,02 | −0,48 | −0,45 |

Bruto por evento (en desvíos de la sesión) contra costo base por evento:

| Mercado | Bruto con volumen alto | Bruto con volumen bajo | Costo base |
|---|---|---|---|
| GC / SI / HG | −0,013 / −0,027 / +0,032 | −0,010 / −0,006 / −0,009 | 0,044 / 0,058 / 0,056 |
| CL / NG | −0,031 / +0,025 | −0,006 / −0,034 | 0,027 / 0,053 |
| ZN / ZB | +0,077 / +0,046 | +0,002 / +0,073 | 0,129 / 0,124 |
| 6E / 6B | +0,019 / +0,008 | −0,036 / −0,003 | 0,036 / 0,053 |

- En metales y energía no hay bruto: la reversión con volumen alto no se distingue de la dirección al azar (p 0,63).
- En tasas y monedas el bruto es positivo en los cuatro mercados y, salvo ZB, mayor con volumen alto que con bajo, que es lo que dice
  Campbell, Grossman y Wang. Pero el costo por evento es entre 1,7 y 6 veces el bruto. Con el neto negativo, el p de dirección al azar
  (0,07) no mide acierto: lo dejo como descriptivo.

Frecuencia: unos 6 eventos/mes por mercado (pre-registro); V1 −0,307 desvíos/mes, t mensual −2,10, 42 % de meses positivos, 128 meses; V2 −0,181 desvíos/mes, t mensual −1,28, 46 % de meses positivos, 141 meses. Unidad: desvíos del retorno del horizonte, no R.

Lectura en dos preguntas: V1 = NO_GANA + EXPOSICION → DESCARTAR; V2 = NO_GANA + LADO, muere por fricción con bruto positivo chico → DESCARTAR.

Salida de `edgelab.research.lectura_dos_preguntas.decidir` con el estado de la pregunta 1 puesto con su misma regla (BH y SHARPE_UTIL
0,30 sobre el IC del script).

## Decisión

- **V1 se descarta** y queda NO_REPETIR.
- **V2 se descarta en esta forma.** Como el pre-registro decía, al morir por fricción con bruto positivo queda anotada como palanca de
  diseño: en tasas la reversión diaria con volumen alto sólo puede pagar con una ejecución mucho más barata o sosteniendo varias sesiones.
  El bruto no se probó contra cero, así que es una pista, no un efecto. No se vuelve a medir en DESC.
- Pruebas contadas: 2.

## Qué aprende el generador

1. **Filtro de costo antes de gastar una prueba.** Una regla diaria de un día de tenencia en futuros carga entre 0,03 y 0,13 desvíos
   por evento solo de costo base. Los efectos diarios publicados están en ese mismo orden. El generador debería exigir, antes de correr,
   un bruto esperado por evento (del paper o de una medición previa) de al menos el doble del costo del mercado, o una tenencia más larga.
   Con ese filtro este lote no se habría corrido en tasas.
2. **El volumen de los futuros M1 cambia de sentido con el mercado.** En metales y energía el volumen alto no separa reversión de
   continuación; el trabajo de Llorente y otros es de acciones, y su mecanismo (cobertura contra información) no se traslada solo.
3. Con este lote son tres familias seguidas (subastas, COT, volumen) sin ventaja en DESC. Las tres eran reversiones o provisión de
   liquidez de corto plazo en futuros líquidos: ese hueco del mapa está más cerrado de lo que parecía.
