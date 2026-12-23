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
| Todas con el mismo riesgo | 1,63 |
| Todas, peso por ventaja contraída | 2,76 |
| Todas, ventaja contraída y correlación | 2,96 |
| Todas menos T, R y Z | 1,76 |
| Sólo reglas propias, contraída | 1,18 (2021 a 2023 en negativo) |
| **T+R+Z con un cuarto del riesgo en reglas propias** | **3,55** |
| T+R+Z con la mitad en reglas propias | 3,19 |
| Placebo, signo al azar (12 corridas) | 0,04 de media, 1,31 la mayor |

- Meter todo no mejora a T+R+Z. Pesar por evidencia sí gana a repartir parejo.
- Lo único que suma son las reglas propias como complemento: correlación 0,02 con T+R+Z. La mejora (3,36 a 3,55) es chica y la proporción se eligió mirando.
- Error corregido: la primera versión promediaba las operaciones de cada día y daba 3,73 a la cartera completa. Promediar usa cuántas operaciones habrá en el día, que no se sabe de antemano; a W le daba el peso más alto aunque pierde (t 5,2 promediando, −1,4 sumando). Ahora se suma.

**No es el Sharpe a esperar.** Los módulos del vendedor fueron diseñados con esta misma historia a la vista, y las reglas propias se conservaron por haber andado en DESC. Los pesos se eligieron hacia adelante, las reglas no. El único dato posterior ya abierto (`F-LUCID-PLAN`, 32 sesiones de T sola) fue negativo. Para planear, supongo Sharpe 1 a 1,5; es un criterio mío, no una medición.

## 4. Cuánto arriesgar según la cuenta
Trayectorias de T+R+Z con un cuarto en reglas propias, con la media bajada a cada Sharpe. Molde general: objetivo 6 %, caída 4 % desde el mayor cierre con tope en el inicio, −2 % por día, un día aporta como mucho 2,4 %, y para cobrar +4 % con 5 días ganadores. Se elige con unas trayectorias y se informa con otras 20 mil. «Neto» descuenta 0,08 cobros por cada prueba.

| Sharpe supuesto | Riesgo | Cobros por año | Pruebas por año | Cobra en 3 meses | En 6 meses | Neto |
|---|---|---|---|---|---|---|
| 0 | fijo 0,8 % | 0,65 | 7,0 | 7 % | 20 % | 0,09 |
| 0 | por estado | 0,86 | 9,1 | 10 % | 26 % | 0,13 |
| 1 | fijo 1,25 % | 2,06 | 9,2 | 25 % | 51 % | 1,32 |
| 1 | por estado | 2,66 | 12,3 | 34 % | 64 % | 1,67 |
| 1,5 | fijo 1,5 % | 3,11 | 10,2 | 37 % | 67 % | 2,29 |
| 1,5 | por estado | 3,66 | 11,0 | 44 % | 75 % | 2,78 |
| 2 | fijo 1,5 % | 4,24 | 8,8 | 47 % | 78 % | 3,54 |
| 2 | por estado | 4,90 | 9,5 | 54 % | 85 % | 4,14 |

Riesgo = desvío diario de la cartera en % de la cuenta. Con Sharpe 1 a 1,5, según la distancia al piso (menos de 1,5 / 3 / 4,5 / más):
- Prueba: 1,5–1,8 / 2,2 / 2,2 / 0,8–1,0. Fuerte al principio, suave cerca del objetivo.
- Fondeada: 0,6–0,8 / 1,5 / 1,0 / 0,4. Menos riesgo que en la prueba.
- La mejora es de 21 a 27 % sobre el mejor tamaño fijo con Sharpe 1 a 1,5. Sin ventaja casi no hay ganancia: el tamaño acelera un edge, no lo crea.
- El precio es perder muchas pruebas: 11 a 12 por año.
- Supuestos: el corte de −2 % se ejecuta exacto, el peor momento del día se aproxima desde el cierre, cuentas recompradas en el acto, sin mínimo de contratos. Un primer intento con programación dinámica rendía menos que el tamaño fijo por error de la grilla y se descartó.

## 5. Recursos consultados
- **TimesFM** (Google; pesos de la 3.0 sólo para uso no comercial, hasta la 2.5 Apache 2.0). Un estudio pre-registrado justo sobre NQ y ES (Upadhyay, arXiv 2611.12141; leído sólo el resumen) probó TimesFM 2.5 y otros cuatro a 5–120 minutos: 0 de 160 celdas le ganan a «no cambia». En volatilidad un modelo le gana a HAR, pero no a una media exponencial. No se instala. No se midió acá.
- **ABIDES** (JPMorgan, `abides-jpmc-public`): bolsa simulada con agentes estilizados. Una ventaja encontrada ahí describe a los agentes, no al mercado, así que no sirve para buscar edges. Serviría para estudiar ejecución y cola de órdenes límite, que exige calibrar con L2; L2 está en pausa. No se midió acá.

## Qué sigue
1. T+R+Z con un cuarto en reglas propias: pesos congelados hoy en `PESOS_CONGELADOS.json`; falta armar el seguimiento en papel, que es el dato limpio pendiente.
2. Bajar el costo de las reglas con muchas operaciones y bruto positivo (SOM, Franklin, ruptura de mañana): entradas límite y minis en vez de micros.

Reproducir: `equipo/patas.py 0`, `equipo/patas.py 1`, `ver.py`, `cartera.py`, `placebo_cartera.py`, `politica.py`; usan el motor de `../cien_ideas_20261222/`.
