# Petróleo y gas después del informe de inventarios de la EIA

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta: no paga, ni a favor ni en contra del golpe.** El precio sigue apenas en la dirección del golpe de 10:30–10:35, pero ese empuje es más chico que el costo y no se distingue de cero ni de los otros días de la semana. Conviene cerrar la idea en esta forma.

Entrada en la apertura de 10:36, sin stop, un micro de petróleo (MCL) o un contrato de gas (NG), costo doble. Todo en ATR (rango medio de las 20 sesiones previas).

| Mercado y salida | Casos | Bruto a favor (t) | Neto a favor (t) | Neto en contra (t) | Neto a favor desde 2020 (t) | Otros días, bruto a favor |
|---|---|---|---|---|---|---|
| Petróleo, 12:00 | 309 | +0,013 (0,8) | −0,042 (−2,4) | −0,069 (−4,0) | −0,039 (−1,4) | −0,002 |
| Petróleo, 14:28 | 308 | +0,025 (0,9) | −0,031 (−1,2) | −0,081 (−3,0) | +0,006 (0,1) | −0,013 |
| Gas, 12:00 | 358 | +0,013 (0,8) | −0,044 (−2,7) | −0,070 (−4,2) | −0,020 (−0,8) | −0,013 |
| Gas, 14:28 | 356 | +0,030 (1,2) | −0,028 (−1,1) | −0,087 (−3,5) | +0,022 (0,6) | −0,012 |

- **El costo doble no es lo que la hunde.** El costo doble ronda 0,056 ATR; con costo simple el neto a favor queda cerca de cero a las 14:28 y negativo a las 12:00.
- **Volatilidad propia alta** (percentil 70 o más): no ayuda. Neto a favor entre −0,026 y −0,064.
- **Tamaño del golpe** (menos de 0,05; 0,05–0,12; más de 0,12 ATR): tampoco. El único neto positivo del período completo es gas con golpe chico hasta 14:28: +0,017, t 0,3, 47 casos. Con golpe grande: petróleo −0,002 y gas −0,034 a las 14:28.
- **Sin los 10 mejores días** pierden todos los grupos, aun leídos por su mejor lado (−0,062 o peor).

**Cuántas se miraron:** 28 grupos (2 mercados × 2 salidas × 7 cortes), leídos a favor y en contra: 56 lecturas. Los cortes de tamaño se fijaron mirando sólo el tamaño de los golpes, no su resultado. Tabla completa en `TABLA.csv`.

**Cómo se ubicó el informe:** la vela de 10:30, ya cerrada, tiene más de 2 veces el rango y más de 3 veces el volumen de las 14 velas de 10:15 a 10:28. Aparece en el 78 % de los miércoles de petróleo y el 90 % de los jueves de gas, contra 2–8 % los demás días. Sólo se usan esos miércoles y jueves; las publicaciones corridas a otro día quedan afuera. El control son lunes, martes y viernes con la misma regla.

**Qué está en contra o queda abierto**
- Con unos 300 casos por mercado, una continuación real de hasta unos 0,08 ATR brutos a las 14:28 no se puede descartar (0,056 es el costo doble): lo medido no la muestra, pero tampoco la excluye.
- El filtro de detección deja afuera los informes con poca reacción.
- En golpes de más de 0,12 los otros días dan sólo unos 60 casos: ese control es flojo.
- El costo doble es un supuesto; no se midió el spread real de 10:36.

**Antes de esto:** `F-NG-EIA-CONTINUACION` (gas 10:45 a 14:25), `F-FLUJOS-HORA-FIJA-NO` y `F-IDEAS-WEB-NEON-FUTUROS-NO` ya decían que no, y la primera pedía no probar más horarios. Lo nuevo acá es ubicar el informe por la propia vela, entrar a las 10:36 y separar por volatilidad y tamaño. El resultado coincide.

**Qué sigue:** nada con sólo precio. Reabrir únicamente con la sorpresa contra el consenso, si aparece esa serie.

**Línea de factor propuesta (sin escribir):** `F-EIA-GOLPE-1036-NO`, NO_REPETIR: «Petróleo y gas: seguir o revertir el golpe de 10:30–10:35 del informe de inventarios desde 10:36 hasta 12:00 o 14:28 no paga, ni con volatilidad alta ni con golpe grande». Efecto: bruto a favor +0,013 a +0,030 ATR (t 0,8 a 1,2), neto −0,028 a −0,044 con costo doble.

Scripts: `previa.py` (minuto y tamaño del golpe) y `medir.py` (resultados).
