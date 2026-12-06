# CRIPTO_BUILDER_FLUJO_4H: Builder Cripto Intradía `4H` 100% PIT + Re-Peg `15m` (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF2. Evalúa estrictamente `DESC` (`39m`) y `REP` (`12m`) sobre barras de `4` horas (`klines/4h`) del universo Binance USDT-M PIT (`2021-01 → 2026-09`); `HOLDOUT A5` (`18m`) y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos). Familia nueva `CRIPTO_BUILDER_FLUJO_4H` (padres `CRIPTO_BUILDER_FLUJO_V2`, `CRIPTO_MICROESTRUCTURA_PIT`, `CRIPTO_ORDERFLOW_PIT`). **Pruebas:** `2` (`H4_WF_FAMILIA_NET` y `H4_ENS_FAMILIA_NET`) en `binance_taker`, BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): iterar sobre el frente cripto buscando alta frecuencia operativa real y diversificación sin abrir holdout ni mandar prematuramente a forward.

Cambio respecto a falla previa: evita el exceso de fricción intradía (`MINI_BUILDER_STOP_V4` H1, `F-EOD-MOM-M1-FRICCION`), señales OI semanales estériles (`CRIPTO_OI_POSICIONAMIENTO`) y multiplicadores con inversión de signo (`CRIPTO_BUILDER_FLUJO` v1); evalúa microestructura de flujo en marco `4H` escalonado (`Stag6 = 24h`, `Stag12 = 48h`) bajo fricción dinámica `ADV20` en el simulador `K28` multi-timeframe con `Signal Netting`.

Antecedentes:
- `python tools/antecedentes.py "cripto 4h flujo ordenes builder repeg" --familia CRIPTO_BUILDER_FLUJO_4H`
- `docs/research/cripto_builder_v2_20261205/RESULTADO.md` (`V2_ENS_FAMILIA_NET` 1D `DR 1,51`, `t=3,11`).
- `docs/research/cripto_builder_v2_pre2021_20261205/RESULTADO.md` (pre-muestra Spot `1,37` y calibración `15m` espera estática `14,77 bps RT`).
- `docs/research/cripto_microestructura_20261128/RESULTADO.md` (`CM4_Flow_Efficiency_14d` 1D `DR 1,38`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K28: `edgelab/cripto_simulador.py::simular_cartera_cripto` extendido a `bpd = 6` (`4H`) y calibrado sobre `15` caminatas aleatorias `4H` en `tests/research/test_cripto_builder_4h.py`.
- K34: costos explícitos dinámicos en `binance_taker`, `binance_bnb_postonly`, `lighter_postonly` y `stress_40bps` + funding/6 por barra `4H`.
- K36: causalidad estricta por prefijo, neutralidad USD y multiplicadores positivos verificados en `tests/research/test_cripto_builder_4h.py`.
- K51/K32: pre-registro committeado antes de contar `2` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` (`18m`) y `>= 2026-10-01` sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. Sobre `51m` útiles (`DESC 39m + REP 12m`), `SE ≈ 0,485` y MDE (`80%`) `≈ 1,21` (`~37m` en WF, MDE `≈ 1,42`). Aunque `4H` opera con mayor frecuencia, la rotación extra puede diluir o mejorar el neto frente a `1D`; aquí medimos ese balance limpio antes de cualquier decisión.

Diagnóstico de mecanismo: catálogo limpio de `8` candidatos `4H` en `2` familias (`H4_EFF_ACTIVITY` y `H4_XSMOM_OFI`, escalonados `6` y `12` barras de 4H), evaluados exclusivamente mediante `2` pruebas BH (`binance_taker`, `q <= 0,10`):
1. `H4_WF_FAMILIA_NET`: walk-forward mensual causal (`DESC < m`, `min_train_m = 12`) con `Signal Netting` real y `20` placebos de signo mensual.
2. `H4_ENS_FAMILIA_NET`: ensamble por familias congelado en `DESC` (`39m`) y evaluado en `REP` (`12m`) y `DESC+REP`.

Además se audita `Re-Peg Dinámico 15m` (`cap = 10, 15, 25 bps`) sobre el caché `15m` de `DESC+REP` y la correlación / combinación `50/50` entre `4H` y `1D V2_ENS_FAMILIA_NET`.

## Justificación económica
El flujo agresor (`taker buy/sell imbalance`), el descubrimiento eficiente de precio (`eff * log1p(count_ratio)`) y el momentum de corto plazo (`24–48` barras de `4H` = `4–7 días`) operan sobre un horizonte más ágil que los `14–21d` diarios, capturando giros intrasemana de liquidez y flujo si su ventaja bruta supera la mayor rotación de `4H`. Complementariamente, un protocolo `Re-Peg Dinámico` acotado busca eliminar la cola de `+80 bps` de *chase* observada en órdenes pasivas estáticas.

## Cómo podría refutarse
- Ni `H4_WF_FAMILIA_NET` ni `H4_ENS_FAMILIA_NET` alcanzan `q_BH <= 0,10` bajo `binance_taker`, o `REP <= 0` o `p_placebo_wf > 0,10`.
- La mayor rotación de `4H` absorbe el alfa bruto en costos (`binance_taker` o `stress_40bps`), o resulta altamente redundante (`corr >= 0,80`) y inferior a `1D V2_ENS_FAMILIA_NET`.
- En `Re-Peg Dinámico 15m`, cortar temprano cuando el drift supera `cap_bps` no reduce el costo RT esperado frente a `binance_taker` (`~13,5 bps`).
