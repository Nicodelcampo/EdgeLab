# ATH-PLANTILLAS: medido y no medido

Estado: VIGENTE (2026-12-09).

**Medido:** IBS en NQ (DESC + REP, PISTA_VIVA), ATR-oro en GC (DESC, SIN_EVIDENCIA); placebos de exposición, períodos, crisis, costos base
y adverso; reglas literales de la revisión 1 de cada plantilla.

**No medido:**
- RB-USDJPY: MEDIDO 2026-12-11, REFUTADA (placebo de hora igual, +0,071 vs +0,069 R). Ver RESULTADO_RB_USDJPY.md. Queda como idea: ruptura de 3 h genérica en USDJPY ≈ +0,07 R neto.
- TT-DE40: datos DAX 2016–2026-09 ya en Kaggle (`edgelab-dukascopy-deuidxeur`); NO se mide: ≈ 130 ops en DESC (regla de Nico: nada con pocas operaciones). RB-DE40 y Daily RB USDJPY: sin texto de regla (ATH sin plan).
- Paridad contra la plataforma en CFD (USATECH 2023+, XAUUSD 2022-07+): fechas de operación, target-free.
- Las mismas reglas en el CFD con swap, y en ES/YM/RTY (transferencia); variantes (umbral, salida, stop por ATR, filtros).
- HOLDOUT A5 de estas 4 reglas: gastado (se vio en la plataforma); la confirmación es forward/TERMINAL.

**Lote 2 (2026-12-09), medido:** IBS-ES/YM (0,20 y 0,10), IBS10-RTY, canasta IBS, TT-NQ, TT-YM, Go Long, Friday-Monday, RSI+EMA, TJR,
FU Retest, Donchian oro, ATR Expansion oro (DESC; REP de las 7 nominadas). Ver `RESULTADO_LOTE2.md`.
**Lote 2, no medido:** JP225 y canasta oficial (sin datos), DE40 ×2, USDJPY ×2; paridad de TJR/FU Retest con la plataforma.
- 2026-12-09 MEDIDO: mesetas, permutación de signo y MC de IBS-NQ, Donchian-GC, TT-NQ (RESULTADO_ROBUSTEZ.md).
- 2026-12-10 MEDIDO: IBS10 en GC (+0,10, p 0,13) y 6E (−0,05); ninguno nominado.
- 2026-12-10 MEDIDO: IBS día completo, salidas 0,90 y día siguiente, 5 activos (RESULTADO_IBS_DIA_COMPLETO.md).
- RB-DE40: MEDIDO 2026-12-11, DESC +0,057 R (supera placebo de hora), REP +0,022 SIN_POTENCIA. DRB-USDJPY: REFUTADA por placebo. Ver RESULTADO_RB_DE40_DRB.md.
- Robustez sin forward (2026-12-11): MESETA en ambas, permutación p ≈ 0,02, pero Bonferroni 0,57 (DE40) y potencia del HOLDOUT A5 0,15–0,16: no confirmables sin datos nuevos. Ver ../usdjpy_ruptura3h_20261211/RESULTADO_ROBUSTEZ.md.
