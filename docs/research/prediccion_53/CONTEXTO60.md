# Interés abierto y flujo agresor en dislocaciones de funding
Estado: EXPLORACION. Tanda 60. Sólo DESC. No incorporar a la canasta.
Frecuencia: 8 operaciones de 6 monedas en 11 meses DESC, 0,73 por mes. La regla sin filtro dio 40, también por debajo del mínimo de cuatro mensuales.

## Decisión
El filtro retuvo seis ganadoras, pero PUMP y ZEC explican más que el beneficio agregado. Sin esas dos operaciones el neto medio pasa de +349,49 a −11,91 bp. En 2025 hubo tres eventos y en 2026 cinco. No aumentar el número de parámetros con este conjunto.

|Contexto|N|Bruto bp|Neto bp|Mediana neta|2025|2026|Sin tres mejores|
|---|---:|---:|---:|---:|---:|---:|---:|
|Giro original|40|151,21|134,55|4,21|241,46|27,64|−15,76|
|Giro filtrado|8|365,19|349,49|43,26|1061,17|−77,53|−77,53|
|Giro descartado|32|97,72|80,81|−44,01|96,80|62,69|−80,99|
|Persistencia filtrada|23|23,12|7,92|−53,38|16,39|−32,33|−127,50|

En el giro filtrado la dirección opuesta dio −380,89 bp. Con entradas y salidas demoradas 1 y 5 minutos usando velas de transacciones, +312,79 y +268,38. Son ocho observaciones repetidas. Sin los tres mayores resultados coinciden exactamente los cinco casos de 2026, así que ambas sensibilidades se superponen.

## Qué se midió
Se conservaron las 150 dislocaciones de 12 bp de la tanda 59 y el mismo sentido del diferencial HL menos Binance. En 40 el retorno previo de 24 horas era opuesto y en 110 seguía el diferencial o era cero. Durante la hora terminada cinco minutos antes de entrar exigir reducción de contratos abiertos y más de 50 % de volumen agresor comprador en largos o vendedor en cortos. Los empates quedan fuera. Una sola regla adicional sobre una pista ya elegida en DESC.

Las 150 filas tienen interés abierto y volumen. [Métricas de Binance](https://data.binance.vision/?prefix=data/futures/um/daily/metrics/) y [velas de cinco minutos](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Kline-Candlestick-Data). El endpoint de archivos diarios liquidationSnapshot devolvió HTTP 404 en las 150 consultas. No se imputan ceros ni se atribuyen cierres a liquidaciones forzosas. El retraso de publicación histórico del interés abierto no está verificado.

Se reutiliza el neto inverso de RELATIVO59.md, con una sola posición Binance de ocho horas, funding, 5 bp de comisión supuesta por lado y profundidad extrapolada de la foto de 100 USD. Precios de referencia y universo heredado con sesgo de supervivencia. No se midieron ejecuciones reales.

## Referencia posterior y reproducción
Se enumeraron las 2.937.600 selecciones de ocho entre los 40 giros conservando cantidades por año y dirección. 287.020 (9,77 %) alcanzan la media observada y 331.800 (11,29 %) logran al menos seis aciertos. Son referencias descriptivas separadas. No controlan la selección previa, el solapamiento de monedas ni la dependencia temporal y no constituyen confirmación.

Desde la raíz con PYTHONPATH=. ejecutar contexto60.py y placebo60.py en esta carpeta. fuentes60.py permite renovar la descarga pública y sobrescribe fuentes60.csv. eventos60.csv guarda las 150 decisiones, resumen60.csv los desgloses y placebo60.csv los conteos. No se usaron REP ni HOLDOUT.
