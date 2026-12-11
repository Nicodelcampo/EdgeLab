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
