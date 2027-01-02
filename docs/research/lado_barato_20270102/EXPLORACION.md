# El lado barato: fondos municipales cerrados, primera pista fuera del Nasdaq

Estado: PISTA (municipales) y PISTA SIN EJECUCIÓN PROBADA (ADR); las otras tres no pasan. Sólo DESC; REP y HOLDOUT sin medir. Reglas y réplica escritas y subidas antes (`IDEAS.md`).

Frecuencia: municipales, 1.992 operaciones en 150 meses DESC (13 por mes), 27 ruedas cada una. ADR, unas 30 por mes DESC, de una rueda.
Lectura en dos preguntas: Pregunta 1, municipales ganan neto (+1,03 % por operación, t 4,5) y como cartera dan 7,6 % anual con Sharpe 1,28 ya pagados costo y alquiler. Pregunta 2, sale de la vuelta al grupo: las mismas posiciones corridas en el tiempo no la igualan ninguna de 200 veces.

**Cuánto se miró:** unas 68 variantes entre la primera medición (27), la réplica (15), la cartera (20) y el costo real (6 nuevas).

## 1. Las cinco ideas
| Idea, regla principal | Operaciones | Bruto % | Costo % | Neto % | t | Queda |
|---|---:|---:|---:|---:|---:|---|
| 1. ADR que se apartó de Buenos Aires, mismo cierre | 2.280 | +0,46 | 0,20 | +0,26 | 3,95 | se replica |
| 2. Fondos cerrados a 2 desvíos | 790 | +0,78 | 0,20 | +0,58 | 2,5 | sólo municipales |
| 3. Local 4 % atrasada, desde la apertura | 135 | +0,54 | 1,40 | −0,86 | — | no |
| 4. Dólar de cada bono | 452 | +0,33 | 0,72 | −0,39 | −3,0 | no |
| 5. Argentina sobre su promedio de 100 ruedas | — | — | 0,20 | +2,8 anual | 0,45 | no; Brasil −0,2 |

## 2. Réplica sin tocar un número
- **Fondos no vistos (239):** juntos no pasan (neto +0,09 %, t 0,3). Por grupo: municipales +1,13 (t 2,8), renta fija +0,17 (t 0,5), acciones −0,76 (t −0,9). Tiene explicación: los municipales son casi iguales entre sí; en acciones hay fondos de India, energía o salud, y estar lejos del promedio no es estar barato. Pero **el corte por grupo se miró después**.
- Por eso se lo repitió en los 19 municipales de la primera lista: +0,93 % (t 5,0) comprando y vendiendo. A favor en los tres tramos de los dos conjuntos.
- **ADR, 2005-2015, años no vistos:** 3.171 operaciones, neto +0,34 % (t 5,4). Cuando el ADR se mueve 2 % y la acción local **acompaña**, no vuelve nada (+0,00 %); cuando no acompaña, vuelve +0,84 %. El dato que sirve es el de Buenos Aires.

## 3. Municipales como cartera (80 fondos, 33 ya no existen)
Regla: relación de cada fondo con el promedio de los municipales; a 2 desvíos de su media de 252 ruedas se compra el barato y se vende el caro; se sale a 0,5 o a las 60 ruedas; se opera una rueda después.

| Versión | Anual % | Sharpe | Peor mes % | Años a favor |
|---|---:|---:|---:|---:|
| Comprados contra vendidos, costo 0,2 % y alquiler 3 % | +7,6 | 1,28 | −4,0 | 16 de 22 |
| Lo mismo, costo 0,4 % y alquiler 6 % | +2,4 | 0,44 | −4,7 | 10 de 22 |
| Sólo comprar los baratos | +5,0 | 0,47 | −17,4 | 13 de 19 |
| El promedio de los municipales, misma plata | −0,3 | −0,03 | −16,5 | 11 de 19 |

- Las nueve vecinas (126, 252 y 504 ruedas; 1,5 a 2,5 desvíos) ganan, con t de 3,3 a 7,6. Son casi la misma apuesta: no suman prueba.
- Esperando dos ruedas +0,76 % (t 4,7); cinco, +0,43 (t 2,7). No es rebote de un cierre.
- **En contra:** depende del costo (al doble queda 2,4 % anual); gana sobre todo con miedo en bonos (2008, 2010-13, 2020, 2022) y desde 2023 casi nada (−0,8; +2,3; −1,7; +2,6); cubrir sólo con MUB no sirve (Sharpe 0,23), hace falta vender los fondos caros y no está comprobado que se consigan ni a qué alquiler; en los otros grupos la regla no funciona.

## 4. ADR: real, pero falta saber si se puede cobrar
- Ganó neto en 19 de 22 años con costo 0,2 % (Sharpe 2,3), pero **usa el mismo cierre que avisa**. Esperando una rueda es cero; entrando en la apertura siguiente queda +0,12 % (2005-2015) y −0,26 (2016-17).
- Sólo serviría con orden al cierre de Nueva York, calculando con la acción local minutos antes. Parte de lo ganado es ruido del propio cierre, que esa orden cobraría sólo si el precio límite se cumple.
- Se está apagando: bruto 0,72 % (2020), 0,26 (2023), 0,14 (2024), 0,10 (2025).

## 5. El costo verdadero de los municipales
**Alquiler** (Interactive Brokers, 47 fondos vivos, fines de diciembre de 2026; `ALQUILER.json`, se rehace con `costo_real.py`): mediana 3,5 %, promedio 7 %. Seis cobran más de 15 % (MHF 64, NIM 30, VPV 29, IQI 21). Con 3 % o menos y 50.000 acciones disponibles hay **19**. Los que la regla manda vender no son más caros de alquilar que el resto (3,4 contra 3,5 %). La tasa salta: NMZ pasó de 15 a 0,25 y a 14 % en tres días.
**Puntas:** no las conseguí; el mercado estaba cerrado. Cuenta de piso: en un fondo de 10 USD, un centavo de punta es 0,1 % por vuelta y la comisión de 0,005 USD por acción, otro 0,1 %. El 0,2 % supuesto vale sólo para los muy operados; con tres o cuatro centavos se va a 0,4 o 0,5.

| Versión (escrita antes) | Anual %, costo 0,2 | Sharpe | Anual %, costo 0,4 | Sharpe | Plata por lado |
|---|---:|---:|---:|---:|---:|
| A. Alquiler parejo 3 % | 7,6 | 1,28 | 4,2 | 0,75 | 60 % |
| B. Cada fondo con su tasa | 5,0 | 0,86 | 1,6 | 0,29 | 60 % |
| **C. Vender sólo los 19 prestables (principal)** | **3,4** | **1,01** | **1,7** | **0,54 (t 1,9)** | 28 % |
| D. C con fondos de 1 millón por día | 2,1 | 1,32 | 1,0 | 0,66 | 18 % |

- **Pasa la vara escrita** (Sharpe 0,8 y, al doble de costo, t 1,5), pero la ganancia es chica: 3,4 % anual, y salvo 2020 y 2022 desde 2014 ronda 0,3 % por año. Es una regla de momentos de miedo en bonos.
- **Una lectura resuelve poco:** REP y HOLDOUT suman 105 meses. Si conserva todo, hay 91 % de chance de verlo; si conserva la mitad, 44 %; si 30 %, 23 %.
- **Límite:** la tasa de hoy aplicada a veinte años atrás, y los prestables elegidos con datos de hoy. Dice si hoy se puede operar; no prueba la ventaja. Los fondos que ya no existen no se pueden vender en C.

## Límites
Costos puestos a mano: la fuente no tenía puntas (mercado cerrado). Alquiler supuesto en las secciones 3 y 4, real en la 5. El anual es sobre días DESC llevados a un año, con 60 % de la plata puesta de cada lado en promedio. Algunos fondos repartieron ganancias extraordinarias que la fuente puede no haber ajustado.

Datos: copia privada de Kaggle `edgelab-cierres-diarios-ar-eeuu-20270102`; las cifras de la réplica y de la cartera salen de ella. Una serie (HYB) llegó vacía de la fuente y se descarta. Programas: `medir.py`, `bajar_fondos.py`, `replica.py`, `municipales.py`. Cifras: `MEDIDA.json`.

Aporte al referente: comprar el municipal cerrado barato contra el caro es la primera pista fuera del Nasdaq con réplica en fondos no vistos; con el alquiler real queda en 3,4 % anual y Sharpe 1,01.
