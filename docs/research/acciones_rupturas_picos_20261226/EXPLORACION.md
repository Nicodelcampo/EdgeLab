# Rupturas en acciones: los picos no aguantaron; los balances sí

Estado: EXPLORACION, sólo días DESC, 2026-12-27. Lista cerrada en `IDEAS.md`: 330 variantes medidas a tiempo y un minuto tarde en 57 meses, 11 combinaciones congeladas en `LECTURA.md`, una lectura en 34 meses reservados y otra en 72 meses restantes.
Frecuencia: 37 operaciones por mes con balance (54 desde 2017); la base hace 280.
Lectura en dos preguntas: ¿gana neto? Con balance recién presentado, +19,3 pb por día operado (t 3,5) en los tres grupos juntos; la base, +3,2 (t 1,8). ¿De dónde sale? De la noticia: sin ella la ruptura apenas paga el costo.

Base: ruptura de la vela de los primeros 5 minutos, a favor, en las 20 acciones con más volumen relativo; stop de 1 ATR; plana al cierre. Costo medio 7,6 pb (medio spread estimado en cada punta, comisión y deslizamiento). El motor repite la regla publicada (correlación diaria 0,991) y no cambia si se alteran los precios posteriores a la entrada.

## 1. La prueba
Neto en pb por día operado.

| | Elegir (57 meses) | Reservados (34) | Tercer grupo (72) |
|---|---|---|---|
| Base | +4,9 (t 1,8) | +11,8 (t 3,3) | −2,3 (t −0,8) |
| **Principal 1:** 2 de 4 condiciones, sin comprar las más fuertes, stop que sigue picos | +29,0 (t 5,8) | **+12,6 (t 1,7): no pasa** | — |
| **Principal 2:** sin historia hacia el stop y sin comprar las más fuertes | +23,1 (t 4,1) | +20,6 (t 2,4) | **−9,4 (t −1,5): no pasa** |
| Sin historia hacia el stop, sola | +18,2 (t 2,9) | +27,1 (t 3,5) | −10,8 (t −1,8) |
| Sin comprar las más fuertes, sola | +10,0 (t 3,6) | +13,5 (t 3,6) | −1,3 (t −0,5) |
| **Con balance** (secundaria) | +21,1 (t 2,7) | +22,2 (t 2,0) | +15,2 (t 1,4) |

## 2. Lo que queda: ruptura con balance
Balance presentado entre el cierre de ayer y las 09:30 (8-K 2.02, hora de la SEC).

| | Ops | Bruto | Neto | t | 1 min tarde | Sin 10 mejores días |
|---|---|---|---|---|---|---|
| **Todo** | 5.614 | +25,7 | **+19,3** | 3,5 | +7,4 (t 1,3) | +12,7 |
| Hasta 2010-06 | 701 | +20,2 | +12,9 | 0,9 | +1,4 | −9,9 |
| 2010-07 a 2016 | 1.405 | +28,4 | +22,3 | 2,6 | +9,4 | +7,2 |
| 2017 en adelante | 3.508 | +26,4 | +20,1 | 2,5 | +8,6 | +8,9 |
| Comprar / vender | 3.171 / 2.443 | +16,8 / +28,2 | +10,3 / +22,0 | 1,4 / 2,8 | −0,9 / +11,4 | |

- **A favor:** el motivo es conocido (el precio tarda en digerir el balance), las tres épocas dan parecido y con 15 pb de costo quedaría +10,7.
- **En contra:** era secundaria y nunca se leyó como principal; un minuto de demora se lleva más de la mitad; la lista de balances sólo tiene empresas que siguen cotizando hoy, lo que favorece a las compras. Las ventas, que ese sesgo perjudica, son las que más ganan.

## 3. Los picos en acciones
- **La idea de Nico, con reparto forzado, separó en 91 meses y se dio vuelta en los otros 72.** Medida como «historia de precio entre la entrada y el stop»: hasta 2010-06 −16,5, de 2010 a 2016 +9,0, desde 2017 +25,5 (t 3,7; un minuto tarde +16,6, t 2,4). Desde 2017 el tercer grupo da sólo +2,5. Queda en seguimiento, no como regla.
- Contar giros locales (*k* 2, 4, 8) separa menos que contar cuántas velas pasaron por la zona.
- **Salidas:** cobrar en el pico previo no cambia nada (+4,9 contra +4,9). El stop que sigue los picos suma 1 a 2 pb al elegir y resta 1 a 3 en los reservados. Cobrar en estirones de 0,3 ATR recorta la ganancia a la mitad.

## 4. Qué ruptura
- **Sólo paga la vela de 5 minutos, a favor de esa vela y al tocar.** Esperar el cierre de 1 o 5 minutos, pedir volumen o esperar la segunda ruptura: todas peores.
- **Los niveles «importantes» son peores.** Ayer −9,7; 5 días −5,0; 20 días −15,9; previo a la apertura −1,5.
- Rangos de 15 y 30 minutos: −4,2 y −3,0.

## 5. Otros filtros
- **Fuertes y débiles:** comprar la más fuerte de 5 días pierde (−22,7 al elegir). Evitarlas ayuda en los dos primeros grupos, pero no alcanza en el tercero.
- Salto de apertura en contra, volumen previo a la apertura: ganaban al elegir y no se repiten en el tercero.
- Tamaño, sector, dirección de SPY, precio, rango de ayer: sin orden claro.

## 6. El costo
Más líquidas no lo resuelve: el tercio de menor costo gana +4,8 y el de mayor +8,0. Entrar con límite en el retroceso ya se había medido y pierde. Lo que baja el peso del costo es operar sólo cuando el recorrido es mayor, como con balance.

## Qué sigue
La ruptura con balance merece ser principal en REP, con la regla de acá sin tocar. Abrirlo lo decide Nico.

Archivos: `bajar.py`, `motor.py`, `medir.py`, `congelar.py`, `diferencia.py`, `junto.py`, `fundamentales.py`; tablas `ELEGIR.csv`, `ELECCION_CONGELADO.csv`, `RESERVA_CONGELADO.csv`, `TERCERO_CONGELADO.csv`, `JUNTO.csv`.
