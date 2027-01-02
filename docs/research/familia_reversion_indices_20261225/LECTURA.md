# Lectura previa: una sola regla con las compras de índices tras caída

Estado: EXPLORACION, sólo días DESC. Escrito el 2026-12-25 ANTES de medir la regla compuesta.

## Qué se junta
Seis reglas ya publicadas, sin tocar umbrales. Cada una vale **un voto** (sí o no) al cierre de la víspera:

| Voto | Condición de ayer |
|---|---|
| IBS | IBS de 09:30 a 15:55 menor que 0,10 |
| PANICO | 3 o más motivos de caída (de 10) y 2 o más de miedo (de 4) |
| VIX | 2 o más motivos de caída y VIX sobre 1,2 veces su media de 10 |
| CIERRE | de 15:25–15:35 a 15:45–15:55 cayó más de 0,14 ATR (DEVUELVE, sólo compras) |
| NOCHE | de 18:05 a 09:30 subió más de 0,3 ATR y de 09:30 a 15:55 cayó más de 0,3 |
| ID08 | VIX9D/VIX volvió a menos de 1 tras superar 1,10; sesiones 1 a 3 |

REVERSION-DE-DIA no vota: es «CIERRE más sobreventa», o sea dos votos juntos; se informa como referencia.

## Regla compuesta: 12 variantes, ninguna más
3 formas × 2 niveles × 2 horarios.
- **Forma:** (A) 1 voto o más, tamaño fijo; (B) 2 votos o más, tamaño fijo; (C) 1 voto o más, tamaño = votos/3 con tope 1.
- **Nivel:** «propia» (cada índice con sus votos) o «común» (cada voto vale si lo tiene al menos la mitad de los índices, y se compran todos).
- **Horario:** sesión, 18:05 a 15:55; día, 09:31 a 15:55. Una entrada y una salida, sin stop ni objetivo.

Mercados NQ, ES, YM y RTY; la serie del día es el promedio de los índices disponibles, en ATR de 20 sesiones por tramo.
**Se elige** una por horario en años impares, por Sharpe mensual neto. **Se prueba** en pares, una vez.
Los años pares no están limpios: cada pieza se eligió con todo DESC. Sólo es limpia la elección de cómo juntarlas.

## Costos
`edgelab/costos.py`, contrato micro, más medio exceso de spread medido a las 18:05 (`costo_1805_indices_20261221`). MNQ y MES no tienen medición a esa hora: se usa el exceso en ticks del mini.

## Contra qué se compara
1. Comprar siempre en el mismo horario. 2. Placebo: los mismos pesos en días al azar del mismo año, y el mejor de las 12 al azar. 3. La mejor pieza sola.
**«Juntar agrega» si** en pares la compuesta supera el Sharpe de la mejor pieza (elegida también en impares) y el intervalo de la diferencia no es claramente negativo.

## Datos ajenos, regla ya elegida
ETF SPY, QQQ, DIA, IWM y MDY hasta 2005 y ETF de países (diario, sin CIERRE ni ID08 y con sólo dos motivos de miedo); DAX, CAC, SMI, FTSE, Nikkei y ASX en M1, sólo de día.

## Decisiones de datos
VIX y afines: sólo fechas DESC; la media de 10 no cruza huecos (mínimo 5 datos). El percentil de 252 del VVIX sí cruza. Cierre previo y rango medio nunca cruzan hueco ni cambio de contrato.

**Agregado antes de medir la compuesta, tras el control de datos:** el rango medio pide 10 sesiones previas del tramo (lo normal del SDK), no 15. Con 15 se perdía casi la mitad de los días, porque muchos tramos duran un mes. Las piezas sueltas se vieron con los dos valores.
