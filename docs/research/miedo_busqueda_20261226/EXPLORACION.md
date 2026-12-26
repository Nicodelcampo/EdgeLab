# Buscar con la volatilidad como llave

Estado: EXPLORACION, sólo DESC. No se leyó REP ni HOLDOUT; nada confirmado.

> **Corregido el mismo día** (`ronda_volatilidad_20261226`): la pista de energía queda débil (esperable cerca de +0,01) y la volatilidad alta abarata el costo más que crear ventaja.

**Idea:** el miedo prende las reversiones de índices (`miedo_y_meseta_20261225`). Entonces el promedio de todos los regímenes puede haber tapado otras reglas.
**Qué se miró:** 7.680 celdas de mapa (13 futuros en 5 grupos), 25 señales de la biblioteca en 98 ventanas, 17 salidas de la ruptura en 2 índices, 150 vecinas de la energía, 25 cortes y controles de las candidatas, 5 pares de divisas, 6 stops y 12 fichas. Unidad: ATR = rango medio de 20 sesiones. Costo de micro donde está medido.

## 1. Pista nueva: petróleo y gas al revés de ayer, con volatilidad alta
Regla: si ayer CL o NG se movió más de 0,75 desvíos de 09:31 a 15:55 y su volatilidad está en el 30 % más alto del año, hoy se opera al revés de 09:31 a 15:55.

| Corte | Ops | Neto por día | t |
|---|---:|---:|---:|
| **Regla** | 425 | **+0,054** | 2,1 |
| Volatilidad baja (control) | 1.133 | −0,023 | −1,6 |
| Sin filtro | 1.558 | −0,002 | −0,2 |
| CL / NG | 215 / 210 | +0,046 / +0,053 | 1,2 / 1,7 |
| Compras / ventas | 227 / 198 | +0,035 / +0,067 | 1,0 / 1,8 |
| Un minuto tarde | 425 | +0,051 | 2,0 |
| Costo doble | 425 | +0,036 | 1,4 |

A favor
- 141 de 150 vecinas ganan (media +0,044) y el 76 % gana antes y después de 2020. Paga más cuanto mayor es el golpe y mayor la volatilidad.
- Las mismas rachas de volatilidad puestas en otras fechas dan −0,004 (p 0,02). El motor de fichas, escrito aparte, da lo mismo: p de placebo 0,003 a 0,007.
- 13 de 16 años. No se parece a la ruptura del Nasdaq: correlación −0,04 por día y −0,15 por mes.

En contra
- **Salió del mapa.** Entre los cinco grupos, sólo energía aguanta con claridad: índices +0,040 (t 1,5), metales cero, bonos y divisas pierden.
- Hasta 2013 perdía (−0,024). Sin los 10 mejores días queda +0,011.
- Unas 4,5 operaciones por mes entre los dos mercados (la tabla de fichas dice 2,6 días porque cuenta sesiones sin dato). El stop no tiene meseta: 0,5 ATR +0,033, 1 ATR +0,020, 0,25 ATR cero.
- Sumada a la ruptura del Nasdaq desde 2020, con la mitad del riesgo, el Sharpe pasa de 1,49 a 1,64. Con media ventaja queda igual (1,50) y sin ventaja baja a 1,36. **Todavía no mueve la cuenta.**

## 2. La volatilidad propia ordena mejor que el VIX
Correlación, entre años impares y pares, de lo que paga cada celda del mapa: 0,34 con la volatilidad del mercado alta, 0,09 con ella baja, 0,08 con VIX alto y 0,16 con VIX bajo. Netas positivas: 32 % contra 4 % con volatilidad baja. **Fuera de los días movidos casi nada paga el costo.**
Elegir igual no alcanza: las 15 mejores de una mitad dan en la otra entre −0,05 y +0,06, según el grupo. El mejor |t| del mapa es 4,12 contra 4,02 del azar (95 %).

## 3. Divisas al revés del último rato de ayer: floja
6E y 6B, 18:05 a 12:00: +0,103 (t 2,1), y nada con volatilidad baja. En tres pares que no participaron (AUD, CHF, JPY) da +0,042 (t 0,8), y negativo en JPY. Queda anotada.

## 4. Biblioteca partida por el VIX
No aparece ninguna señal nueva: arriba quedan las mismas reversiones de índices. Quedaron sin correr COT, COMBINADA y VOL_SURFACE (faltan datos o parámetros).

## 5. Salidas de la ruptura del Nasdaq
56 variantes a la vez, desde 2020. Ninguna salida mejora de forma clara.

| Salida | Neto por operación | Sharpe | Peor caída (desvíos) |
|---|---:|---:|---:|
| Como está | +0,049 | 1,73 | −11,4 |
| Cerrar a las 11:00 si va perdiendo | +0,052 | 2,00 | −8,1 |
| Sumar otra unidad a +0,2 ATR | +0,081 | 1,72 | −10,8 |
| Arrastre de 0,4 ATR | +0,032 | 1,34 | −10,4 |

- Cerrar a las 11:00 si va perdiendo da lo mismo por operación (diferencia t 0,7) y en NQ achica la caída. En ES la caída empeora (−16,8 a −21,1): no se adopta.
- Sumar gana más porque arriesga más; el Sharpe no cambia. Los arrastres cortan los días que pagan todo.

## Qué queda
- Piezas `VOLATILIDAD_PROPIA` (filtro para cualquier mercado) y `AYER_AL_REVES`, y la estrategia `ENERGIA_AL_REVES`.
- Seguir: medir el spread del micro del gas y juntar más mercados de energía (gasolina, gasoil, Brent), que es la prueba limpia sin gastar REP.

Rehacer: `mapa.py <salida>`, `biblioteca.py`, `salidas.py`, `remate.py`, `energia.py <nq.pkl>`.
