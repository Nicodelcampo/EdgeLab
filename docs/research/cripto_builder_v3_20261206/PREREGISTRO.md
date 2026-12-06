# CRIPTO_BUILDER_V3: Cripto Builder v3 (`CM4 + XSMOM + AroonOsc + -NATR20`) con Signal Netting en `1D + 4H` y Spot 2018–2020 (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — EF2/EF3. Evalúa estrictamente `DESC` (`39m`) y `REP` (`12m`) sobre `226` perpetuos Binance USDT-M PIT (`2021-01 → 2026-09`) y la muestra externa virgen Spot (`2018-05 → 2020-12`, `32m`); **`HOLDOUT A5` (`18m`) y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos)**. Familia nueva `CRIPTO_BUILDER_V3` (padres `CRIPTO_BUILDER_FLUJO_V2`, `CRIPTO_BUILDER_FLUJO_4H`, `ALGOCLOUD_SCORES_CRIPTO`). **Pruebas:** `3` (`V3_1D_AROON_NATR_NET`, `V3_4H_AROON_SQZ_NET`, `V3_COMBO_1D_4H`) en `binance_taker`, BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): avanzar en la mejora de rentabilidad real integrando `AroonOsc(25)` y `-NATR(20)` en `Cripto v3 (1D+4H)` con `Signal Netting` y validación `Spot 2018–2020`.

Cambio respecto a falla previa: corrige las fallas de v1 (`CRIPTO_BUILDER_FLUJO`: inversión de signo en z-scores y suma sin neteo), descarta los bloques `SCORES` estériles o sobreajustados en cripto (`-RSI2` DR `-0,98` y OI semanal `0/5` en `CRIPTO_OI_POSICIONAMIENTO`), y neutraliza el `Shift=0` de `AWCloud` aplicando desplazamiento estricto `t-1`:
- Integra únicamente **pesos ya validados en su arquetipo económico** (`CM4`, `XSMOM`, `AC_S3_AROON_OSC25` confirmado en `ALGOCLOUD_SCORES_CRIPTO` y el estabilizador de baja volatilidad `-NATR20` de correlación `-0,195`) mediante **`Signal Netting` previo al simulador K28** tanto en `1D` como en `4H`, con pesos congelados sin re-optimización sobre `REP` ni `Spot 2018–2020`.

Antecedentes:
- `python tools/antecedentes.py "cripto builder v3 aroon natr signal netting 4h pre2021" --familia CRIPTO_BUILDER_V3`
- `docs/research/cripto_builder_v2_20261205/RESULTADO.md` (`V2_ENS_FAMILIA_NET` DR Sharpe `1,51`, `t = 3,11`).
- `docs/research/cripto_builder_4h_pre2021_20261205/RESULTADO.md` (`H4_ENS_SQUEEZE_CTRL` Spot `4H` `2,96`).
- `docs/research/algocloud_scores_cripto_20261206/RESULTADO.md` (`AC_S3_AROON_OSC25` CONFIRMA `DR 1,22`, mejora `V2_ENS` a `1,54` sin netting; `AC_S5_NEG_NATR20` corr `-0,195` también sube `+0,030`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K28: evalúa en `edgelab/cripto_simulador.py::simular_cartera_cripto` registrado en `config/simuladores_baseline.json` (sin simulador nuevo).
- K34/K36: perfiles `binance_taker`, `binance_bnb_po_60m`, `lighter_po_60m`, `stress_40bps` y curva `$10k..$2M`; causalidad estricta por prefijo y neutralidad USD verificadas en `pytest`.
- K51/K32: pre-registro committeado antes de contar `3` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` (`18m`) y `>= 2026-10-01` sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. Sobre `51m` útiles (`DESC 39m + REP 12m`), `SE = sqrt(12 / 51) ≈ 0,485`, MDE (`80%` potencia, `m = 3` BH) `≈ 1,30` de Sharpe neto; en `Spot 2018–2020 (32m)`, `SE ≈ 0,612`, MDE `≈ 1,52`.

Diagnóstico de mecanismo: cero grilla paramétrica (`3` ensambles congelados neteados sobre universo PIT `top-20`/`25` ex-TradFi, `k_side = 4`, `min_n = 10` en perps / `min_n = 8` en Spot, `max_w = 0,20`):
1. **`V3_1D_AROON_NATR_NET`**: `W_v3_1d = 0,30 * F2_CM4_EFF_CNT14_S5 + 0,30 * F3_XSMOM_CNT14_S10 + 0,25 * AC_S3_AROON_OSC25(S5) + 0,15 * AC_S5_NEG_NATR20(S5)` (diagnóstico sin `-NATR20`: `1/3-1/3-1/3`).
2. **`V3_4H_AROON_SQZ_NET`**: `W_v3_4h = (H4_CM4_42b_S12 + H4_XSMOM_CNT_42b_S12 + H4_AROON_42b_S12) / 3,0`, filtrado con `aplicar_control_squeeze_4h(..., max_w_short=0,125, target_vol_ann=0,35)`.
3. **`V3_COMBO_1D_4H`**: `50% V3_1D_AROON_NATR_NET + 50% V3_4H_AROON_SQZ_NET`, comparado contra el baseline congelado `V2_COMBO_1D_4H` en `DESC+REP 51m` y en **`Spot 2018–2020 (32m, 1D + 4H)`**.

Criterio de confirmación (`CONFIRMA`):
- `V3_COMBO_1D_4H` logra `q_BH <= 0,10` en `DESC+REP 51m` (`binance_taker`), supera o mejora `V2_COMBO_1D_4H` en Sharpe **o** Calmar/MDD en `DESC+REP 51m`, **Y** confirma en la muestra externa `Spot 2018–2020` (`32m`, `L/S Sharpe >= 1,0`, `t >= 1,65`).

## Justificación económica
Combinar con `Signal Netting` tres fuentes con distinta sensibilidad temporal —eficiencia de flujo (`CM4`), momentum ajustado por actividad (`XSMOM × conteo`) y **recencia ordinal de extremos (`AroonOsc`)**— más un amortiguador defensivo de baja volatilidad (`-NATR20`) reduce rotación cruzada en activos opuestos y amortigua la exposición a rupturas violentas en ambos horizontes (`1D` y `4H`).

## Cómo podría refutarse
- `V3_COMBO_1D_4H` no supera `q_BH <= 0,10` en `binance_taker`, o degrada tanto Sharpe como Calmar/MDD frente a `V2_COMBO_1D_4H` en `DESC+REP`.
- El agregado de `AroonOsc` o `-NATR20` colapsa en la muestra externa `Spot 2018–2020` (`L/S Sharpe < 1,0` o `t < 1,65`).
