# T y ORB_NQ: más tamaño acompañadas no mejora (2026-12-29)

Estado: EXPLORACION, sólo DESC. Plan previo: [IDEAS.md](IDEAS.md). Números: `REPARTO.csv` y `CUENTA.csv`.
Frecuencia: la misma de T y ORB_NQ; ninguna operación se saltea salvo en 1:0.
Lectura en dos preguntas: ¿gana? En DESC sí; con la ventaja que quedó en REP y HOLDOUT, no. ¿De dónde? La mejora de DESC sale de que las solas perdían ahí, y afuera las solas ganan.

**Variantes miradas:** 5 repartos en 2 escenarios. Todo al mismo desvío diario, sin volver a leer REP ni HOLDOUT: se usan las medias ya publicadas (0,0398 y 0,0204).

| Reparto (acompañada : sola) | Sharpe en DESC | p contra azar | Sharpe con lo que quedó afuera | Diferencia con 1:1 |
|---|---:|---:|---:|---:|
| 1 : 1 | 1,52 | | 1,68 | |
| 1,25 : 0,75 | 1,66 | < 0,001 | 1,66 | −0,02 |
| 1,5 : 0,5 | 1,73 | < 0,001 | 1,60 | −0,08 |
| 2 : 0,5 | 1,74 | < 0,001 | 1,58 | −0,10 |
| 1 : 0 | 1,76 | < 0,001 | 1,48 | −0,20 |

- **Por qué no alcanza ganar el doble por operación:** las acompañadas suelen venir de a dos el mismo día y para el mismo lado, así que también suman más riesgo. Las solas aportan cerca de un quinto de la ganancia y un quinto del riesgo: ya están bien pesadas.
- **En la cuenta** (Lucid Flex 50K, 12 meses, con lo que quedó afuera): 1:1 deja 3.922 USD y pierde 14 %; los otros repartos dejan entre 3.575 y 3.759 y pierden 13 a 14 %. No es un pronóstico: es para comparar repartos.
- **Error mío, corregido:** la primera tabla de la cuenta usaba «queda 0 %» queriendo decir «sin descuento», y daba 88 % de cuentas perdidas. Ahora `en_cuenta.lo_que_queda` rechaza el cero, con prueba.

**Cierre:** T y ORB_NQ van siempre con el mismo tamaño.
