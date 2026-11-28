# Pre-registro — CRIPTO_CM4_PRE_2017_2020: Confirmación Pre-Muestra de `CM4_Flow_Efficiency_14d` en Binance Spot (`2017-08 → 2020-12`)

Estado: PREREGISTRO — EF3 prueba pre-muestra congelada sobre `CRIPTO_CM4_PRE_2017_2020`. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8 (K32, K51 conteo previo, K60 muestra congelada pre-registrada sin excluir meses en cero post hoc, K62 esquema Spot Binance `klines/1d` col 7=`qvol`, 8=`count` ya cacheado localmente en `data/crypto_binance_spot_ofi_2017_2020/`, `< 2021-01-01`).
Antecedentes: «CM4 Flow Efficiency 14d spot 2017 2020» — familias parecidas: CRIPTO_MICROESTRUCTURA_PIT, CRIPTO_OFI_PRE_2017_2020, CRIPTO_ORDERFLOW_PIT; NO_REPETIR: F-CRIPTO-FUNDING-CARRY-PIT; evidencia previa: docs/research/cripto_microestructura_20261128/RESULTADO.md, docs/research/cripto_ofi_pre_2017_2020_20261128/RESULTADO.md.
Cambio respecto a falla previa: `CM4_Flow_Efficiency_14d` emergió como el único mecanismo vivo de `CRIPTO_MICROESTRUCTURA_PIT` (`226` perpetuos `2021–2026-09`, `DESC Sh=1,40 t=2,52`, `REP Sh=1,32`, `DR 51m Sh=1,38 t=2,85 p=0,0022`, `40 pb Sh=1,18`, `HOLDOUT A5 18m` aún sellado). Antes de gastar `HOLDOUT A5` o esperar forward, evaluamos exactamente la misma fórmula congelada (`eff_14 * log1p(count_14 / count_60)`) sobre los `89` pares Binance Spot vírgenes `2017-08 → 2020-12` (`dt < 2021-01-01`, `32` meses primarios `2018-05 → 2020-12` con `>= 8` pares PiT) ya descargados y cacheados en `data/crypto_binance_spot_ofi_2017_2020/`.
Diagnóstico de mecanismo: no aplica — cero grilla paramétrica (`1` única regla congelada `CM4_Flow_Efficiency_14d`: `eff_14 * log1p(count_14 / count_60)`, universo PiT mensual `top-25` por `qvol(t-1)`, `vol60 >= 25%`, `>= 8` activos elegibles, `top-4 / bot-4` ponderados `inv_vol`, escalonado `5d`, costo base `20 pb` RT Spot, sensibilidad `10/20/30/40 pb`, cero funding).
Potencia previa: ventana virgen `2018-05 → 2020-12` (`32` meses limpios `>= 8` activos elegibles, cero solape con `2021–2026`): a `Sh verdadero = 1,0`, `E[t] ≈ 1,63` (`potencia ~0,50` a `p<=0,05` unilateral); a `Sh = 1,38` observado en `DR`, `E[t] ≈ 2,25` (`potencia ~0,73`). Permite confirmar o descartar fuera de `2021–2026` manteniendo `HOLDOUT A5` (`18m`) completamente sellado.

## Justificación económica
1. La eficiencia direccional (`|ΔP| / Σ|δP|`) amplificada por aceleración relativa del número de operaciones (`count_14d / count_60d`) captura flujos sostenidos con llegada genuina de participantes (baja fragmentación/ruido) frente a saltos ilíquidos con pocas transacciones que tienden a revertir.
2. Si este mecanismo es estructural en el mercado cripto y no específico del régimen de perpetuos `2021–2026`, debe conservar signo positivo y `t >= 1,645` en la era Binance Spot `2018-05 → 2020-12` (`20 pb` RT) aun sin `funding`, manteniendo baja `beta_BTC`.

## Regla de decisión pre-registrada (`1` prueba)
- **Muestra primaria:** todos los meses desde `2018-05` (primer mes con `>= 8` pares Spot PiT elegibles) hasta `2020-12` inclusive (`32` meses, K60 sin excluir meses).
- **Veredicto:**
  - **`CONFIRMA_PRE`** si a `20 pb` RT en muestra primaria `Sh > 0` **y** `t_mes >= 1,645` (`p <= 0,05` unilateral, `1` sola prueba).
  - **`DESCARTA_PRE`** si `t_mes <= 0` en muestra primaria a `20 pb` RT.
  - **`NO_CONCLUYENTE`** si `0 < t_mes < 1,645`.

## Cómo podría refutarse
- Si `CM4_Flow_Efficiency_14d` da `t_mes <= 0` en `2018-05 → 2020-12` a `20 pb` RT, colapsa a `40 pb` (`Sh <= 0`), o depende enteramente de un solo año mientras el resto de `2018–2020` pierde.
