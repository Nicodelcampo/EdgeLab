# Balances sin ruptura: dos reglas nuevas se repiten, con una lectura cada una

Estado: EXPLORACION, sólo días DESC, 2026-12-27. Lista cerrada en `IDEAS.md`: 120 variantes y 135 cortes medidos en 57 meses; cinco reglas congeladas en `LECTURA.md`, una lectura en los otros 106 meses.
Frecuencia: 18 operaciones por mes la del salto, 37 la de la vela y 41 las dos juntas, en 11 días del mes.
Lectura en dos preguntas: ¿gana neto? Sí en los meses que no eligieron: +26,2 pb por día operado (t 2,5) la del salto y +18,9 (t 2,1) la de la vela; ninguna llega al 2,6 que pide haber leído cinco. ¿De dónde sale? Del balance: las mismas reglas en acciones sin balance pierden (−17,2 y −6,6).

Acciones con balance presentado entre las 09:30 de ayer y las 09:30 de hoy, entre las 40 con más volumen relativo de apertura. Costo por acción incluido (unos 6 pb). Planas al cierre, stop de 1 ATR.

## 1. La prueba

| Regla congelada | Elegir (57 meses) | **Otros 106 meses** | 1 min tarde | Sin balance |
|---|---|---|---|---|
| **1. Principal:** a las 11:30, seguir el salto si sigue confirmado | +13,0 (t 2,4) | **−0,4 (t −0,1): no pasa** | −1,2 | −1,1 |
| 2. La 1 con salto chico | +25,5 (t 2,8) | −6,4 (t −0,9): no pasa | −7,3 | −1,7 |
| **3. Seguir el salto grande** (más de 2,3 ATR) a las 09:35 | +23,1 (t 2,3) | **+26,2 (t 2,5): pasa** | +16,7 (t 1,6) | −17,2 |
| **4. Seguir la primera vela de 5 minutos, si presentó ayer** | +19,9 (t 2,2) | **+18,9 (t 2,1): pasa** | +20,0 (t 2,3) | −6,6 |
| 5. La 4, con el salto en contra de los 20 días previos | +19,3 (t 2,1) | +7,0 (t 0,8): no pasa | +5,3 | −6,2 |

«Presentó ayer» es que no hay balance de esa empresa con fecha de hoy antes de las 10:00. Mirar hasta las 09:30 da lo mismo (+19,2 contra +19,3).

## 2. Juntas y contra la ruptura (163 meses, descriptivo: incluye los meses que eligieron)

| | Ops por mes | Neto | t | 1 min tarde | Con 15 pb de costo | Años a favor |
|---|---|---|---|---|---|---|
| Salto grande | 18 | +24,8 | 3,4 | +17,9 | +15,6 | 19 de 23 |
| Vela, presentó ayer | 37 | +19,3 | 3,0 | +20,5 | +10,8 | 17 de 23 |
| Ruptura con balance (la anterior) | 37 | +19,3 | 3,5 | +7,4 | +10,7 | 19 de 23 |
| **Salto o vela** | **41** | **+26,3** | **4,3** | **+24,4** | +17,8 | 20 de 23 |

- **Ventaja práctica sobre la ruptura:** aguantan un minuto de demora. Se entra a las 09:35 fijo, sin perseguir un nivel.
- **No son tres apuestas:** la vela y la ruptura van juntas (correlación 0,62). El salto es casi independiente de la vela (0,03).
- Desde 2017: salto +26,3 y vela +24,2.

## 3. Qué no sirve
- **Ir en contra pierde siempre** después de un balance, a cualquier hora (hasta −22 pb).
- El retroceso al VWAP, los estirones contra el VWAP y la última hora no pagan el costo.
- Entre las 10:00 y las 13:30 seguir el salto o el día queda en cero: lo que hay se juega desde las 09:35.

## 4. En contra
- La principal no pasó. Las que pasaron eran secundarias.
- **Poca diversificación:** en el 47 % de los días del salto y el 37 % de los de la vela hay una sola acción. Peores días: −1.069 y −1.912 pb, los dos con una sola.
- La lista de balances sólo tiene empresas que cotizan hoy, lo que favorece las compras. En el salto ganan las dos puntas; en la vela, fuera de los meses de elección, casi todo es compra (+30,9 contra +6,6).
- Estos meses ya se habían leído para la ruptura con balance.

## Controles
Las reglas 3 y 4 se recalcularon vela por vela con otro código: ninguna operación difiere en más de 1 pb. Cambiar los precios posteriores a la entrada no cambia ninguna señal. **Error encontrado y corregido:** si faltaba un minuto entre las 09:30 y las 09:35, se colaban ventas que la regla SSR debía impedir; eran 15 de 2.752 en el salto (el neto de los otros meses pasó de +25,8 a +26,2) y ninguna en la vela ni en la ruptura.

## Qué sigue
Son la mejor candidata nueva en acciones. El paso siguiente sería una lectura en REP de «salto o vela», con la regla de acá sin tocar. Abrirlo lo decide Nico.

Archivos: `lados.py`, `filtrar.py`, `leer.py`, `juntas.py`, `verificar.py`; tablas `ELEGIR.csv`, `FILTROS.csv`, `ELECCION.csv`, `OTROS.csv`, `JUNTAS.csv`; cortes en `CONGELADO.json`.
