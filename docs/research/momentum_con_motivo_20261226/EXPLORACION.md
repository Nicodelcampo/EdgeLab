# Momentum con motivo: doce reglas, dos vueltas y una prueba afuera

Exploración, sólo DESC. ATR = rango medio de 20 sesiones. Ideas y criterio, escritos antes de medir, en `IDEAS.md`. **Nada de esto está confirmado.**

**En una línea:** ninguna de las doce alcanza sola. Una, la **noche atrapada**, repitió en mercados que no la eligieron. Las seis finalistas juntas dan +0,053 ATR por día a costo de hoy (t 3,1, 10 días por mes), pero casi todo lo ganado desde 2020 es de 2025.

## Las doce, una por una
Versión base de la segunda vuelta. «Hoy» usa el costo actual; «vecinas» es la parte de la grilla con neto positivo.

| Regla | Bruto (t) | Neto | Neto hoy | Vecinas | Veredicto |
|---|---|---|---|---|---|
| CIERRE_CONFIRMADO | 0,058 (3,9) | +0,031 | +0,044 | 100 % | la más firme en la historia (p 0,013 contra toda la búsqueda), **pero plana o negativa desde 2020** |
| NOCHE_ATRAPADA_FRESCA | 0,060 (2,2) | +0,022 | +0,046 | 63 % | **la única que repite afuera**; la mejor pista |
| ACUERDO_FRESCO | 0,078 (3,0) | +0,040 | +0,064 | 96 % | meseta, pero en EMD da 0,008: pista débil |
| SQUEEZE_FRESCO | 0,072 (3,1) | +0,028 | +0,039 | 56 % | pista; p 0,14 |
| STOPS_VARIOS_DIAS (swing) | 0,148 (2,5) | +0,101 | +0,113 | 92 % | **no repite afuera** (−0,034) |
| STOPS_FRESCOS | 0,059 (2,5) | +0,012 | +0,025 | 56 % | no repite afuera (0,018; t 0,5) |
| IMAN_DE_STOPS | 0,048 (2,5) | +0,005 | +0,019 | 44 % | no alcanza (afuera 0,027; t 1,0) |
| COBERTURA_FRESCA, ENVOLVENTE, ATRAPADA_MATERIAS | menor al costo | — | — | — | cerradas |
| REBOTE_FALLIDO | −0,051 (−3,0) | — | — | — | al revés: es la compra de la caída, ya conocida |
| RUPTURA_FRESCA | — | — | — | — | el filtro no mejora ORB_NQ (0,131 contra 0,205) ni RUPTURA_PREVIA (0,243 contra 0,727) |

De la primera vuelta quedaron muertas CONTROL_VOL, GIRO_TENDENCIA, RETROCESO_VWAP, MARGEN y MARGEN_JAPON; POST_VENCIMIENTO dio al revés.

## Qué se aprendió
- **Seguir el movimiento porque sí no paga:** +0,003 ATR en 86.391 casos. El motivo es lo que aporta, y lo que aporta cada uno se parece entre años pares e impares (correlación 0,62).
- **Paga cuando es fresco:** stops por delante, cerca del extremo del día y ayer en contra. Si ayer ya fue para ese lado, 5 de 6 reglas pierden. No es una ley general: en ORB y RUPTURA_PREVIA no sirve.
- La mayor parte del recorrido llega en la primera hora.

## La noche atrapada
La noche corrió fuerte para un lado, y en la sesión el precio cruza la apertura de la noche: los que entraron de noche quedan perdiendo y salen. Se sigue ese cruce hasta el cierre, stop 0,5 ATR.

| | n | Bruto (t) | Neto | Desde 2020 |
|---|---|---|---|---|
| EE. UU. (la eligió) | 660 | 0,060 (2,2) | +0,022 | +0,106 (t 2,2) |
| Afuera: DAX, CAC, FTSE, Suiza, Australia, Nikkei y EMD | 666 | **0,053 (2,7)** | +0,032 | +0,051 (t 2,1) |
| Control afuera: igual, pero ayer ya fue para ese lado | 385 | −0,027 | | |
| Placebo de fechas, los dos grupos | | −0,003 (máximo 0,036 en 60) | | |

- **Sube con el tamaño de la noche** en los dos grupos: 0,026 → 0,066 → 0,090 → 0,127 en EE. UU. y 0,027 → 0,047 → 0,054 → 0,054 afuera, con 0,2, 0,3, 0,4 y 0,5 ATR. Las 64 vecinas dan bruto positivo en los dos (correlación entre grillas 0,78).
- **Lo mejor es el cruce en los primeros 15 minutos** (+0,082 neto, 387 ops). Visto después: pista.
- **En contra:** neto total +0,027 con t 1,5. Sin los 10 mejores días queda en −0,005. 13 de 21 años positivos. Entrar 15 minutos tarde le saca un tercio. EMD se mueve con los índices que la eligieron, así que no es prueba independiente; DAX −0,005.

## Las seis juntas, sin elegir (`canasta.py`)
Mismo riesgo por regla. 1.446 días, 10 por mes.

| | Por día | t | Años positivos | Peor caída |
|---|---|---|---|---|
| Costo de cada época | +0,026 | 1,5 | 14/21 | 21,9 |
| Costo de hoy | +0,053 | 3,1 | 14/21 | 14,3 |
| Desde 2020, costo de cada época | +0,064 | 2,2 | 5/7 | 7,6 |

- 2025 aporta 21,5 de los 30,8 ATR ganados desde 2020; 2022, 2023 y 2024 suman 0,5.
- Contra lo que ya tenemos la correlación diaria es 0,19 o menos.
- **REP todavía no conviene:** con unos 419 días la chance de verla es 50 % si la ventaja es la medida y 21 % si es la mitad. Las seis salieron de la misma búsqueda, así que la mitad es lo más realista.

## Controles
- 1.080 operaciones contra las velas crudas: 0 diferencias. Cambiar el futuro no mueve ninguna entrada.
- **583 celdas en la búsqueda, y 78 más al profundizar la noche atrapada (64 vecinas y 14 de stop, salida y demora).** Por azar, el mejor t de 583 celdas es 2,66 de mediana y 3,44 en el 5 % más alto: sólo CIERRE_CONFIRMADO lo pasa.
- **Error propio corregido:** el archivo del DAX está en UTC y lo leí como Nueva York + 7. La primera lectura afuera daba 0,062 (t 3,0); corregida, 0,053 (t 2,7). El mismo error estaba en `futuros_flujos_hora_fija_20261225/R2_base.py`, corregido y vuelto a medir ahí.

## Sigue
1. Noche atrapada como familia: noche de 0,4 ATR o más y cruce temprano, en datos nuevos. Hace falta más muestra, no más grilla.
2. CIERRE_CONFIRMADO: entender por qué se apagó en 2020 antes de usarla.
