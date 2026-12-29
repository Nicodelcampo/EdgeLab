# K75 — Un cierre corrido por los cambios de contrato, usado como si fuera un precio

Estado: RESUELTO (2026-12-29), con guarda en código.


**Qué pasó.** `S.c16` trae sumados todos los saltos de contrato posteriores: el NQ de 2012 figura en 6.200 en vez de 2.700. Restar dos cierres está bien; dividir por él o compararlo con una vela, no. `edgelab/sdk/senales.py` lo hacía en seis lugares.

**Cómo se vio.** Al igualar frecuencias para trasladar reglas, `GAP_DOMINGO` avisaba el 99 % de los lunes: el «hueco» medio era de 50 rangos, y siempre para el mismo lado.

**Qué cambió, sólo en DESC** (R neto por operación, sumando mercados)

| Señal | Días iguales | Antes | Ahora |
|---|---|---|---|
| `GAP_DOMINGO` | 35 % | −0,013 | +0,063 |
| `DIA_EXTREMO` 0,95 | 35 % | +0,019 | +0,060 |
| `PRIMA_IV` quintil alto | 78 % | +0,010 | +0,046 |
| `REBALANCEO_60_40` compras, 0,5 | 84 % | +0,138 | +0,169 |
| `REBALANCEO_60_40` compras, 0,8 | 81 % | +0,265 | +0,207 |
| `CAIDA_FUERTE` 0,67 (la que leyó REP) | 99,7 % | +0,137 | +0,138 |
| `PANICO` (REP y HOLDOUT gastados) | 100 % | igual | igual |

Las lecturas de REP y HOLDOUT ya hechas no se repiten: las dos reglas que las gastaron no cambian.

**Qué impide que vuelva.** `cierre16_previo` y `retorno16` son las únicas dos maneras de usarlo. `python -m edgelab revisar` corre cualquier señal con el ajuste desplazado y la rechaza si algo cambia; `tests/test_traslado.py` reproduce el error y prueba que el revisor lo caza.
