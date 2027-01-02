# Oro y picos: la ventaja aguanta otras definiciones, y la mejor es el «doble pico»

Estado: EXPLORACION, sólo días DESC, 2026-12-27. Tres vueltas, cada una escrita antes de medir (`IDEAS.md`). Miradas: 22 versiones de pico a 3 distancias más un control, 63 variantes en el oro, 15 futuros por 10 momentos, 21 parejas de versiones, 108 vecinas y 4 metales al contado.
Frecuencia: el doble pico deja 1,3 operaciones por mes en ORO_MADRUGADA; oro y plata con las dos horas, 2,8 días por mes.
Lectura en dos preguntas: ¿gana neto? En el oro sí: +0,189 ATR por operación (168 ops, t 3,9), contra −0,005 en el resto. ¿De dónde sale? De seguir el movimiento de la noche cuando apunta a una zona donde el precio ya giró en dos épocas distintas. El efecto bruto también existe en otros mercados, pero sólo en oro, y algo en plata, paga el costo.

## 1. ¿Es real? El argumento de Nico, probado
- **20 de 22 versiones separan a favor** en ORO_MADRUGADA; el control (los mismos picos, más lejos) no: 6 de 22. El promedio de todas, +0,075 a favor de «hay», tiene p 0,02 contra repartos al azar.
- **Pero no son 22 pruebas.** Se parecen mucho entre sí: equivalen a unas 3 distintas. Cuando una versión se aparta de la original, casi siempre acierta la original.
- **La que más vale es la más distinta:** picos de 6 a 15 sesiones atrás. Se parece poco a la original (0,27) y separa igual (+0,136, t 2,6).
- No sirven los picos sólo de hoy ni los de rol cambiado. Los zigzag grandes, apenas.

## 2. El doble pico
Picos de las 5 sesiones previas **y** picos de 6 a 15 atrás, los dos a menos de 0,25 ATR por delante:

| ORO_MADRUGADA | Ops | Neto | t |
|---|---|---|---|
| **Los dos** | 168 | **+0,189** | 3,9 |
| Sólo recientes | 97 | +0,005 | 0,1 |
| Sólo viejos | 97 | +0,013 | 0,2 |
| Ninguno | 168 | −0,021 | −0,5 |

- Años impares +0,192 y pares +0,185; hasta 2015 +0,181 y desde 2016 +0,192; 18 de 19 años a favor; compras +0,131 y ventas +0,247.
- Cinco minutos tarde, +0,187. Sin las 10 mejores, +0,092. Con el corte calculado sólo con operaciones anteriores, +0,179 (t 3,7).
- **Azar:** p 0,003 contra la mejor de las 21 parejas posibles.
- **Meseta:** 108 de 108 vecinas ganan más que el resto y con t mayor a 2 (de +0,129 a +0,223). Son las mismas 530 operaciones repartidas de otra forma, no 108 pruebas.

## 3. ¿Funciona sólo en el oro?
**El efecto no; la ganancia neta, casi.** Corrige lo que dice `picos_por_que_20261227`, que miraba otras horas y una sola versión.

| Siguiendo la noche, con doble pico | Ops | Diferencia con el resto | Neto |
|---|---|---|---|
| Oro, desde Shanghái | 168 | +0,192 (t 3,4) | +0,189 (t 3,9) |
| Oro, desde las 03:00 | 183 | +0,148 (t 2,6) | +0,156 (t 3,2) |
| **Plata, desde las 03:00** | 173 | +0,109 (t 2,1) | **+0,105 (t 2,4)** |
| Plata, desde Shanghái | 164 | −0,006 | +0,028 (t 0,7) |
| **Los 14 sin oro, las dos horas (decidía)** | 3.429 | **+0,049 (t 2,5): se cumple** | +0,007 (t 0,4): no paga |

- Fuera de la noche el filtro no ayuda al oro.
- **Platino y paladio al contado:** la diferencia va a favor en los cuatro casos, sin alcanzar (t 1,6 y 0,7), y el neto es negativo. Oro y plata 2005–2008 tienen 24 operaciones: no dicen nada.

## 4. Variantes distintas
| Pata | Neto | Correlación con ORO_MADRUGADA |
|---|---|---|
| Oro desde las 03:00, doble pico | +0,156 (t 3,2) | 0,44: es casi la misma |
| **Plata desde las 03:00, doble pico** | +0,105 (t 2,4) | **0,22** |
| Oro, entrar al cruzar el pico | +0,080 (t 2,2) | 0,69: la misma, y peor |
| Oro, los otros ocho momentos, a favor o en contra | el mejor, +0,018 (t 0,6) | — |

- **La única pata distinta es la plata.** Años impares +0,120 y pares +0,096 (t 1,7 en cada mitad). Se destacó entre 14 mercados y dos horas, y los días en que el oro no opera da sólo +0,053 (116 ops, t 1,0).
- **Oro (Shanghái, y si no, 03:00) más plata a las 03:00:** 358 días, +0,128 (t 3,9), 17 de 19 años a favor.
- Cruzar picos de madrugada sin mirar a Asia pierde a favor y en contra (−0,032 y −0,043).

## En contra
- La versión original del filtro se había elegido con estos mismos datos; las pruebas al azar descuentan las parejas, no toda la historia de la regla.
- Son pocas operaciones. REP y HOLDOUT de ORO_MADRUGADA sin filtro ya se leyeron en la canasta de 15.

## Controles
El doble pico del oro se rehízo con otro código: mismas 168 operaciones, mismo bruto y mismos puntajes. Arruinar los precios posteriores a la entrada no cambia ningún puntaje. La tabla reproduce la regla publicada (530 operaciones, +0,056).

## Qué sigue
Una lectura única en REP de oro más plata con doble pico, regla sin tocar: ahí nunca se miró el filtro. Abrirlo lo decide Nico.

Archivos: `versiones.py`, `prueba.py`, `variantes.py`, `doble.py`, `meseta.py`, `resumen.py`, `verificar.py`; tablas `VERSIONES.csv`, `MERCADOS.csv`, `VARIANTES.csv`, `NOCHE.csv`, `DOBLE.csv`, `ORO_DOBLE.csv`, `MESETA.csv`, `AFUERA.csv`.
