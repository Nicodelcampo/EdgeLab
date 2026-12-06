# CRIPTO_COMBO_HOLDOUT_A5: Confirmación Única en `HOLDOUT A5` (`18m`, 2021–2026) + Pre-Muestra `32m` (`50m` limpios, EF4, 2026-12-05)

Estado: PRE-REGISTRO — EF4 (lectura confirmatoria **única** de `HOLDOUT A5`, `18` meses `2021-01 → 2026-09`, **`TERMINAL >= 2026-10-01` estrictamente SELLADO**). Combina el ensamble congelado seleccionado según Fase A: **`50% 1D V2_ENS_FAMILIA_NET + 50% 4H H4_ENS_SQUEEZE_CTRL`**. **Pruebas:** `1` única (`p` 1-cola Stouffer combinado `32m Spot 2018–2020 + 18m HOLDOUT A5 = 50m limpios`, alfa `0,05`).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Autorización y apertura: solicitud explícita del usuario (2026-12-06: *"empeza y enfatiza con la opcion a pero luego continua con el resto"*) tras superar Fase A (`CRIPTO_BUILDER_4H_PRE2021` `CONFIRMA` `2,96 / t=4,83` en Spot `4H` y reduce `max_squeeze_usd` `-51%` en `DESC+REP`), registrada oficialmente en `docs/research/HOLDOUT_VENTANAS.jsonl` (`CRIPTO_COMBO_HOLDOUT_A5::cripto_combo_holdout_a5_20261205`).

Cambio respecto a falla previa: en `CRIPTO-OFI-PRE-2017-2020` (`NO_CONCLUYENTE` tras margen `2019-08+`) faltaba resiliencia de pata corta y control intradía; aquí las dos patas del combo congelado (`CM4` + `XSMOM_CNT`) superaron en `1D` y `4H` los `32` meses vírgenes pre-2021 incluyendo `L_only` y `Post-Margen`, y la pata `4H` lleva el control causal `aplicar_control_squeeze_4h` (`max_w_short = 0,125`, `target_vol_ann = 0,35`).

Antecedentes:
- `python tools/antecedentes.py "cripto holdout a5 1d 4h stouffer squeeze" --familia CRIPTO_COMBO_HOLDOUT_A5`
- `docs/research/cripto_builder_v2_20261205/RESULTADO.md` (`V2_ENS_FAMILIA_NET` `DESC+REP 1,51`, `t=3,11`).
- `docs/research/cripto_builder_v2_pre2021_20261205/RESULTADO.md` (`1D` Spot `2018–2020` `1,37`, `t=2,24`).
- `docs/research/cripto_builder_4h_20261205/RESULTADO.md` (`4H` `DESC+REP 1,30`, `corr 1D = 0,401`).
- `docs/research/cripto_builder_4h_pre2021_20261205/RESULTADO.md` (`H4_ENS_SQUEEZE_CTRL` Spot `2018–2020` `2,96`, `t=4,83`; `2021–2026` `max_squeeze` reducido `-51%`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K27: plan de potencia `fijo` sobre `n = 50` meses limpios (`32m` pre-2021 + `18m` `HOLDOUT A5`), efecto esperado conservador `0,75x` del promedio mensual pre-2021 (`$318,3/mes`, `sd = $645,4`, `potencia = 0,967 >= 0,80`, `n_necesarias = 26`).
- K28: simulador `edgelab/cripto_simulador.py::simular_cartera_cripto` calibrado en `1D` y `4H`.
- K34: evaluación en `binance_taker` (base conservador) más sensibilidad `binance_bnb_postonly`, `lighter_postonly` y `stress_40bps`.
- K51/K32/K60: apertura registrada en `HOLDOUT_VENTANAS.jsonl` y pre-registro committeado ANTES de contar `1` prueba y ANTES de leer `HOLDOUT A5`.

Potencia previa: `potencia = 0,967 >= 0,80` (`n = 50` meses independientes, `alfa = 0,05`, `problemas = []`).

Diagnóstico de mecanismo: cero grilla (`1` cartera congelada sin tocar pesos ni parámetros):
- `50%` `1D`: `V2_ENS_FAMILIA_NET` (`0,501 F2_CM4_EFF_CNT14_S5 + 0,499 F3_XSMOM_CNT14_S10`)
- `50%` `4H`: `H4_ENS_SQUEEZE_CTRL` (`aplicar_control_squeeze_4h(0,4789 H4_CM4_42b_S12 + 0,5211 H4_XSMOM_CNT_42b_S12)`)

## Justificación económica
Dos horizontes distintos (`1D` slow micro-flow + `4H` agile micro-flow con tope de *short-squeeze*) sobre las dos señales validadas externamente (`CM4` y `XSMOM_CNT`, corr `0,40`) diversifican el riesgo temporal y de liquidez en perpetuos Binance USDT-M PIT, reduciendo concentración y *drawdown* intradía antes del test confirmatorio único fuera de muestra (`HOLDOUT A5` `18m`).

## Cómo podría refutarse
- En `HOLDOUT A5` (`18m`), el combo `50/50` resulta negativo (`Sharpe <= 0`), sufre caída de *short-squeeze* severa, o el `z_Stouffer` combinado (`50m`) no supera `p <= 0,05`.
- La ventaja desaparece completamente bajo `binance_taker` dinámico o `stress_40bps`.
