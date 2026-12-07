# Acta — Apertura de P&L de U1-CRUZADO hasta 2026-12-06 (2026-12-07)

Estado: VIGENTE — pedido explícito de Nico (2026-12-07): «aunque no haya n suficiente cuando terminan de descargarse los datos pasalos a parquet y subilos a kaggle... quise decir que si calculemos el p&l y que luego determinamos que probabilidad hay de que el resultado sea azar si es positivo».
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Etapa EF5 (apertura de holdout extendido).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0 (estado, factores, linajes), §1 (North Star, holdout sellado A4), §2 (costos canónicos, causalidad), §5 (conteo global K32/K51, apertura).
Antecedentes: `docs/research/areas_expansion_20261022/u1/ACTA_HOLDOUT_CAUSAL_U1_CRUZADO_20261102.md`, `docs/research/areas_expansion_20261022/u1/ACTA_CONTEO_CONFIRMACION_U1_CRUZADO_20261206.md`, `docs/research/canasta_7_20261030/holdout_en_r/HOLDOUT_EN_R_20261102.md`.
Potencia previa: ~72 señales acumuladas desde 2026-10-23 (~83 desde 2026-10-01); con N ≈ 70–83 y desviación típica ~45 pts/op en NQ (tope 3x), error estándar ≈ 5 pts/op; efecto mínimo detectable al 80 % de potencia (unilateral α = 0,05) ≈ 12,5 pts/op.
Diagnóstico de mecanismo: no aplica — regla congelada U1-CRUZADO (E1A/T3/S3, tope 3x), sin grilla nueva ni ajuste de parámetros.
Cambio respecto a falla previa: es la misma regla congelada U1-CRUZADO en extensión temporal real de holdout (2026-10-01 a 2026-12-06), autorizada expresamente por el investigador antes de mirar el P&L posterior a 2026-10-30.

## Regla y código congelados
- Regla congelada de `edgelab/research/u1_cruzado_papel.py` (`OPERAR`): señal U1 sobre `DK:USATECHIDXUSD` (`N >= 3` zonas LUX-IMB en 40 pts, `A/H >= 8`, regreso al 75 %), ejecución en futuro `NQ` con la base trasladada en el tick siguiente (`E1A/T3/S3`), tope `3x` la distancia al objetivo, fricción canónica de `NQ` (`1,5455` pts).
- Datos: dataset sellado `nicolasbuttaro/edgelab-holdout-sellado` (`2026-10-01` → `2026-12-06`), sin mezcla de desarrollo.

## Pruebas declaradas antes de mirar el P&L
1. **Principal (`k = 1`):** media neta en puntos de `NQ` > 0 sobre la ventana completa `2026-10-01..2026-12-06` y sobre el tramo nuevo no mirado (`>= 2026-10-31`). Se reporta `p` unilateral por bootstrap de sesiones (`resumen_sesiones`), probabilidad exacta de azar por permutación/sign-flip de sesiones, e-proceso `MonitorCandidato` (cotas `[-655, +735]`) y curva en `R`.

## Justificación económica y cómo podría refutarse
- **Justificación económica:** áreas de desequilibrio en `USATECH` capturan reacción institucional trasladada al futuro `NQ` con límite estructural de pérdida `3x`.
- **Cómo podría refutarse:** media neta ≤ 0 o `p` unilateral > 0,05 / e-futilidad favorable al nulo en la extensión sellada hasta `2026-12-06`.
