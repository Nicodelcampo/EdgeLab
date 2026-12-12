# DONCH-CRIPTO-M1: resultado (2026-12-09)

Estado: RESULTADO. Pre-registro `PREREGISTRO_CRIPTO_M1.md`; datos `tools/binance_m1.py` (BTC/ETH perpetuos, M1 2020-01 → 2026-09, 0
huecos); detalle en `RESULTADO_DESC.json` (claves `M1-*` primarias = meses DESC nunca vistos; `M1TODO-*` = DESC completo, no decide).

| Prueba (meses nunca vistos) | n | R neto | bruto | IC 90 % | p | placebos momento / dirección (p) |
|---|---|---|---|---|---|---|
| BTC L | 126 | −0,340 | +0,060 | −0,48 / −0,19 | 1,00 | 0,26 / 0,19 |
| BTC V | 123 | −0,077 | +0,064 | −0,20 / +0,05 | 0,84 | 0,21 / 0,24 |
| ETH L | 126 | −0,268 | +0,132 | −0,44 / −0,11 | 1,00 | 0,09 / 0,10 |
| ETH V | 125 | +0,087 | +0,198 | −0,08 / +0,26 | 0,20 | **0,01 / 0,01** |

BH q 0,10 sobre las 35 de la familia: **ninguna nominada** (sigue sólo C-V-ETHUSDT de 15 min, ya sin potencia en REP). No se corre REP.

**Lectura:** en BTC no hay nada. En ETH escalado hay acierto en bruto (+0,20 R, le gana a los dos placebos con p 0,01) que los 20 pb de
taker se comen a la mitad; con el período completo (incluye los meses ya vistos) da +0,16 R (p 0,02, no decide). La versión literal
muere por costos: 20 pb contra un stop de 0,5 % son 0,4 R por operación. Queda como pista débil: sólo valdría con ejecución maker, y las
entradas por ruptura son taker por naturaleza.

## Líneas obligatorias (agregadas el 2026-12-12)

Calculadas después del resultado con `edgelab.research.diagnostico_grilla` y `edgelab.research.lectura_dos_preguntas` sobre los
`OPS_*` y JSON ya guardados (sin datos nuevos ni bloques sellados); no cambian el desenlace de arriba.

Lectura en dos preguntas: Pregunta 1 TRIAJE para las cuatro (meses de DESC, usados para nominar; ninguna nominada, no hay REP); Pregunta 2 ACIERTO en ETH V (placebos 0,01 / 0,01) y EXPOSICION en las otras tres; `decidir` → `TRIAJE` para todas.

Frecuencia: M1-V-ETHUSDT 2.72 ops/mes, +0.237 R/mes (+0.087 R/op), t mensual 0.86, 37 % de meses positivos, 46 meses; M1-L-ETHUSDT 2.74 ops/mes, -0.735 R/mes, t -2.50; M1-V-BTCUSDT 2.67 ops/mes, -0.207 R/mes, t -1.01; M1-L-BTCUSDT 2.74 ops/mes, -0.931 R/mes, t -3.42 (todas en DESC).
