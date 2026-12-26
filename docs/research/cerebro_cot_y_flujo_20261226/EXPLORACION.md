# Cerebro con posiciones de operadores, y flujo agresivo en diez mercados

Estado: EXPLORACION, sólo DESC. Nada nominado. Peso cero.
Frecuencia: ninguna regla nueva queda para operar.
Lectura en dos preguntas: ¿gana neto? No. ¿De dónde sale lo que parecía ganar? De lo que ya cobran ORB_NQ y RUPTURA_PREVIA.

## Qué se miró
| Prueba | Cuánto | Resultado | Queda |
|---|---|---|---|
| Posiciones de operadores (COT) como estados del cerebro (`cot.py`) | 40 estados, 3 cortes de años | solo COT −0,006 de correlación con años no vistos; sumado a lo actual 0,128 contra 0,130. Como filtro por estrategia 0,014 contra 0,019 del azar | No |
| Compras contra ventas agresivas (`flujo.py`) | 11.145 casillas, 10 mercados, 100 a 118 días DESC | mejor t propio 3,16 contra 3,33 de mediana del azar; de un mercado a otro 4,27 contra 4,19 | Sin señal, con poca potencia |
| Un mercado anticipa a otro (`cruces.py`) | 19.530 casillas, 15 futuros, 20 años | mejor t 3,97 contra 4,17 de mediana del azar; el bruto supera al costo en 3,9 % | No |
| Índices en la apertura de Tokio contra oro, plata y yen (`tokio.py`) | unas 80 variantes | nacía con t 3,5; correr la ventana 5 minutos la deja en −0,003 neto | No |
| Seguir el movimiento propio (`impulso.py`) | 2.790 casillas | bruto medio +0,004 ATR contra 0,044 de costo; lo mejor de unos años pierde en los otros (−0,031 y −0,032) | No |
| NQ a las 10:00, a favor de lo que hizo desde las 18:00, hasta 15:55 (`nq_impulso.py`) | 39 variantes | +0,027 ATR neto (t 1,7); desde 2020 +0,071 (t 2,6); con miedo +0,075 (t 2,2) | No suma |

## La que más se acercó
La regla de NQ es una meseta desde 2020: positiva en las diez horas, los nueve comienzos y los siete umbrales probados. Pero S&P +0,005, Russell −0,017 y Dow −0,053 no acompañan, y es la misma apuesta que ya tenemos: correlación 0,78 con RUPTURA_PREVIA y 0,35 con ORB_NQ. Los días en que ninguna de las dos opera da +0,004 desde 2020 (127 días). Sirve como apoyo de que en NQ la tendencia de la sesión se cobra desde 2020, no como tercera pata.

## Límites
- El flujo agresivo empieza en julio de 2025. Con 35 a 65 operaciones por casilla sólo se vería un efecto muy grande: es «no se ve», no «no existe».
- En COT se usa el informe siete días después de su martes y se excluyen los que salieron tarde (2013, 2018-19, 2023, 2025).
- El desequilibrio se mide por minuto. La absorción por nivel de precio ya se probó aparte (`F-ABSORCION-TICKS-DISPARADORES`).

## Para qué sirve el cerebro hoy
Para ordenar qué probar y para el clima común de los índices (bueno +0,093 bruto, malo +0,037). No genera reglas ni elige días mejor que el azar. Con dos fuentes distintas del miedo ya probadas, no se le suman más estados salvo un dato realmente nuevo (opciones intradía).

## Repetirlo
COT: `https://publicreporting.cftc.gov`, conjuntos `gpe5-46if` (tff.csv) y `72hh-3qpy` (dis.csv). Flujo por minuto: `data/flujo_60s/` y `data/zonas_ticks/`, privados, fuera del repo.
