# CRIPTO_BUILDER_V2_PRE2021: Validación Pre-Muestra Spot (`2018–2020`) + Calibración Intradía `15m` (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF3. Evalúa congelado (`0` re-optimización) el ensamble `V2_ENS_FAMILIA_NET` de `CRIPTO_BUILDER_FLUJO_V2` (`50,1% F2_CM4_EFF_CNT14_S5 + 49,9% F3_XSMOM_CNT14_S10`) en la muestra externa virgen Binance Spot (`2018-05-01 → 2020-12-31`, `32` meses, cero solape con `2021–2026`) y calibra empíricamente el simulador `Post-Only` con velas `15m` de `DESC+REP` (`HOLDOUT A5` `18m` y `>= 2026-10-01` estrictamente SELLADOS). **Pruebas:** `1` (`V2_ENS_FAMILIA_NET` en `2018-05..2020-12`, alfa `0,05`).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

Cambio respecto a falla previa: corrige las limitaciones detectadas en `CRIPTO-OFI-PRE-2017-2020` (donde `OFI1` cayó a `-0,35` al exigir margen `2019-08+`) y en `edgelab/cripto_simulador.py` v1 (donde velas diarias sobrestimaban `~98,5%` de llenado `Post-Only`), midiendo sin ajustar ningún peso si `V2_ENS_FAMILIA_NET` (con `F2_CM4` + `F3_XSMOM_CNT14`) resiste `32m` pre-2021 incluyendo `L_only` exceso sobre el universo PIT y `2019-08+` operable con margen, y re-midiendo `2021–2026 DESC+REP` con parámetros `60m` calibrados en `15m` reales.

Antecedentes:
- `python tools/antecedentes.py "cripto pre muestra spot 2018 2020 calibracion 15m post only" --familia CRIPTO_BUILDER_V2_PRE2021`
- `docs/research/cripto_builder_v2_20261205/RESULTADO.md` (`V2_ENS_FAMILIA_NET` `DESC` `1,46`, `REP` `1,80`, `DR` `1,51`, `t=3,11`).
- `docs/research/cripto_ofi_pre_2017_2020_20261128/RESULTADO.md` (Spot `2018-05..2020-12`, auditoría long-only y margen).
- `docs/research/cripto_builder_flujo_20261205/BROKERS_Y_ORDENES_LIMITE.md` (`F-SELECCION-ADVERSA-PASIVA`, protocolos `Post-Only` + `TWAP`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K28: presets `*_po_60m` calibrados en `tests/research/test_cripto_ejecucion_intradia.py` (`0` alfa fantasma).
- K34: Spot `2018–2020` a `20 bps RT`; `2021–2026 DESC+REP` calibrado con datos reales `15m` (`binance_bnb_po_60m`, `hyperliquid_po_60m`, `lighter_po_60m`, `binance_taker`).
- K51/K32: pre-registro committeado antes de contar `1` prueba en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` (`18m`) sigue sellado.

Potencia previa: muestra virgen externa de `32` meses (`SE ≈ 0,61`, MDE `80% ≈ 1,52`); diseñada para aportar confirmación independiente pre-futuros (`2018–2020`) antes de decidir apertura de `HOLDOUT A5` (`18m`, lo que daría `N_ext = 50m`). En el sub-tramo con margen (`17m`, `2019-08..2020-12`, MDE `≈ 2,1`) se reporta con transparencia como diagnóstico de operabilidad L/S.

Diagnóstico de mecanismo: cero grilla (`1` regla congelada `V2_ENS_FAMILIA_NET` con `Signal Netting`), evaluada en Spot `2018-05..2020-12` (`L/S` `32m`, `L_only` exceso sobre universo `1/vol` `32m`, `LS_post_margen` `17m` y desglose de `F2_CM4` y `F3_XSMOM_CNT14`) + auditoría descriptiva de fills `15m/30m/60m/4h` en `2024–2025 DESC+REP` y su impacto en el simulador K28.

## Justificación económica
Si `V2_ENS_FAMILIA_NET` captura descubrimiento de precio real (`eficiencia direccional * aceleración de trades` y `momentum * aceleración de trades`), debe generar valor tanto en la muestra virgen de Binance Spot `2018–2020` (un régimen de mercado cripto distinto y previo a los perpetuos `top-20`) como con costos realistas calibrados en barras de `15m` en lugar de suposiciones optimistas diarias.

## Cómo podría refutarse
- En `2018-05..2020-12` (`32m`), `V2_ENS_FAMILIA_NET` resulta negativo o falla en exceso de la pata compradora (`L_only - Universo <= 0`) o colapsa en el sub-período con margen `2019-08+`.
- Al reemplazar los fills diarios `Post-Only` por la tasa empírica medida en velas de `15m` (`60m` + selección adversa real), desaparece el ahorro respecto a `binance_taker`.
