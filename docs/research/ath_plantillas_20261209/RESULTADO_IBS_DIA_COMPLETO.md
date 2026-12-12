# IBS con día completo y salidas del reel (resultado, 2026-12-10)

Estado: RESULTADO. Pre-registro `PREREGISTRO_IBS_DIA_COMPLETO.md`, 10 pruebas. BH q 0,10 en DESC nomina 4; REP sin GANA (N chico).

| Regla | DESC n / R neto / p | REP n / R neto / p | vs placebo de momento (REP) |
|---|---|---|---|
| IBSD-NQ-X90 | 201 / **+0,43** / <0,001 | 43 / +0,16 / 0,20 | +0,12 (p 0,30) |
| IBSD-NQ-X1D | 273 / +0,18 / 0,001 | 58 / +0,12 / 0,19 | +0,13 (p 0,08) |
| IBSD-YM-X1D | 263 / +0,13 / 0,005 | 60 / +0,11 / 0,23 | +0,11 (p 0,11) |
| IBSD-ES-X1D | 263 / +0,13 / 0,007 | 69 / +0,04 / 0,34 | +0,04 (p 0,33) |
| IBSD-ES-X90 / YM-X90 | +0,20 (p 0,07) / +0,17 (p 0,08) | no nominadas | — |
| IBSD-GC / 6E (ambas salidas) | entre −0,10 y +0,00 | no nominadas | — |

- **Oro y euro: sin efecto también con el día completo** (MDE ≈ 0,2 R). Lo del video en esos dos no se reproduce con costos.
- **Índices: el efecto existe en DESC con las dos salidas** y la salida al día siguiente (que no está ajustada) también gana; o sea, la salida 0,90
  no es la que crea el efecto. En REP las cuatro son positivas pero ninguna significativa: N 43–69 → SIN_POTENCIA, no muertas.
- NQ sigue siendo la más fuerte; ES es la que más se desinfla en REP (igual que la versión RTH).

## Líneas obligatorias (agregadas el 2026-12-12)

Calculadas después del resultado con `edgelab.research.diagnostico_grilla` y `edgelab.research.lectura_dos_preguntas` sobre los
`OPS_*` y JSON ya guardados (sin datos nuevos ni bloques sellados); no cambian el desenlace de arriba.

Lectura en dos preguntas: Pregunta 1 NO_CONCLUYENTE para las cuatro de REP (BH sobre 4; p 0,19 / 0,19 / 0,25 / 0,37 sobre el Sharpe mensual, MDE 1,14); Pregunta 2 ACIERTO en IBSD-NQ-X1D (placebo de momento p 0,08) y EXPOSICION en las otras tres; prior económico: reversión por liquidez al cierre; `decidir` → `FORWARD_REGLA` para IBSD-NQ-X1D y `FORWARD_LO_MAS_SIMPLE` para las otras. Lo más simple es IBS-NQ del lote 1, que ya está en forward: estas variantes no agregan un forward nuevo.

Frecuencia: IBSD-NQ-X90 1.02 ops/mes, +0.165 R/mes (+0.161 R/op), t mensual 0.89, 50 % de meses positivos, 42 meses; IBSD-NQ-X1D 1.38 ops/mes, +0.163 R/mes, t 0.89; IBSD-YM-X1D 1.43 ops/mes, +0.153 R/mes, t 0.66; IBSD-ES-X1D 1.64 ops/mes, +0.072 R/mes, t 0.34 (REP).
