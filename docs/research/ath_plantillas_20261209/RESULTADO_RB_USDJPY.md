# RB-USDJPY en DESC (2016–2026-09, CFD Dukascopy bid/ask) — REFUTADA por placebo

Estado: RESULTADO. Pre-registro: `PREREGISTRO.md` (regla fija, placebo de hora al azar, 300 réplicas). Código: `tools/ath_rb_usdjpy.py`.
Datos: JForex 2016–2022 (`edgelab-dukascopy-usdjpy-2016-2022`) + Kaggle 2023–2026-09 (`edgelab-dukascopy-6j-usdjpy`). Sin HOLDOUT.

| | valor |
|---|---|
| operaciones DESC | 1.537 (20,8/mes) |
| R neto (1,1 pip) / bruto / adverso (1,8 pip) | +0,071 / +0,117 / +0,042 |
| IC90 bootstrap por mes | [+0,025, +0,120], p 0,0065, MDE 0,072 |
| placebo (misma regla, rango de 3 h a hora al azar) | +0,069 → regla − placebo +0,002, p 0,51 |
| 2012–2017 / 2018–2026 | +0,027 (293) / +0,082 (1.244) |
| meses positivos | 55 % |

**Desenlace: REFUTADA** (criterio pre-registrado: "placebo igual o mejor"). La ventana 03:00–06:00 servidor no aporta nada.
No se corre REP.

**Lo que sí deja (hipótesis nueva, NO medida como tal):** la ruptura de un rango de 3 h en USDJPY, a cualquier hora, rinde ≈ +0,07 R
neto con 1,1 pip de costo estimado. Es una familia distinta (momentum intradía genérico de USDJPY), necesita pre-registro propio,
costos de CFD con fuente (hoy son estimados) y cuenta nueva en el registro global. Sesgo posible a revisar antes: el llenado con
hueco a la apertura y "ambos lados en la misma vela = pérdida" son conservadores, así que no explican el positivo.

## Líneas obligatorias (agregadas el 2026-12-12)

Calculadas después del resultado con `edgelab.research.diagnostico_grilla` y `edgelab.research.lectura_dos_preguntas` sobre los
`OPS_*` y JSON ya guardados (sin datos nuevos ni bloques sellados); no cambian el desenlace de arriba.

Lectura en dos preguntas: Pregunta 1 TRIAJE (sólo DESC, no se corrió REP); Pregunta 2 EXPOSICION (placebo de hora p 0,51); `decidir` → `TRIAJE`.

Frecuencia: 20.77 ops/mes, +1.479 R/mes (+0.071 R/op), t mensual 2.42, 55 % de meses positivos, 74 meses (DESC).
