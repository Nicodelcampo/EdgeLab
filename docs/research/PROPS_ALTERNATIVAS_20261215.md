# Qué canasta se puede operar en qué prop (2026-12-15)

Estado: PROPUESTA — mapa para decidir. Reglas leídas en las páginas de cada firma el 2026-12-15; no se compró ni se abrió nada.

## Canastas del repo contra tipo de cuenta
| Canasta | Evidencia | Futuros intradía (Lucid, Topstep) | CFD swing (FTMO Swing) | Cripto (HyroTrader) |
|---|---|---|---|---|
| T + R + Z-banda | POSIBLE, sin muestra limpia; 24,5 ops/mes | Sí | No medido | No |
| SOM + FRANKLIN, RQ5 filtrada, DIVERSIFICADA10 | POSIBLE | Sí | Sí, con costo propio | No |
| PRE_FOMC | PROBABLE, 8 por año | Sí si cierra en el día | Sí | No |
| Carril 2 | PROBABLE | No (duerme posición) | Sí, pero el swap baja el Sharpe de 0,50 a ≈ 0,22 | No |
| Primas (fábrica prop) | PROBABLE; HOLDOUT 1,02, pero 0,22 sin 2020/25/26 | No | Sólo sus patas con CFD; swap no medido | No |
| IBS YM/RTY | PROBABLE | No | Sí; el swap se lleva 16–23 % | No |
| TEMPORADA_INTL4 | PROBABLE | No | Sí; el swap se lleva 28 % | No |
| CRIPTO_COMBO | CONFIRMA en HOLDOUT (1,47) y pre-2021 (2,28) | No | No medido | **Sí, es el encaje natural** |

## Firmas miradas hoy
- **HyroTrader (cripto):** permite bots propios por API de Bybit o BloFin, sin cierre diario ni pérdida máxima por operación. Dos pasos: 10 % y 5 %,
  pérdida diaria 5 %, máxima 10 % fija. USD 579 por 100K, que se devuelve con el primer retiro. Límites: ningún día cuenta más del 40 % del objetivo;
  posición total hasta 2 veces la cuenta y margen hasta 25 % ya fondeado; monedas chicas (< USD 100 M) hasta 5 %; retiro hasta 5 % por pedido (80 %).
  La cuenta es simulada y paga la firma: hay riesgo de contraparte. Parte de los datos salen de su propio blog.
  <https://www.hyrotrader.com/trading-rules/> · <https://www.hyrotrader.com/blog/prop-firms-that-allow-bots/>
- **Breakout (cripto):** pérdida fija 3–6 %, diaria 3 %; cobra 0,033 % por día por posición (≈ 12 % anual sobre el nocional, largo y corto) y 4 pb por lado.
  Ese cargo castiga una cartera neutral, y no publica regla sobre bots. Descartada por ahora. <https://www.breakoutprop.com/program-rules/>
- **Phidias Premium (futuros):** permite dormir posición y fin de semana, pero prohíbe la operación automática. Sólo serviría colocando a mano las
  órdenes de IBS. Pérdida móvil de USD 3.000 con objetivo 6.000 (100K). <https://phidiaspropfirm.com/rules>
- **PropShopTrader Swing (futuros):** ya no vende cuentas desde el 18-ago-2026.

## Orden de magnitud (cuenta de servilleta, NO es evidencia)
Movimiento browniano, sin límite diario ni tope del 40 %. HyroTrader dos pasos; CRIPTO_COMBO escalada de 28 % a 8–12 % de volatilidad anual.

| Sharpe que quede en vivo | P(pasar las dos fases) | Meses para el primer +10 % |
|---|---|---|
| 0 (sin ventaja) | 0,33 | — |
| 0,4 | 0,51–0,59 | 25–38 |
| 0,75 | 0,66–0,78 | 13–20 |
| 1,0 | 0,74–0,87 | 10–15 |

El peor día de DESC+REP fue −6,5 % a tamaño completo: a 12 % de volatilidad sería ≈ −2,8 %, dentro del 5 %. El costo real de esta vía es el tiempo.

## Qué falta medir antes de pagar nada
1. Que los pares de CRIPTO_COMBO existan en Bybit/BloFin, que su exposición bruta quepa en 2 veces la cuenta y que las monedas chicas no pasen el 5 %.
2. La canasta con el funding y las comisiones de Bybit, y la probabilidad de pasar con los días reales, el límite diario y el tope del 40 %.
3. Swing en FTMO: IBS YM/RTY + TEMPORADA_INTL4 + PRE_FOMC con swap por noche, contra Carril 2 solo.

## Agregado del 2026-12-15: IBS partido por sesión
Comprar a las 18:05 y vender a las 16:00 evita el corte diario y no pierde ventaja, pero en LucidFlex 25K y 50K empeora la cuenta por su cola.
Candidato para FTMO Swing sin swap, falta medir el spread. Ver `huecos_intradia_prop_20261215/RESULTADO.md`.

## Agregado del 2026-12-16: CRIPTO_COMBO en HyroTrader, medido
NO APTA por el criterio fijado: la señal aguanta con las monedas de Bybit, pero el primer cobro es demasiado lento.
Números y detalle: `cripto_prop_hyro_20261215/RESULTADO.md`. El encaje «natural» de la tabla de arriba era una hipótesis; queda mejor en capital propio.
