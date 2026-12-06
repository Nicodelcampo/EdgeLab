# CRIPTO_HIBRIDO_V31D_V24H: Híbrido `50% V3_1D + 50% V2_4H` con Re-Neutralización 1.00x y Calibración Empírica `Re-Peg 15m` (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — EF3. Evalúa estrictamente `DESC` (`39m`) y `REP` (`12m`) sobre `226` perpetuos Binance USDT-M PIT (`2021-01 → 2026-09`) y la muestra externa virgen Spot (`2018-05 → 2020-12`, `32m`); **`HOLDOUT A5` (`18m`) y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos)**. Familia nueva `CRIPTO_HIBRIDO_V31D_V24H` (padres `CRIPTO_BUILDER_V3`, `CRIPTO_BUILDER_FLUJO_4H`, `CRIPTO_BUILDER_FLUJO_V2`). **Pruebas:** `1` (`HIBRIDO_50_50` vs `V2_COMBO_UNIT` a paridad bruta `1,00x`).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): tras auditar limpiamente los datos de `1D`, `4H`, `Spot` y `15m`, construir el combo híbrido `50% V3_1D_AROON_NATR_NET (bruto 1,00x + re-neutralización post-stagger) + 50% V2_4H_SQZ_BASE` y calibrar `Re-Peg 15m` real tanto en aperturas `1D` como `4H`.

Cambio respecto a falla previa: resuelve exactamente los 3 hallazgos detectados en la auditoría forense y en campañas previas (`CRIPTO_BUILDER_FLUJO` v1, `CRIPTO_OI_POSICIONAMIENTO` y `CRIPTO_BUILDER_V3` en `4H`):
- (1) Elimina la dilución detectada en `4H` al introducir `Aroon(42b)` conservando `V2_4H_SQZ_BASE` (`DR 1,19`, Spot `2,96`) y elevando sólo la pata `1D` a `V3_1D_AROON_NATR_NET` (`DR 1,63`, `1,69` a bruto `1,00x`).
- (2) Corrige el desbalance neto puntual tras `_stagger_weights` y equipara la exposición bruta (`bruto_objetivo = 1,00`) mediante `reneutralizar_y_escalar_pesos` causal (`|sum(w)| < 1e-6`), preservando en `4H` el tope de short-squeeze `<= 0,125` y el escalado dinámico de volatilidad.
- (3) Reemplaza la penalidad sintética genérica de `po_60m` (`~34–37 bps RT`) por calibración empírica medida directamente sobre las barras reales `15m` (`2024–2025 DESC+REP`) tanto en aperturas `1D` (`00:00 UTC`) como en las `6` aperturas `4H` (`00/04/08/12/16/20 UTC`).

Antecedentes:
- `python tools/antecedentes.py "cripto hibrido v3 1d v2 4h repeg 15m reneutralizacion" --familia CRIPTO_HIBRIDO_V31D_V24H`
- `docs/research/cripto_builder_v3_20261206/RESULTADO.md` (`V3_1D_AROON_NATR_NET` `DR 1,63`, Spot `1,45`; `V2_4H_SQZ_BASE` `DR 1,19`, Spot `2,96`).
- `docs/research/cripto_builder_4h_20261205/RESULTADO.md` (`auditar_repeg_postonly_15m` `1D` `cap 25 bps`: `13,34 bps RT` Binance BNB / `10,05 bps RT` Lighter).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K28: evalúa exclusivamente mediante `edgelab/cripto_simulador.py::simular_cartera_cripto` registrado en `config/simuladores_baseline.json` (sin simulador nuevo).
- K34/K36: `binance_taker`, `binance_bnb_repeg15m`, `lighter_repeg15m`, `stress_40bps`, estrés `F = 0` y `no_clip`, curva `$10k..$2M`, causalidad estricta por prefijo y `|net_w| < 1e-5` verificados en `pytest`.
- K51/K32: pre-registro committeado antes de contar `1` prueba en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` (`18m`) y `>= 2026-10-01` sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. Sobre `51m` útiles (`DESC 39m + REP 12m`), `SE = sqrt(12 / 51) ≈ 0,485`, MDE (`80%` potencia, prueba única unilateral) `≈ 1,21` de Sharpe neto; en `Spot 2018–2020 (32m)`, `SE ≈ 0,612`, MDE `≈ 1,52`.

Diagnóstico de mecanismo: cero grilla paramétrica (`1` arquitectura híbrida congelada a paridad bruta `1,00x` con re-neutralización post-stagger):
1. Pata `1D` (`50%`): `V3_1D_AROON_NATR_NET` (`0,30*CM4 + 0,30*XSMOM + 0,25*AroonOsc25 + 0,15*-NATR20`) con `reneutralizar_y_escalar_pesos(..., bruto_objetivo=1,0, max_w=0,20)`.
2. Pata `4H` (`50%`): `V2_4H_SQZ_BASE` (`0,4789*H4_CM4_42b + 0,5211*H4_XSMOM_42b`) con `reneutralizar_y_escalar_pesos(..., bruto_objetivo=1,0, max_w=0,20)` + `aplicar_control_squeeze_4h(..., max_w_short=0,125, target_vol_ann=0,35)` + `reneutralizar_y_escalar_pesos(..., bruto_objetivo=None, max_w=0,20, max_w_short=0,125)`.

Criterio de confirmación (`CONFIRMA`):
- `HIBRIDO_50_50` (`binance_taker`, `$10k`, `DESC+REP 51m`) supera a `V2_COMBO_UNIT` (baseline v2 a paridad bruta `1,00x`) en Sharpe **o** Calmar con `p_una_cola <= 0,01`, `|corr_diaria_BTC| < 0,10`, `max |net_w| < 1e-5` en `1D` y `4H`, **Y** confirma en **`Spot 2018–2020 (32m)`** (`L/S Sharpe >= 1,50`, `t >= 2,50`, positivo en los 3 años `2018`, `2019`, `2020`).

## Justificación económica
Acoplar `V3` en `1D` (donde `AroonOsc` y `-NATR20` demostraron mayor Sharpe, menor caída y `corr_BTC ≈ 0`) con `V2` en `4H` (donde el par `CM4 + XSMOM` conserva máxima persistencia sin dilución intradiaria) y calibrar ambos horizontes sobre la microestructura real de barras `15m` maximiza el Sharpe neto por unidad de riesgo y costo operativo.

## Cómo podría refutarse
- `HIBRIDO_50_50` no supera a `V2_COMBO_UNIT` ni en Sharpe ni en Calmar con `p_una_cola <= 0,01` en `DESC+REP 51m`.
- La calibración `Re-Peg 15m` sobre aperturas `4H` muestra un costo round-trip mayor al `binance_taker` (`13,5 bps`).
- La versión re-neutralizada pierde consistencia en `Spot 2018–2020` (`Sharpe < 1,50`, `t < 2,50`, o algún año negativo).
