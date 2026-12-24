# Cobrar rápido en props convencionales: qué exige y qué tenemos

Estado: EXPLORACION (sólo DESC; no confirma nada). Pedido de Nico, 2026-12-22: patas para cobrar rápido, ideal más de 10 operaciones por mes, con normas generales y sin mirar una firma en particular.

**Molde general (supuesto propio, no copia una firma).** Plano en el día; objetivo 6 %; caída máxima 4 % desde el máximo cierre, con tope en el inicio; día −2 %; mejor día hasta 40 % de la ganancia; primer cobro fondeado con 4 % ganado y 5 días ganadores. Código: `molde.py`.

## 1. Qué hace falta (operaciones sintéticas, tamaño elegido por cobro a 3 meses)
| Operaciones por mes | Sharpe | Cobra en 12 meses | Cobra en 3 meses | Ruedas hasta cobrar (mediana de los que cobran) |
|---|---|---|---|---|
| 5 | 2 | 0,45 | 0,14 | 77 |
| 20 | 0 | 0,12 | 0,11 | 36 |
| 20 | 1 | 0,20 | 0,18 | 37 |
| 20 | 2 | 0,34 | 0,30 | 37 |
| 20 | 3 | 0,59 | 0,46 | 45 |

Más operaciones acortan la espera; pasar de 20 a 40 casi no agrega. La probabilidad la da el Sharpe: hace falta 2 o más.

## 2. Modelo sobre 16 futuros (18 miradas: 3 horarios, 2 modelos, 3 umbrales)
Decide 03:00, 10:00 y 13:00 NY con la forma del precio propia y de ES, ZN, 6E, CL y GC; cada año se predice sólo con años anteriores (2013–2026). Bruto entre −0,012 y +0,008 ATR contra costo de 0,015 a 0,040, igual al control con días mezclados. Las 18 pierden netas.
**Límite:** con una ventaja plantada de 0,06 ATR en 20 operaciones por mes el bruto sólo subió a 0,008–0,012. Descarta ventajas amplias, no condiciones puntuales y chicas.

## 3. Patas intradía que ya existen (973 días DESC, 2020–jul 2026, costo de micro)
| Canasta | Operaciones por mes | Sharpe DESC | Cobra 12 m / 3 m, ventaja medida | Ventaja a la mitad | Sin ventaja |
|---|---|---|---|---|---|
| T+R+Z, volatilidad diaria 0,5 % | 23 | 2,39 | 0,65 / 0,10 | 0,30 / 0,04 | 0,08 / 0,01 |
| T+R+Z, volatilidad diaria 0,8 % | 23 | 2,39 | 0,39 / 0,23 | 0,18 / 0,10 | 0,06 / 0,03 |
| T+R+Z+RQ5, 0,8 % | 50 | 2,09 | 0,36 / 0,21 | 0,16 / 0,09 | 0,06 / 0,03 |
| RQ5 (NQ y ES), 0,8 % | 27 | 1,16 | 0,22 / 0,13 | 0,13 / 0,08 | 0,08 / 0,05 |
| Las 8, 0,8 % | 80 | 1,83 | 0,32 / 0,17 | 0,15 / 0,08 | 0,05 / 0,03 |

Se miraron 45 combinaciones (5 canastas, 3 tamaños, 3 ventajas). T+R+Z es la mejor; sumar patas de Nasdaq y S&P agrega operaciones pero no cobro, porque correlacionan 0,3 a 0,6. Z no correlaciona, pero opera 2,4 veces por mes.
**Límites:** T, R y Z las eligió el vendedor viendo estos años, y las 4 últimas lecturas de REP de otras ideas no sostuvieron lo de DESC: la columna «a la mitad» es la prudente. El mínimo del día es aproximado (cada operación resta al menos 0,5 R).

## Qué sigue
Una pata frecuente, de otro mercado o de otra causa, con correlación menor a 0,2 con T. Las reglas de precio solas quedan atrás; ir por causas con hora fija (datos macro, fixings, flujos) y por condiciones puntuales.
