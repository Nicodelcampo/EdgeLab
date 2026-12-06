# METASIMU_FUTUROS_D1_CONECTADO: MetaSimu en 14 futuros D1 puros (0 H1) + SQX STOP D1 + AlgoCloud SCORES (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF3 (desarrollo en DESC+REP de A5, orígenes 2010–2025; HOLDOUT A5 y TERMINAL sin leer). Familia nueva `METASIMU_FUTUROS_D1_CONECTADO` (padres `METASIMU_FUTUROS`, `MOTOR_V3`). **Pruebas:** 1.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): conectar los módulos útiles sin mandar a forward prematuro, validando sobre lo ya existente y aprovechando los hallazgos de SQX y AlgoCloud `SCORES`.

Cambio respecto a falla previa:
- En `METASIMU_FUTUROS` (`NO_CONCLUYENTE`, Sharpe `0,15`, `t = 0,51`), el 50 % del universo eran reglas H1 genéricas con Sharpe mediano neto de `-0,61` a `-2,52` por fricción, y no había ni scores cross-sectional de AlgoCloud ni rupturas STOP de SQX ni el bloque TOM corregido.
- Acá se elimina por completo el pool H1 (`h1=False`) y se incorporan 4 reglas `SQX STOP D1` (`BB+HL`, `KC+ATR+MACD`, `NR7_BO`, `RANGE_BO`), `MB_TOM_VENTANA` y 4 scores cross-sectional de AlgoCloud (`ROC`, `-RSI`, `LinReg Slope`, `Rel Strength`) sobre 14 futuros CME ajustados por roll (K68), evitando duplicar `IBS` (`test_metasimu_futuros_d1_no_duplica_ibs`).

Antecedentes:
- `docs/research/metasimu_futuros_20261205/RESULTADO.md` (`METASIMU_FUTUROS`: V3-T `0,15`, H1 destruido por costos).
- `docs/research/motor_v3_20261130/RESULTADO.md` (`MOTOR_V3`).
- `docs/research/motor_builder_20261204/ANATOMIA_SQX_ALGOCLOUD_Y_BLUEPRINT_V3.md`.
- `F-METASIMU-FUTUROS-SIN-MATERIA-PRIMA` (`FACTORES.jsonl`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K68: roll ajustado (`roll_nt8.ajustar`, modo razón) en los 14 futuros CME.
- K66: futuros ya en exceso de caja; no se resta tasa.
- K33: costos estimados declarados explícitamente abajo (`EMD, ZN, ZB, SI, HG, CL, NG`).
- K34: costos canónicos de `edgelab/costos.py` sobre precio real sin ajustar.
- K60: sólo DESC+REP (`mascara_dr_fechas_v2`); HOLDOUT A5 y TERMINAL sellados en NaN.
- K28: mismo `motor_v2.backtest_single_v2` y `backtest_weights_matrix_v2`.
- K67: cartera del motor `K = 10` con topes `V3-T`.

## Qué se corre
- **Universo:** `ES, NQ, YM, RTY, EMD, ZN, ZB, 6E, 6B, GC, SI, HG, CL, NG` exclusivamente en **D1 de sesión CME** (`h1=False`, `2006-01-03 → 2026-09-30`, máscara `DESC+REP`).
- **Costos estimados permitidos (K33):** `EMD, ZN, ZB, SI, HG, CL, NG`.
- **Herramienta:** `python tools/metasimu_futuros_d1_conectado.py construir|correr` (módulos `edgelab/metasimu/bloques_transferidos.py` + `edgelab/bloques_registro.py`).
- **Selección:** cada origen anual `y = 2010..2025` sobre `DESC+REP` anterior a `y-01-01`; `K = 10`, pesos iguales, regeneración anual.
  - **V3-T (prueba única):** Top-10 por `t`, máximo `<= 2` por serie y `<= 4` por arquetipo.
  - **V2_ref (descriptivo):** Top-10 sin topes.

## Cómo se lee (decidido antes)
- **`t` de `V3-T` ≥ 1,645** (una cola `p <= 0,05`): `MOTOR_D1_CONECTADO_FUNCIONA` — pasa a evaluación confirmatoria posterior sin cambiar parámetros.
- **`Sharpe > 0` con `t < 1,645`:** `NO_CONCLUYENTE`.
- **`Sharpe <= 0`:** `NO_FUNCIONA` — las primas D1 y `SCORES` cross-sectional de futuros tampoco alcanzan para sostener el selector por sí solos.

Potencia previa: 16 orígenes anuales (`2010–2025`), `≈ 144` meses `DESC+REP`, error estándar del Sharpe anual `√(12/144) ≈ 0,29`, efecto mínimo detectable con potencia `0,8` `≈ 0,72` de Sharpe anual.

Diagnóstico de mecanismo: sin grilla ni hiperparámetros a elegir; una sola variante primaria `V3-T` y una referencia `V2_ref`. Se reportan `Sharpe`, `t`, `timing_sh`/`timing_t`, activos y clases distintas por origen, episodios por año `2010–2025`, cartera 2026 y Sharpe neto mediano por familia (`D1_BASE`, `SQX_STOP_D1`, `MB_TOM_VENTANA`, `XSEC_ALGOCLOUD`).

## Justificación económica
Eliminar el pool H1 destruido por fricción en futuros evita que el selector desperdicie cupos o ruido intradía y concentra la capacidad en D1 puro (`SQX STOP D1` sobre compresión/expansión + `AlgoCloud SCORES` cross-sectional entre 5 clases ortogonales + `MB_TOM_VENTANA`), maximizando la relación señal/costo y el `N` efectivo entre clases.

## Cómo podría refutarse
- `V3-T` obtiene `Sharpe <= 0` o no supera ni siquiera a `METASIMU_FUTUROS` (`0,15`) pese a remover H1 e incorporar `SQX STOP D1` y `AlgoCloud SCORES`.
- Las familias transferidas (`SQX_STOP_D1`, `XSEC_ALGOCLOUD`) quedan en Sharpe neto mediano negativo o no son elegidas nunca por el selector.
