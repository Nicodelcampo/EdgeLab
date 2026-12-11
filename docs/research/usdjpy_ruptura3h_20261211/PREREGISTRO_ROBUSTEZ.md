# Rupturas vivas (RB-DE40, USDJPY-RUPTURA-3H): confianza sin forward (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO. Diagnóstico: no cambia ninguna regla. Pedido de Nico: «aplicá las herramientas para confirmar o descartar sin forward».
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Familias: `ATH_PLANTILLAS` (RB-DE40) y
`USDJPY_RUPTURA_3H`. Etapa: diagnóstico de robustez (EF2/EF3) + plan de potencia del HOLDOUT A5 (no se abre acá).
Herramienta: `tools/robustez_rupturas.py`. Se cuentan las celdas de las mesetas (18 + 9 = 27).

Antecedentes: «meseta permutación montecarlo stouffer potencia holdout» — CONFIANZA_SIN_MAS_DATOS.md y RESULTADO_ROBUSTEZ.md (ATH, 2026-12-09).
Cambio respecto a falla previa: las candidatas de ATH eran de ~2 ops/mes (sin potencia en ningún holdout); éstas son de 20–210 ops/mes.
Potencia previa: HOLDOUT A5 intacto en 2016–2026-09: 33 meses (USDJPY) y 27 meses con dato del DAX (2018+).
Diagnóstico de mecanismo: mesetas (vecindad de la regla) y permutación de signo por mes.
Frecuencia: RB-DE40 ≈ 20 ops/mes; USDJPY ≈ 210 ops/mes (correlacionadas por día: toda la inferencia es por mes).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4: sin selección; superficie completa; K60 sólo DESC/REP.
K68: excluye.
Pregunta 1: no aplica (diagnóstico; decide el HOLDOUT A5 si el plan de potencia lo permite).
Pregunta 2: no aplica (los placebos de hora ya respondieron).

## Herramientas
1. **Stouffer DESC+REP con Bonferroni** (RB-DE40; multiplicidad = 20 pruebas de ATH_PLANTILLAS). USDJPY: sólo REP (DESC es el origen
   de la idea).
2. **Mesetas en DESC:** RB-DE40 inicio del rango {07, 08, 09} servidor × largo {2, 3, 4} h × cierre {17, 18} = 18; USDJPY canasta
   largo {2, 3, 4} h × duración de órdenes {8, 12, 16} h = 9. MESETA si ≥ 70 % de celdas con R neto > 0; PICO si < 50 %.
3. **Permutación de signo por mes** (10.000) y **Monte Carlo por bloques de mes** (MDD en R, racha, prob. de 12 meses negativos), DESC+REP.
4. **Plan de potencia del HOLDOUT A5** (`holdout_ventanas.plan_potencia`, en unidades de mes): efecto = mitad del de desarrollo
   (encogimiento), sd mensual de DESC+REP, N = meses HOLDOUT con dato. Si potencia ≥ 0,80, se propone la apertura con acta aparte.

## Justificación económica y cómo podría refutarse
Una prima real de ruptura no depende de la hora exacta ni del largo exacto del rango: PICO o < 50 % de celdas positivas refuta la
robustez; permutación p ≥ 0,10 indica que el positivo mensual no se distingue de signo al azar.
