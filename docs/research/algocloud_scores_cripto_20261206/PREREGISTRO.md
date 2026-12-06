# ALGOCLOUD_SCORES_CRIPTO: 6 Arquetipos Ortogonales `AlgoCloud SCORES` en Cripto PIT 1D (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — EF2. Evalúa estrictamente `DESC` (`39m`) y `REP` (`12m`) sobre `226` perpetuos Binance USDT-M PIT (`2021-01 → 2026-09`); `HOLDOUT A5` (`18m`) y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos). Familia nueva `ALGOCLOUD_SCORES_CRIPTO` (padres `CRIPTO_BUILDER_FLUJO_V2`, `CRIPTO_BINANCE`). **Pruebas:** `6` (`AC_S1_ATR_NORM_MOM20` .. `AC_S6_NEG_RSI2`) en `binance_taker`, BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): indagar y extraer valor concreto de los `233` bloques descargados de `AlgoCloud Building Blocks`.

Cambio respecto a falla previa: corrige explícitamente las fallas heredadas en familias relacionadas (`CRIPTO_OI_POSICIONAMIENTO`, `CRIPTO_BUILDER_FLUJO` v1 y `F-SELECCION-ADVERSA-PASIVA`):
- En lugar de señales OI semanales estériles, multiplicación de z-scores centrados o entradas pasivas limit vulnerable a selección adversa, traduce exclusivamente **`6` arquetipos ortogonales de los `22` bloques `SCORES` continuos** auditados en `AUDITORIA_PROFUNDA_233_BLOQUES.md`, forzando desplazamiento causal estricto (neutralizando los `Shift=0` detectados en el XML de `AWCloud`), y los evalúa en el simulador realista K28 (`edgelab/cripto_simulador.py::simular_cartera_cripto`, perfil `binance_taker`, `$10k`, universo PIT `E_hyst`, ponderación `_pesos_top_bot(..., k_side=4, min_n=10, k_stag=5)` idéntica a `CRIPTO_BUILDER_FLUJO_V2`).

Antecedentes:
- `python tools/antecedentes.py "algocloud scores cripto cross sectional NATR Aroon MFI" --familia ALGOCLOUD_SCORES_CRIPTO`
- `docs/research/algocloud_233_bloques_20261206/AUDITORIA_PROFUNDA_233_BLOQUES.md` (auditoría XML de los `233` bloques y `98` alertas `Shift=0`).
- `edgelab/metasimu/bloques_transferidos.py` (`reglas_xsec_algocloud`: adaptación previa a futuros D1).
- `docs/research/cripto_builder_v2_20261205/RESULTADO.md` (`V2_ENS_FAMILIA_NET` DR Sharpe `1,51`, `t = 3,11`, `binance_taker`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K28: evalúa en `edgelab/cripto_simulador.py::simular_cartera_cripto` registrado en `config/simuladores_baseline.json` (sin crear simulador nuevo).
- K34/K36: perfil `binance_taker` (`$10k`), causalidad estricta por prefijo y neutralidad USD verificadas en `pytest`.
- K51/K32: pre-registro committeado antes de contar `6` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` (`18m`) y `>= 2026-10-01` sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. Sobre `51m` útiles (`DESC 39m + REP 12m`), `SE = sqrt(12 / 51) ≈ 0,485`, lo que da un MDE (`80%` potencia, `m = 6` pruebas BH) de `≈ 1,35` de Sharpe neto (`≈ 1,21` por prueba individual).

Diagnóstico de mecanismo: sin grilla ni re-optimización (`6` parámetros fijos tomados del XML `CustomBlocksImport.xml` de AlgoCloud, escalonamiento fijo `k_stag = 5`, `k_side = 4`, `min_n = 10`, universo PIT `top-20`/`25` ex-TradFi):
1. `AC_S1_ATR_NORM_MOM20`: `ROC(20) / NATR(14)` (`lc Score ATR-Norm Mom`).
2. `AC_S2_PRICE_POS20`: `(Close - Min20(Low)) / (Max20(High) - Min20(Low))` (`lc Score Price Position`).
3. `AC_S3_AROON_OSC25`: `AroonOsc(25)` (`lc Score Aroon Osc`).
4. `AC_S4_MFI14`: `MFI(14)` sobre precio típico `(H+L+C)/3` y volumen dólar `QV` (`lc Score MFI`).
5. `AC_S5_NEG_NATR20`: `-NATR(20)` (`lc Score Neg NATR`, defensivo baja volatilidad).
6. `AC_S6_NEG_RSI2`: `-RSI(2)` (`lc Score Neg RSI`, reversión a la media corta).

Criterio de confirmación (`CONFIRMA`): al menos `1` score logra `q_BH <= 0,10` en `DESC+REP` (`binance_taker`), `Sharpe_DESC >= 0,70`, `Sharpe_REP >= 0,50`, y aporta diversificación real (`|corr_diaria_vs_V2_ENS| < 0,65` o mejora el Sharpe de `V2_ENS_FAMILIA_NET` al mezclarse `75% V2_ENS + 25% score` en `DESC+REP`).

## Justificación económica
Los `22` bloques `SCORES` de AlgoCloud codifican familias estadísticas distintas (momentum ajustado por rango verdadero `ROC/NATR`, posición relativa en canal Donchian `PricePosition`, persistencia temporal `Aroon`, flujo de dinero ponderado por volumen `MFI`, prima defensiva de baja volatilidad `-NATR`, y reversión corta `-RSI2`) originalmente diseñadas para rotación de acciones US. Evaluar `6` arquetipos ortogonales en el universo líquido PIT de `226` perpetuos Binance mide objetivamente cuáles capturan prima neta genuina y cuáles son redundantes frente a `CM4 + XSMOM + OFI` (`V2_ENS`).

## Cómo podría refutarse
- Ninguno de los `6` scores alcanza `q_BH <= 0,10` con `Sharpe_DESC >= 0,70` y `Sharpe_REP >= 0,50` neto de costos en `binance_taker`.
- Los scores positivos resultan meros clones altamente correlacionados (`|corr| >= 0,65`) de `XSMOM`/`V2_ENS` y reducen el Sharpe del ensamble al integrarlos con `25%` de peso.
