# RB-DE40 y Daily Range Breakout USDJPY (pre-registro PREREGISTRO_RB_DE40_DRB.md, 2026-12-11)

Estado: RESULTADO. Código: `tools/ath_rb_usdjpy.py --regla {RB-DE40,DRB-USDJPY}`. CFD Dukascopy bid/ask, costos ESTIMADOS declarados.

| regla | bloque | n | R neto | IC90 | p | MDE | placebo de hora | p vs placebo | desenlace |
|---|---|---|---|---|---|---|---|---|---|
| DRB-USDJPY | DESC | 1.525 | +0,062 | [+0,020, +0,104] | 0,006 | 0,062 | +0,072 | 0,91 | **REFUTADA** (placebo mejor) |
| RB-DE40 | DESC | 1.169 | +0,057 | [+0,014, +0,103] | 0,014 | 0,066 | −0,011 | 0,05 | NOMINADA (BH q 0,10 sobre 2) |
| RB-DE40 | REP | 346 | +0,022 | [−0,047, +0,095] | 0,32 | 0,108 | −0,031 | 0,15 | **SIN_POTENCIA** (misma dirección, no significativo) |

- RB-DE40 por año (DESC): 2018 +0,17, 2019 −0,13, 2020 −0,03, 2021 +0,04, 2022 +0,17, 2023 +0,01, 2024 +0,13, 2025 +0,13, 2026 +0,08.
  2016–2017 sin operaciones: el CFD no cotizaba a las 08:00 servidor esos años (datos con horario más corto).
- Desviación declarada: el placebo de RB-DE40 descarta horas sin mercado (sorteo con < 50 % de los días operables) y sortea otra.
- Lectura: la ventana del DAX (pre-apertura europea → sesión) sí parece importar (le gana al placebo en DESC), a diferencia de USDJPY.
  REP tiene 17 meses: no alcanza para confirmar ni para matar. Sigue viva; el siguiente dato es el forward (TERMINAL) o una variante
  de mayor frecuencia pre-registrada aparte. Costos del CFD DAX siguen siendo estimados (1,0 punto por viaje).
- Las dos USDJPY (RB 3 h y DRB 6 h) pierden contra su placebo: el positivo de USDJPY es de rupturas en general, no de la hora.

## Líneas obligatorias (agregadas el 2026-12-12)

Calculadas después del resultado con `edgelab.research.diagnostico_grilla` y `edgelab.research.lectura_dos_preguntas` sobre los
`OPS_*` y JSON ya guardados (sin datos nuevos ni bloques sellados); no cambian el desenlace de arriba.

Lectura en dos preguntas: RB-DE40, Pregunta 1 NO_CONCLUYENTE (REP 17 meses, Sharpe 0,40, IC 90 % −0,65 / 1,31, p 0,32, MDE 1,78), Pregunta 2 ACIERTO (placebo de hora en DESC p 0,05; en REP p 0,15), prior económico: ventana de pre-apertura europea → `decidir` → `FORWARD_REGLA`. DRB-USDJPY sólo DESC, Pregunta 2 EXPOSICION (placebo de hora p 0,91) → `decidir` → `TRIAJE`.

Frecuencia: 20.35 ops/mes, +0.446 R/mes (+0.022 R/op), t mensual 0.48, 41 % de meses positivos, 17 meses (RB-DE40, REP); en DESC 20.16 ops/mes, +1.156 R/mes, t 2.13, 58 meses. DRB-USDJPY en DESC: 20.61 ops/mes, +1.280 R/mes, t 2.43, 74 meses.
