# CRIPTO_COMBO en una cuenta HyroTrader (resultado, 2026-12-16)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`CRIPTO_PROP_HYRO_20261215`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/cripto_prop_hyro_20261215.py`, `tools/cripto_prop_hyro_1h_20261215.py`.

**Veredicto: NO_APTA. La señal aguanta con las monedas y los costos de Bybit, pero la cuenta no cumple el criterio fijado: el primer cobro tarda demasiado para el riesgo que permiten los límites**

Lectura en dos preguntas: ¿gana? Sí en DESC+REP: 299 USD por mes por cada 10.000 a tamaño 1x, p 0,012. No es evidencia nueva: esos días ya se habían visto. ¿De dónde? Conserva casi todo el combo original en los mismos días (Sharpe 1,2 contra 1,4): la ventaja no dependía de monedas que la firma no deja operar.

## Señal, neta (USD por mes por 10.000)
| Serie | USD/mes | Sharpe | t | p | Meses + |
|---|---|---|---|---|---|
| Restringida a Bybit | 299,0 | 1,2 | 2,25 | 0,012 | 67% |
| DESC | 282,6 | 1,06 | 1,73 | 0,042 | 62% |
| REP | 351,7 | 1,86 | 1,7 | 0,044 | 80% |
| Con 40 pb de costo | 207,1 | 0,83 | 1,55 | 0,060 | 60% |
| Combo original, mismos días | 323,0 | 1,4 | 2,62 | 0,004 | 69% |

## Cuenta de USD 100.000, ventaja a la mitad, mínimo del día a 1 hora (diagnóstico posterior)
| Plan y volatilidad | Neto 12 m | P(cobrar en 12 m) | Neto 12 m, peor caso | P(cobrar), peor caso | Neto 12 m sin ventaja |
|---|---|---|---|---|---|
| Un paso, 10 % | 1.497 | 0,322 | 1.024 | 0,301 | −229 |
| Un paso, 12 % | 2.586 | 0,424 | 1.295 | 0,363 | 190 |
| Un paso, 15 % | 2.877 | 0,518 | 277 | 0,417 | −67 |
| Un paso, 20 % | 5.629 | 0,696 | −4.735 | 0,394 | 1.196 |
| Dos pasos, 15 % | 1.950 | 0,305 | 808 | 0,247 | −181 |
| Core, 10 % | 1.623 | 0,328 | 2 | 0,213 | 94 |

## Qué se aprendió
- Criterio fijado antes: elegido UN_PASO|vol8|contraida|min_pesimista, neto a 12 meses 93 USD y P(cobrar en 12 meses) 0,193; hacía falta 0,5.
- El mínimo pesimista del pre-registro supone que todas las monedas tocan su peor precio a la vez y exagera el peor día (−13,7% a 1x). Con velas de 1 hora queda entre −6,6% y −10,5%.
- Con esa medida mejor la cuenta da neto positivo entre 10 y 15 % de volatilidad, pero en el peor caso P(cobrar en 12 meses) nunca llega a 0,5 con neto positivo. El problema es la lentitud, no la ruina. Esto es un diagnóstico: no cambia el veredicto.
- Casi no se mueve con lo demás: correlación diaria con T 0,024, R 0,051, Z 0,077, RQ5 0,056 e IBS −0,071 (889 días).
- Capital propio sigue siendo mejor lugar para esta canasta: sin límites ni pago de evaluación.

## Límites
- Precios y volumen de Binance, no de Bybit; sin capitalización histórica, se usa volumen y antigüedad de listado.
- La firma paga cuentas simuladas: hay riesgo de que no pague, que acá no se mide.
- La ventaja a la mitad es un supuesto prudente, no una estimación.
- 2026 aporta una parte grande del total (63,0 % a 1x contra 8,1 % en 2025).

## Sin medir
- CRIPTO_COMBO con precios, volumen y funding propios de Bybit, y con órdenes límite.
- CRIPTO_COMBO combinada con otra canasta en la misma cuenta cripto.

Frecuencia: rebalanceo diario y cada 4 horas; rotación 3,5 veces por mes; 42 meses, 67% positivos.
Diagnóstico de grilla: regla congelada, cero perillas; los planes y volatilidades son simulación de cuenta, no pruebas de mercado.
K68: no aplica, sin futuros de CME.
