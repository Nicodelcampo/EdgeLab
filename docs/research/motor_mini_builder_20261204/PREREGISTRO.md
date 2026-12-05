# MOTOR_MINI_BUILDER: ¿el Mini-Builder de Kaggle genera reglas que superan al azar fuera de muestra? (pre-registro, 2026-12-04)

Estado: PRE-REGISTRO — EF4 (confirmación del proceso Mini-Builder como motor), lectura única en los meses **REP** de A5 de `2008-01 → 2025-07` en futuros `NQ, ES, YM` (`M1NT8`). Familia nueva `MOTOR_MINI_BUILDER` (padre `MINI_BUILDER`). **Pruebas:** 1 (combinada Fisher entre los 3 índices).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Diseño base: `docs/research/motor_builder_20261204/MINI_BUILDER_COMO_MOTOR.md`.

Cambio respecto a falla previa: `mini_builder_m1nt8_nq_v2` probó las `6,930` combinaciones de forma individual contra placebo con tendencia y obtuvo `0/6,930` sobrevivientes bajo FDR `q <= 0.10`. Como advirtió el análisis de proceso, una ventaja moderada a nivel motor queda ahogada al exigir `q_fdr <= 0.10` por regla entre `6,930` hipótesis. Acá la unidad no es la regla suelta sino **la corrida del motor** (`Top-K = 30` elegidas en `DESC`), comparada contra `39` corridas nulas idénticas sobre series sintéticas por bloques de 5 días completos (`generar_precio_nulo_bloques_dias`), evaluando todas las reglas elegidas (reales y nulas) en los meses **REP** reales con el simulador calibrado K28 en unidades `R` y fricción canónica.

Antecedentes:
- `docs/research/mini_builder_m1nt8_nq_v2/MINI_BUILDER_RESULTADOS.md` (y `F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO`).
- `docs/research/motor_builder_20261204/PREREGISTRO.md` y `docs/research/motor_builder_20261204/MINI_BUILDER_COMO_MOTOR.md`.
- `tools/kaggle_mini_builder/run_motor_mini_builder.py` y `tools/kaggle_mini_builder/fase2_cpu_numba.py` (calibrado K28 contra `ejecucion.py`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — aplican K1–K56:
- K34: costos canónicos de `edgelab/costos.py` (`NQ = 0.90`, `ES = 0.65`, `YM = 2.50` puntos RT).
- K28: Fase 2 `simular_estado_cpu` calibrada en `R` con `test_K28_calibracion_fase2_vs_caminata_y_ejecucion`.
- Meses `REP` de `NQ, ES, YM`: jamás mirados en `mini_builder` (`v1` y `v2` usaron únicamente `DESC`); `HOLDOUT >= 2025-08-01` intocable.

Potencia previa: Con `tools/potencia_previa.py` / `holdout_ventanas.plan_potencia` sobre la corrida `v2` de `NQ` (`DESC`, `n_mediana = 914` trades en `DESC` → ~365 trades/regla en `REP`), una sola regla o un solo índice alcanza potencia ~0.51–0.67 para `efecto = +0.06..+0.095 R` (insuficiente en `NQ` solo). Combinando **`NQ + ES + YM`** (`n_eff >= 2,200` operaciones equivalentes entre los 3 índices con `K = 30` y Fisher sobre 39 nulas por índice, `p_min = 1/40 = 0.025`), la potencia combinada supera `0.80`.

Diagnóstico de mecanismo: El motor es exactamente la grilla fija de `6,930` combos (`catalogo_bloques.json`) + `5` placebos internos `circular_con_tendencia` + selección `Top-K = 30` en `DESC` por `(pctl_nulo, delta_t, t_real)` con `ops/mes >= 2.0`. Cada corrida (1 real + 39 nulas por índice) se evalúa luego en `REP` real con `Trailing 2 ATR` (`sl_atr=2.0, trail_atr=2.0, max_barras=48`).

- **Justificación económica:** Control cruzado independiente respecto a `MOTOR_BUILDER` (SQX): evalúa si la búsqueda sistemática por bloques causales sobre datos reales extrae estructura con expectativa positiva neta fuera de muestra frente al mismo buscador corriendo sobre series sintéticas por bloques de 5 días.
- **Cómo podría refutarse:** (a) Si la mediana de `R/op` en `REP` de las `K = 30` reglas elegidas sobre `REAL` cae dentro de las `39` corridas nulas en `NQ, ES, YM` (`p_Fisher > 0.05`); (b) si la mediana neta real en `REP` es `<= 0 R/op`.
