# ATH-PLANTILLAS: medido y no medido

Estado: VIGENTE (2026-12-09).

**Medido:** IBS en NQ (DESC + REP, PISTA_VIVA), ATR-oro en GC (DESC, SIN_EVIDENCIA); placebos de exposición, períodos, crisis, costos base
y adverso; reglas literales de la revisión 1 de cada plantilla.

**No medido:**
- RB-USDJPY (rango 03:00–06:00 servidor): faltan velas Dukascopy 2016–2022 (2023+ está en Kaggle).
- TT-DE40: sin datos de DAX (DEUIDXEUR o FDAX).
- Paridad contra la plataforma en CFD (USATECH 2023+, XAUUSD 2022-07+): fechas de operación, target-free.
- Las mismas reglas en el CFD con swap, y en ES/YM/RTY (transferencia); variantes (umbral, salida, stop por ATR, filtros).
- HOLDOUT A5 de estas 4 reglas: gastado (se vio en la plataforma); la confirmación es forward/TERMINAL.

**Lote 2 (2026-12-09), medido:** IBS-ES/YM (0,20 y 0,10), IBS10-RTY, canasta IBS, TT-NQ, TT-YM, Go Long, Friday-Monday, RSI+EMA, TJR,
FU Retest, Donchian oro, ATR Expansion oro (DESC; REP de las 7 nominadas). Ver `RESULTADO_LOTE2.md`.
**Lote 2, no medido:** JP225 y canasta oficial (sin datos), DE40 ×2, USDJPY ×2; paridad de TJR/FU Retest con la plataforma.
- 2026-12-09 MEDIDO: mesetas, permutación de signo y MC de IBS-NQ, Donchian-GC, TT-NQ (RESULTADO_ROBUSTEZ.md).
- 2026-12-10 MEDIDO: IBS10 en GC (+0,10, p 0,13) y 6E (−0,05); ninguno nominado.
- 2026-12-10 MEDIDO: IBS día completo, salidas 0,90 y día siguiente, 5 activos (RESULTADO_IBS_DIA_COMPLETO.md).
