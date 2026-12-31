# Cartera con oro y binarias de USD/JPY en el fixing de Tokio

Estado: EXPLORACION. Sólo DESC. REP, HOLDOUT y terminal sin abrir.

## Dos decisiones separadas

En [la canasta](CANASTA.md) se compararon seis combinaciones de cuatro patas publicadas. El oro de madrugada reduce la dependencia de los índices. Seguir en papel por frecuencia y costo de evaluación. La binaria está fuera de la cuenta prop. En [plataformas](PLATAFORMAS.md) se detallan horarios publicados, pagos y prueba manual.

## Método de binarias

Se evalúan tres señales en UTC y nueve vencimientos con tres demoras (81 combinaciones por grupo, no independientes). CALL 00:50 antes del fixing, PUT 00:55 al fijar, PUT 01:00 después. Se separan días de pago japonés, anticipos por días no hábiles, fin de mes y control en los demás días hábiles. El grupo pagos reúne los tres primeros tipos. Usa 5, 10, 15, 20, 25 y último día hábil ajustados con el calendario bancario del SDK. Se exige DESC tanto para el día de Tokio como para la fecha civil previa de Nueva York.

Precio medio del último tick disponible a la aceptación y al plazo exacto desde ella. Se excluyen pares con antigüedad superior a cinco segundos en algún extremo. Empate devuelto. Una unidad por señal. Una ganancia paga 0,90 neto y perder cuesta una unidad. Acierto es ganadas sobre el total válido, incluidos empates. En BINARIAS41, minimo es la razón entre pérdidas y ganancias en cantidad. Margen exige ganar por más de 0,001 JPY. Cruce exige superar ambos lados del spread. Desfase exige ganar aun liquidando medio segundo antes y después y castiga faltantes. Son escenarios hipotéticos. Ninguno reproduce una plataforma verificada.

Reproducir con `python tokio41.py /ruta/ticks` y `python bloques41.py`. Archivos de Kaggle de nicolasbuttaro, edgelab-dukascopy-usdjpy-2016-2022 (USDJPY_ticks_AAAA.parquet) y edgelab-dukascopy-6j-usdjpy (USDJPY_ticks.parquet). Las series guardadas son diferencias firmadas de precios. El primer corte de 2018–22 se reprodujo tras recortar por hora. BLOQUES41 remuestrea 10.000 veces meses completos emparejados con controles y muestra percentiles 2,5 y 97,5. No corrige selección ni valida fuera de muestra. La [exploración de Antigravity](https://github.com/Nicodelcampo/EdgeLab/blob/6868919d/docs/research/binarias_ticks_spot_20261230/EXPLORACION.md) ya había examinado el fixing en estos años con otra implementación.

## Lectura en dos preguntas

**¿Gana en la referencia?** En 2016–septiembre de 2026 se identificaron 417 días de pago en DESC, cerca de 3,2 por mes calendario transcurrido. Para PUT 00:55 UTC a 300 s y demora de 1 s hubo 407 pares válidos, 67,3 % de acierto y +27,9 % por unidad al 90 %. El control registró 52,5 % en 999 observaciones. El diferencial entre grupos tuvo intervalo descriptivo mensual de +16,7 a +38,1 puntos de expectativa. En 2023 en adelante, 66,9 % de acierto en 142 pagos. Al subir la demora a 5 s en toda la muestra, 62,4 % de acierto en 415 pagos. El cruce bid/ask como estrés todavía deja +6,7 % con esa demora. No trasladar el porcentaje de ganancia a una plataforma.

**¿Qué lo explica y qué puede romperlo?** Compatible con desarme tras compras de dólares de importadores japoneses. A 5 s el acierto cae del 72,9 % con 1 s de demora al 52,3 % con 5 s. En este último escenario los empates devueltos dejan +1,7 % de expectativa, intervalo mensual de −7,4 a +11,1 %, y descontar sólo 0,001 JPY con empate perdido deja −13,9 %. Un tick cruzado invalida la observación sin usar el siguiente. Se detectaron 189 ticks cruzados en las ventanas de 2024. Conservar 300 s como prueba primaria y no extrapolar 5 s. A 900 s la referencia dio 62,9 % en 369 observaciones con 1 s de demora, pero faltaron 48 posibles. Al pago hipotético del 76,2 % y empate perdido eso daría +10,8 % por válida y −2,0 % si todas las ausentes hubiesen perdido. Es una sensibilidad al pago observado en otra hora.

## Extensión a 13 pares

Se añadieron 80 comparaciones en aperturas M1 y 72 en ticks de EURUSD y GBPUSD, incluyendo controles, sin sumar horizontes que se solapan. El patrón más claro sigue al yen. En M1 de días de pago, a cinco minutos, EURJPY dio 68,3 %, AUDJPY 67,5 % y GBPJPY 62,4 %. Si la entrada se posterga un minuto, bajan a 58,2 %, 56,0 % y 55,6 %. Las correlaciones de los cambios firmados entre cruces fueron 0,83–0,92. Una sola exposición económica. M1 usa el primer precio de la barra y no permite determinar el segundo de la primera actualización. No se filtró por el volumen posterior a la entrada.

Corrida de `python cruces41.py carpeta_m1 carpeta_ticks_recientes carpeta_eurusd_1822 carpeta_gbpusd_1822`. Datos de nicolasbuttaro en Kaggle, edgelab-dukascopy-m1-20261222, edgelab-dukascopy-6e-eurusd, edgelab-dukascopy-6b-gbpusd, edgelab-forex-eurusd-ticks-1822-20261230 y edgelab-forex-ticks-20261230 (GBPUSD según manifiesto). Sólo meses elegibles por A5. Para comparar en Londres se usaron los mismos hábiles japoneses y último día de lunes a viernes del mes, que puede diferir del calendario bancario británico. Se invierte el signo del movimiento 15:57:30–16:02:30 hora local si no fue cero, con órdenes simuladas después de terminar la ventana.

Londres a 300 s con un segundo de demora dejó en GBPUSD 28 aciertos de 39, +36,4 % simulado frente a −1,5 % en 1.072 controles. La media fue +20,9 % en 2018–22 y +56,5 % desde 2023. Es una pista de muy baja frecuencia. En EURUSD el primer tramo perdió 5 % y el segundo ganó 30 %. En Tokio, comprar EURUSD y GBPUSD perdió en el tramo antiguo. Priorizar una sola prueba del yen con el reloj y el pago observados. Revisar la hipótesis de Londres con calendario local antes de atribuirle ventaja propia. No sumar ambos pares como ensayos independientes.
