# Momentum con motivo: veinte reglas, tres vueltas y dos pruebas afuera

Exploración, sólo DESC. ATR = rango medio de 20 sesiones. Ideas y criterio, escritos antes de medir, en `IDEAS.md`. **Nada de esto está confirmado.**

**En una línea:** ninguna de las veinte alcanza sola. La **noche atrapada** repitió en siete mercados que no la eligieron, pero **falló en la lectura congelada con datos nuevos** (tercera vuelta): sólo se sostiene desde 2016. Las seis finalistas juntas dan +0,053 ATR por día a costo de hoy (t 3,1, 10 días por mes), pero casi todo lo ganado desde 2020 es de 2025.

## Las doce, una por una
Versión base de la segunda vuelta. «Hoy» usa el costo actual; «vecinas» es la parte de la grilla con neto positivo.

| Regla | Bruto (t) | Neto | Neto hoy | Vecinas | Veredicto |
|---|---|---|---|---|---|
| CIERRE_CONFIRMADO | 0,058 (3,9) | +0,031 | +0,044 | 100 % | la más firme en la historia (p 0,013 contra toda la búsqueda), **pero plana o negativa desde 2020** |
| NOCHE_ATRAPADA_FRESCA | 0,060 (2,2) | +0,022 | +0,046 | 63 % | repitió afuera y después falló en datos nuevos; sólo desde 2016 (ver tercera vuelta) |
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

## Tercera vuelta: la noche atrapada en datos nuevos y ocho reglas más
Predicción y reglas escritas antes en `IDEAS.md`. Ocho formas de lo mismo: alguien queda del lado equivocado en otra franja y tiene que salir.

**Noche atrapada, congelada, en siete series nunca leídas** (Euro Stoxx, Hong Kong y años viejos de CAC, FTSE, Nikkei, Australia y DAX):

| | n | Bruto (t) | Neto (t) |
|---|---|---|---|
| Datos nuevos | 258 | **−0,014 (−0,5)** | −0,029 (−1,1) |
| Todos los mercados, antes de 2016 | 535 | −0,025 (−1,0) | −0,064 (−2,6) |
| Todos, 2016 a 2019 | 384 | +0,074 (2,1) | +0,047 (1,3) |
| Todos, desde 2020 | 665 | +0,084 (3,4) | +0,068 (2,7) |

La predicción no se cumplió. 179 de las 258 operaciones nuevas son anteriores a 2016, cuando tampoco andaba en EE. UU.; las 79 posteriores dan +0,046. Es una regla de esta época, no una ley, y el corte de 2016 se ve después de medir. En estas series falta el precio de apertura de la noche en 2 de cada 10 sesiones o más; ahí se usa la primera vela.

**Las ocho nuevas** (27 vecinas cada una, 81 en SIN_RESPIRO):

| Regla | n | Bruto (t) | Neto | Vecinas netas positivas | Afuera, bruto (t) | Veredicto |
|---|---|---|---|---|---|---|
| CIERRE_ATRAPADO | 594 | 0,023 (0,8) | −0,014 | 26 % | 0,039 (1,9); neto +0,017 | repite el signo, pero todo junto da neto +0,002: no paga |
| ASIA_ATRAPADA | 690 | 0,016 (0,9) | −0,018 | 33 % | 0,065 (2,1); neto +0,053 | **pista débil sólo en divisas** (abajo) |
| DATO_ATRAPADO | 757 | 0,036 (1,4) | −0,007 | 7 % | −0,023 | cerrada |
| DESAPALANCAMIENTO | 448 | 0,001 (0,0) | −0,042 | 11 % | 0,013, menor a su control | cerrada |
| SIN_RESPIRO | 170 | 0,019 (0,8) | −0,017 | 20 % | — | cerrada: su control da más |
| EUROPA_ATRAPADA | 677 | −0,006 (−0,3) | −0,045 | 0 % | — | cerrada |
| SEMANA_ATRAPADA | 1.145 | −0,007 (−0,5) | −0,052 | 0 % | — | cerrada |
| TARDE_ATRAPADA | 162 | −0,009 (−0,2) | −0,046 | 10 % | — | cerrada |

ASIA_ATRAPADA sólo empataba a su control, así que por la regla escrita no le tocaba lectura afuera: se leyó como extra y se cuenta.

**Asia atrapada en divisas** (euro, libra, yen, dólar australiano y franco; sin oro ni plata, que pierden: corte visto después). Asia corre para un lado, Londres cruza la apertura asiática, se sigue hasta las 11:00. Sube con el tamaño del movimiento de Asia: bruto 0,022 → 0,028 → 0,035 → 0,050 → 0,070 → 0,101. Con 0,3 ATR o más: 234 operaciones en 21 años (una por mes), neto +0,041 (t 1,2), positiva en los 5 mercados, y sólo 1 de 300 placebos de fechas la iguala. En contra: 11 de 21 años positivos, sin los 10 mejores días pierde (−0,027), y las grillas de donde nació y de afuera no se parecen (correlación 0,02).

**Controles:** 625 operaciones contra las velas crudas, 0 diferencias; cambiar el futuro no mueve ninguna entrada. Se suman 278 celdas a las 661 anteriores, 28 vecinas releídas afuera en cada una de las dos que pasaron, y 11 variantes al profundizar (5 de demora y stop, 6 de umbral).

## Sigue
1. No buscar más formas de «quedó atrapado»: diez probadas, una dudosa y una que sólo anda desde 2016.
2. Asia atrapada en divisas: medida junto con `YEN_PAGO`, no suma; cerrada (`docs/research/canasta_divisas_20261226/EXPLORACION.md`).
3. CIERRE_CONFIRMADO: entender por qué se apagó en 2020 antes de usarla.
