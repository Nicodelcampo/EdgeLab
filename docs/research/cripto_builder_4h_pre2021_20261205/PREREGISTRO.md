# CRIPTO_BUILDER_4H_PRE2021: Validación Pre-Muestra `4H` (`2018–2020`) + Control *Short-Squeeze* (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF3. Evalúa congelado (`0` re-optimización) el ensamble `H4_ENS_FAMILIA_NET` (`47,89% H4_CM4_42b_S12 + 52,11% H4_XSMOM_CNT_42b_S12`) en la muestra externa virgen Binance Spot `4H` (`2018-05-01 → 2020-12-31`, `32` meses, cero solape con `2021–2026`) y mide el control causal de *short-squeeze* en `DESC+REP` `2021–2026` (`HOLDOUT A5` `18m` aún SELLADO). **Pruebas:** `1` (`H4_ENS_FAMILIA_NET` `L/S 32m`, alfa `0,05`).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): enfatizar Opción A (pre-muestra `4H` + squeeze) antes de abrir `HOLDOUT A5`.

Cambio respecto a falla previa: ataca específicamente el pico de riesgo corto intradía (`max_squeeze_usd = -$3,821` en `4H` vs `-$1,563` en `1D` de `CRIPTO_BUILDER_FLUJO_4H`), evita la fragilidad post-margen de `OFI1` (`-0,35`) y verifica fuera de época (`2018–2020`) si el marco `4H` tiene ventaja real antes de combinarlo con `1D` en `HOLDOUT A5`.

Antecedentes:
- `python tools/antecedentes.py "cripto 4h pre muestra spot 2018 2020 short squeeze" --familia CRIPTO_BUILDER_4H_PRE2021`
- `docs/research/cripto_builder_4h_20261205/RESULTADO.md` (`H4_ENS_FAMILIA_NET` `DR 1,30`, `corr 1D = 0,401`, `max_squeeze = -$3,821`).
- `docs/research/cripto_builder_v2_pre2021_20261205/RESULTADO.md` (`V2_ENS_FAMILIA_NET` `1D` confirmó en Spot `2018–2020` con `1,37`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K28: usa `edgelab/cripto_simulador.py` (calibrado K28 para `1D` y `4H`) + `_pnl` en Spot `2018–2020` (`20 bps RT` + estrés `40 bps`).
- K36: `aplicar_control_squeeze_4h` verificado por prefijo y neutralidad USD en `tests/research/test_cripto_fase_a_b_c.py`.
- K51/K32: pre-registro committeado antes de contar `1` prueba en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` (`18m`) todavía intacto hasta Fase B.

Potencia previa: `32` meses externos Spot `4H` (`SE ≈ 0,61`, MDE `80% ≈ 1,52`), complementario al test `1D` previo para decidir si congelamos el combo `50% 1D + 50% 4H` antes de abrir `HOLDOUT A5`.

Diagnóstico de mecanismo: cero grilla (`1` regla congelada `H4_ENS_FAMILIA_NET` en `2018–2020` con y sin control `aplicar_control_squeeze_4h`), reportando `L/S 32m`, `40 bps`, `L_only exceso 32m`, `Post-Margen 17m (2019-08+)` y reducción de `max_squeeze_usd` en `2021–2026 DESC+REP`.

## Justificación económica
La combinación `4H` de eficiencia direccional con actividad (`CM4_42b`) y momentum ponderado por trades (`XSMOM_CNT_42b`) mostró `corr = 0,401` frente a `1D`. Validar si su señal sobrevive en barras `4H` de `2018–2020` y si un tope causal en cortos individuales (`-0,125`) más *vol-targeting* reduce el riesgo de *short-squeeze* determina objetivamente si el combo `1D + 4H` es superior a `1D` puro.

## Cómo podría refutarse
- `H4_ENS_FAMILIA_NET` resulta negativa o `p > 0,05` en Spot `4H` `2018–2020`, o pierde exceso en pata larga (`L_only <= 0`), o colapsa tras `2019-08`.
- El control de *short-squeeze* en `DESC+REP 2021–2026` no reduce `max_squeeze_usd` o destruye el Sharpe por debajo de `1,10`.
