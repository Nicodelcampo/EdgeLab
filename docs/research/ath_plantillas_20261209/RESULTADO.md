# ATH-PLANTILLAS: resultado (2026-12-09)

Estado: RESULTADO. Pre-registro: `PREREGISTRO.md` (commit previo a correr). Código: `tools/ath_plantillas.py` (tests en
`tests/research/test_ath_plantillas.py`). Datos: M1 NT8 NQ y GC, roll ajustado por razón, meses DESC/REP de A5 (holdout A5 y TERMINAL no
leídos). Costos canónicos (base; adverso aparte). Detalle: `RESULTADO_<regla>_<bloque>.json`, operaciones `OPS_*.csv.gz`.

| Regla | Bloque | n | ops/mes | R neto | IC 90 % | p | MDE | placebo | regla − placebo (p) | 2006–11 / 2012–17 / 2018+ |
|---|---|---|---|---|---|---|---|---|---|---|
| IBS en NQ | DESC | 226 | 2,0 | **+0,181** (adverso +0,173) | +0,079 / +0,273 | 0,003 | 0,15 | +0,050 | +0,131 (0,01) | +0,18 / +0,22 / +0,17 |
| IBS en NQ | REP (una vez) | 64 | 2,1 | **+0,181** (adverso +0,175) | −0,035 / +0,374 | 0,080 | 0,32 | +0,037 | +0,145 (0,11) | +0,37 / +0,05 / +0,16 |
| ATR-oro en GC | DESC | 1.379 | 10,7 | +0,081 (adverso +0,054) | −0,052 / +0,227 | 0,16 | 0,21 | +0,032 | +0,049 (0,23) | +0,18 / +0,11 / +0,02 |
| RB-USDJPY | — | pendiente: faltan velas 2016–2022 (Nico las baja con JForex) | | | | | | | | |
| TT-DE40 | — | sin datos (DEUIDXEUR / FDAX) | | | | | | | | |

**Lectura en dos preguntas (LECTURA-A1, firmada 2026-12-08; manda sobre el criterio de réplica del pre-registro):**
- **IBS-NQ, pregunta 1 (¿gana?):** REP, 42 meses, Sharpe anual 0,73 (IC 90 % −0,08 / 2,05), p 0,087, MDE 1,14. Con BH sobre la familia de 3
  el umbral es 0,033 → **NO_CONCLUYENTE** (no `GANA`, no `NO_GANA`: falta potencia). **Pregunta 2 (¿de dónde?):** le gana al momento al
  azar con el mismo lado (DESC p 0,01; REP p 0,11) → **ACIERTO**. **Decisión: FORWARD_REGLA** (prior económico: reversión por liquidez
  al cierre). El criterio de réplica del pre-registro (REP p < 0,10) también se cumple, pero la lectura vigente es la de arriba.
- **ATR-oro-GC:** sólo DESC (no llegó a REP): no hay pregunta 1 con datos no usados; pregunta 2: no le gana al momento con el lado de la
  vela (p 0,23) → **EXPOSICION** en DESC. Decisión: no se opera; una variante necesita prior y pre-registro.

**Decisión (criterio original del pre-registro):**
- **IBS en NQ: NOMINADA en DESC (BH q 0,10 con m = 3: p 0,003 ≤ 0,033) y REPLICA en REP** (misma dirección, p 0,080 < 0,10). Supera al
  placebo de exposición en DESC (p 0,01); en REP la diferencia tiene el mismo tamaño (+0,145) con p 0,11. No se apagó en 2018+ (+0,17
  DESC, +0,16 REP) — a diferencia de la variante IBS+VIX de Carril 2 (F-REVERSION-CORTA-APAGADA-2018): umbral 0,10 y salida IBS > 0,5
  son otra regla. Pierde en meses de crisis (DESC +0,08, REP −0,04). Mantiene posición de noche: **no operable en Lucid**.
  Confirmación: forward/TERMINAL (el HOLDOUT A5 quedó gastado por la corrida en AlgoTradingHub). Potencia: con efecto +0,18 R y sd 0,85
  hacen falta ≈ 140 operaciones ≈ 70 meses para decidir solo; como pata de la canasta de Carril 2 se lee antes.
- **ATR-oro en GC: NO NOMINADA, SIN_EVIDENCIA.** IC cruza 0, no supera al placebo (vela cualquiera con la misma geometría rinde +0,03)
  y decae a +0,02 en 2018+. Los costos se comen la mitad del bruto (+0,16 → +0,08). No se refuta (IC superior +0,23 > 0), pero lo que
  la plataforma muestra en el CFD es en su mayor parte la geometría 1:7 sobre un oro alcista y sin swap cobrado.
- 29 salidas forzadas en oro (posición que entraría a un mes no permitido) y 3/1 en IBS: cerradas al último cierre permitido.

Contra la plataforma (2016–2026 CFD, sin comisión ni swap): IBS US100 Sharpe 1,12 / PF 2,56; ATR-oro Sharpe 0,85 / PF 1,40. En futuros
con costos y placebo: IBS se sostiene; oro no se distingue del placebo.

## Líneas obligatorias (agregadas el 2026-12-12)

Calculadas después del resultado con `edgelab.research.diagnostico_grilla` y `edgelab.research.lectura_dos_preguntas` sobre los
`OPS_*` y JSON ya guardados (sin datos nuevos ni bloques sellados); no cambian el desenlace de arriba.

Lectura en dos preguntas: IBS-NQ, Pregunta 1 NO_CONCLUYENTE (BH sobre la familia de 3), Pregunta 2 ACIERTO, `decidir` → `FORWARD_REGLA`; ATR-oro-GC sólo DESC, Pregunta 2 EXPOSICION, `decidir` → `TRIAJE` (es la lectura de arriba, con el texto que pide el test).

Frecuencia: 1.52 ops/mes, +0.277 R/mes (+0.181 R/op), t mensual 1.36, 57 % de meses positivos, 42 meses (IBS-NQ, REP); en DESC 1.59 ops/mes, +0.289 R/mes, t 3.02, 142 meses. ATR-oro-GC en DESC: 10.61 ops/mes, +0.859 R/mes, t 0.97, 130 meses.

Episodios: media +0.181 (n 226); sin los 3 peores meses +0.239; sin los 3 mejores +0.150; peores {'2007-12': -4.63, '2014-12': -3.35, '2022-06': -3.34}; mejores {'2009-03': 2.41, '2012-06': 2.49, '2025-04': 3.44} (IBS-NQ, DESC).
