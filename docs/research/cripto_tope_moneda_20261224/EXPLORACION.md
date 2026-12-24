# CRIPTO_COMBO: cuánto sale de pocas monedas y qué da en HyroTrader con el mínimo a 1 minuto

Estado: EXPLORACION (sólo DESC, 942 días 2022–2026). No confirma nada ni cambia el veredicto NO_APTA de `cripto_prop_hyro_20261215`.
Herramientas: `medir.py` (topes y aporte por moneda), `minuto.py` (mínimo del día y cuenta). Variantes miradas: 5 topes; 4 volatilidades por cuenta.
La serie sin tope reproduce la publicada con una diferencia máxima de 0,026 % en un día.

## Aporte por moneda
- **La sospecha se confirma con los pesos:** PIPPIN aporta 26,0 puntos y SIREN 20,1 (antes de comisiones) sobre 90,4 netos; SOL 16,3, XRP 15,1 y LAB 13,9. Una moneda llegó a mover 12,2 % en un día.
- Sin la mejor moneda, Sharpe 1,12. 2026 aporta 58,0 de los 90,4 puntos.

| Tope por moneda y pata, los dos lados | Sharpe | Sin 2026 | Con 40 pb | Suma % | Exposición media | Mejores 5 días |
|---|---:|---:|---:|---:|---:|---:|
| Sin tope | 1,46 | 0,72 | 0,99 | 90,4 | 0,89 | 44 % |
| 10 % | 1,41 | 0,64 | 0,94 | 77,2 | 0,80 | 46 % |
| 7,5 % | 1,39 | 0,65 | 0,91 | 61,9 | 0,67 | 46 % |
| 5 % | 1,41 | 0,71 | 0,91 | 44,8 | 0,49 | 46 % |
| 3 % | 1,44 | 0,77 | 0,90 | 28,9 | 0,32 | 48 % |

**El tope no arregla la concentración:** baja la exposición y la ganancia casi en la misma proporción, y los cinco mejores días siguen pesando 46–48 %. Tampoco cuesta Sharpe: sirve para limitar el daño de una moneda, no para mejorar la ventaja.

## Cuenta HyroTrader de un paso, USD 100.000 (costo medio 18 pb ida y vuelta)
Peor día a 1x: −6,5 % con velas de 4 horas, −6,7 % a 1 minuto, −6,9 % si todas las monedas tocaran a la vez su peor precio del minuto.

| Volatilidad | Caso | Cobra en 12 meses, recomprando | Con una sola evaluación | Neto 12 meses, USD |
|---|---|---:|---:|---:|
| 15 % | mitad de la ventaja | 0,50 | 0,27 | 2.613 |
| 15 % | señal que no vale nada | 0,23 | 0,09 | −1.006 |
| 20 % | mitad de la ventaja | 0,61 | 0,22 | 3.114 |
| 20 % | señal que no vale nada | 0,34 | 0,09 | −1.552 |
| 15 %, tope 5 % | mitad de la ventaja | 0,42 | 0,19 | 1.086 |

## Lectura
- El corte del plan (cobrar ≥ 0,50 con media ventaja y ~20 pb) **se cumple justo**: 0,50 al 15 % y 0,61 al 20 %. Quitar 2026 no lo baja (0,50 y 0,70), porque la cuenta vuelve a escalar la volatilidad.
- Se cumple recomprando: 4,6 evaluaciones en 24 meses al 15 % y 8 al 20 %. Con una sola, la chance es 0,22–0,27.
- El mínimo a 1 minuto casi no cambia lo que ya daban las velas de 4 horas: esa duda queda cerrada.

## Qué sigue
- No comprar una evaluación por este resultado. El lugar del combo sigue siendo papel y capital propio, con tope por moneda.
- Sin medir: universo por capitalización (no hay capitalización histórica en los datos), precios propios de Bybit, y FC84 por moneda.
