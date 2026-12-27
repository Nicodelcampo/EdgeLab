# Filtros y factores para mejorar «trabado con amplitud» (escrito antes de medir)

Pedido de Nico, 2026-12-27: «Primero probá filtros u otros factores que podrían mejorarla. Revisá a fondo el repo». Sólo DESC. La regla base no se toca (`picos_mecanismo_20261227`): trabado 25 %, movimiento 50 %, amplitud 33 %, stop 0,5 ATR, 00:00 a 08:00, plana 16:30.

## Qué dice el repo antes de empezar (797 factores leídos por título y efecto; los afines, enteros)
- **Los filtros casi no se sostienen:** de 360 buenos en una mitad, queda el 24 % en la otra (`filtros_indicadores_20261226`). Gamma e índice débil mejoraban en DESC y en REP y HOLDOUT dieron al revés.
- **Los que más aguantaron:** posición contra el rango de ayer, ayer de ida y vuelta, volumen relativo, volatilidad propia (abarata, no crea), momentum fresco (ayer no fue para ese lado), última hora a favor.

## Factores, con el signo que se espera
| Grupo | Factor (signo esperado: + ayuda cuanto más alto) |
|---|---|
| La noche | volumen contra su normal (+), eficiencia del camino (+), retroceso desde su extremo (−), última hora a favor (+), 3 horas a favor (+), hueco de apertura a favor (−) |
| Ayer | fue para el otro lado: movimiento a favor (−), cruces de su media de 15 minutos (+), rango (−), cierre a favor dentro de su rango (−), última media hora a favor (−) |
| Lugar | precio más allá del medio de ayer (+), fuera del rango de ayer (+), cerca del extremo de 15 sesiones (+), zona operada (+), picos por delante de dos épocas (+) |
| Fondo | tendencia de 60 sesiones a favor (+), volatilidad propia (+), costo sobre ATR (−), rango de 5 sesiones (−) |
| Otros mercados | van para donde indica su correlación (+), cuánto se mueve éste contra los demás (+), rumbo de la familia (+), cuántos están trabados a la vez (+) |
| Miedo y opciones | VIX (+), VIX contra su media de 10 (+), cambio de VIX (−), VIX de 9 días sobre VIX (+), sesgo de SPY (+), índice débil (+), gamma de SPY (−) |
| Posiciones | especuladores ya cargados para ese lado, informe COT (−) |
| Calendario | dato de EE. UU. de primera línea ese día (+), día de la Fed (−), semana de vencimiento (−), lunes (−), viernes (−), fin de mes (0, se mira) |

## Cómo se decide
1. **Muestra amplia** para tener potencia: trabado 33 %, movimiento 67 %, amplitud 50 % (contiene a la base); se informa también en la base.
2. Cada factor como lugar dentro de su activo. Se mide la pendiente del neto, t sobre la suma diaria, en años impares y pares.
3. **Pasa** si tiene el signo escrito acá y t de 1,65 o más en total, con las dos mitades del mismo signo, y supera al azar de mirar todos: el mismo tablero con los factores corridos en el tiempo dentro de cada activo (400 veces).
4. **Juntarlos:** se eligen en una mitad de los años, se arma un puntaje y se mide en la otra, en los dos sentidos. Es la prueba honesta de si «agregar filtros» mejora.
5. **Diseño, no filtro:** hora de salida, volver a entrar después del stop, esperar un retroceso, y cortar a las 08:20 o 09:30 si va perdiendo.

## Segunda vuelta (escrita después del tablero y antes de medir ésta)
Pasaron 8 factores contra 1,8 del azar. Se juntan por motivo, no por t, con el mismo peso:
- **Sale del rango:** más allá del medio de ayer, fuera del rango de ayer, cerca del extremo de 15 sesiones.
- **Empuje propio:** se mueve más que los demás, eficiencia de la noche, 3 horas a favor.
- **Sin miedo nuevo:** el VIX no subió ayer.
- **Lugar para entrar:** los especuladores no están cargados para ese lado.

**Pruebas**
1. **Afuera, decide:** las mismas cuatro condiciones, sin tocar, en 9 divisas al contado que no eligieron nada (bruto). A favor si con 3 o 4 condiciones le gana a 0 a 2 con t de 1,65 o más.
2. Neto en los 13 futuros según cuántas condiciones se cumplen (corte por la mediana de las operaciones anteriores del activo), en la muestra amplia y en la base. Sacando de a una, para ver si alguna sobra.
3. Azar: mover en el tiempo las cuatro juntas y también mezclar cuáles condiciones se arman (grupos al azar de los 38 factores con el signo que dio cada uno).

**Diseño** (sobre la base): salida 10:00, 11:00, 12:00, 13:30, 15:00 y 16:30; volver a entrar 15, 30 o 60 minutos después del stop; esperar un retroceso de 0,05, 0,1 y 0,15 ATR hasta una hora; cortar a las 08:25 o 09:35 si va perdiendo.
