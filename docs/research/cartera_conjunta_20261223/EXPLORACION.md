# Una sola cartera con todo lo que ya había, y cuánto arriesgar según la cuenta

Estado: EXPLORACION (sólo DESC A5; no confirma nada). Pedido de Nico, 2026-12-23: abarcar mucho a la vez, apoyarse en lo ya hecho, maximizar la rentabilidad y preferir muchas operaciones.

## 1. Fábrica masiva: descartada
Evento × señal × ventana horaria × mercado, 14,1 millones de celdas en el proceso real y otro tanto en cada uno de dos placebos. Lo que se elige en unos años rinde en los años no vistos como el placebo: casi todas las carteras dan Sharpe negativo. La única excepción (elegir hasta 2019 y medir desde 2020, 5 mejores) da +0,80 y es una entre muchas particiones. Más combinaciones no es el camino.

## 2. Todas las reglas vivas en un mismo motor
35 reglas con sus parámetros publicados, 79 mil operaciones, 24 mercados, costo real: 21 propias y 14 módulos de FundedSync (NQ, desde 2018). Unidad: ATR de 20 sesiones. t por día.

| Regla | Neto por op. | t desde 2018 | t desde 2022 |
|---|---|---|---|
| R | +0,198 | 4,7 | 3,6 |
| T | +0,035 | 3,4 | 4,1 |
| Z | +0,083 | 2,9 | 2,5 |
| O | +0,043 | 2,8 | 1,6 |
| Fin de mes en divisas, ida | +0,174 | 2,5 | 1,8 |
| V | +0,016 | 2,2 | 1,2 |
| Crédito contra acciones | +0,089 | 1,9 | 0,3 |
| Inventario de gas | +0,048 | 1,9 | 1,5 |

- No pagan el costo en micros con este motor: banda RQ5 (bruto +0,010 contra 0,033), Franklin, SOM, ruptura de 2 h de la mañana, cierre apalancado. Son justo las de más operaciones.
- «Refugio tras salto del VIX» pierde fuerte (t −4,3); se sacó de la cartera después de verlo.

## 3. Pesos decididos cada año sólo con el pasado (medido 2020–2026)

| Cartera | Sharpe |
|---|---|
| T+R+Z, riesgo fijo | 3,36 |
| Todas con el mismo riesgo | 2,22 |
| Peso por ventaja contraída | 3,51 |
| Peso por ventaja contraída y correlación | 3,73 |
| Sólo reglas propias, contraída | 1,18 (2021 a 2023 en negativo) |
| Placebo, signo al azar (12 corridas) | 0,04 de media, 1,11 la mayor |

- Contraer por cantidad de operaciones funciona: da más peso a lo que tiene más evidencia y gana a repartir parejo.
- La correlación entre las reglas propias y T+R+Z es 0,02. Agregarlas con un cuarto del riesgo sube de 3,36 a 3,55; con la mitad, baja a 3,19.
- La cartera completa usa unas 98 reglas-día por mes.

**No es el Sharpe a esperar.** Los módulos del vendedor fueron diseñados con esta misma historia a la vista, y las reglas propias se conservaron por haber andado en DESC. Los pesos se eligieron hacia adelante, las reglas no. El único dato posterior ya abierto (`F-LUCID-PLAN`, 32 sesiones de T sola) fue negativo. Para planear: Sharpe 1 a 1,5.

## 4. Cuánto arriesgar según la cuenta
Molde general: objetivo 6 %, caída 4 % desde el mayor cierre con tope en el inicio, −2 % por día, un día aporta como mucho 2,4 %, y para cobrar +4 % con 5 días ganadores. Se elige con unas trayectorias y se informa con otras 20 mil. «Neto» descuenta 0,08 cobros por cada prueba.

| Sharpe supuesto | Riesgo | Cobros por año | Pruebas por año | Cobra en 3 meses | En 6 meses | Neto |
|---|---|---|---|---|---|---|
| 0 | por estado | 0,41 | 5,2 | 4 % | 12 % | 0,00 |
| 1 | fijo 1,25 % | 1,81 | 9,1 | 21 % | 47 % | 1,08 |
| 1 | por estado | 2,32 | 11,5 | 29 % | 59 % | 1,40 |
| 1,5 | fijo 1,5 % | 2,83 | 9,9 | 34 % | 63 % | 2,04 |
| 1,5 | por estado | 3,35 | 10,4 | 40 % | 72 % | 2,52 |
| 2 | fijo 1,8 % | 4,20 | 10,8 | 48 % | 78 % | 3,33 |
| 2 | por estado | 4,58 | 9,4 | 52 % | 83 % | 3,83 |

Riesgo = desvío diario de la cartera en % de la cuenta. Con Sharpe 1 a 1,5, según la distancia al piso (menos de 1,5 / 3 / 4,5 / más):
- Prueba: 1,5–1,8 / 2,2 / 2,2 / 1,0. Fuerte al principio, suave cerca del objetivo.
- Fondeada: 0,6–0,8 / 1,25–1,5 / 1,0 / 0,6–0,8. Menos riesgo que en la prueba.
- La mejora es de 23 a 30 % sobre el mejor tamaño fijo con Sharpe 1 a 1,5. Sin ventaja (Sharpe 0) no hay ganancia: el tamaño acelera un edge, no lo crea.
- El precio es perder muchas pruebas: unas 10 por año.
- Supuestos: el corte de −2 % se ejecuta exacto, el peor momento del día se aproxima desde el cierre, cuentas recompradas en el acto. Un primer intento con programación dinámica rendía menos que el tamaño fijo por error de la grilla y se descartó.

## 5. Recursos consultados
- **TimesFM** (Google; pesos de la 3.0 sólo para uso no comercial, hasta la 2.5 Apache 2.0). Un estudio pre-registrado justo sobre NQ y ES (Upadhyay, arXiv 2611.12141; leído sólo el resumen) probó TimesFM 2.5 y otros cuatro a 5–120 minutos: 0 de 160 celdas le ganan a «no cambia». En volatilidad un modelo le gana a HAR, pero no a una media exponencial. No se instala. No se midió acá.
- **ABIDES** (JPMorgan, `abides-jpmc-public`): bolsa simulada con agentes estilizados. Una ventaja encontrada ahí describe a los agentes, no al mercado, así que no sirve para buscar edges. Serviría para estudiar ejecución y cola de órdenes límite, que exige calibrar con L2; L2 está en pausa. No se midió acá.

## Qué sigue
1. Pesos congelados hoy en `PESOS_CONGELADOS.json`; falta armar el seguimiento en papel, que es el dato limpio pendiente.
2. Bajar el costo de las reglas con muchas operaciones y bruto positivo (SOM, Franklin, ruptura de mañana): entradas límite y minis en vez de micros.

Reproducir: `equipo/patas.py 0`, `equipo/patas.py 1`, `ver.py`, `cartera.py`, `placebo_cartera.py`, `politica.py`; usan el motor de `../cien_ideas_20261222/`.
