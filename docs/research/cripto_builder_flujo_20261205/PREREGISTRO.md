# CRIPTO_BUILDER_FLUJO: Mini-Builder Causal de Flujo de Órdenes No-OHLC en Perpetuos USDT-M PIT (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF2. Evalúa estrictamente `DESC` (`39m`) y `REP` (`12m`) sobre perpetuos Binance USDT-M PIT (`2021-01 → 2026-09`); `HOLDOUT A5` (`18m`) y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos). Familia nueva `CRIPTO_BUILDER_FLUJO` (padres `CRIPTO_ORDERFLOW_PIT`, `CRIPTO_MICROESTRUCTURA_PIT`, `CRIPTO_BINANCE`). **Pruebas:** `2` (`WF_BUILDER_FLUJO` y `ENS_DESC_FLUJO`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-05): construir el builder sobre el flujo de órdenes en cripto PIT y analizar mejores brokers / ejecución con órdenes límite sin mandar prematuramente a forward.

Cambio respecto a falla previa: sustituye carry puro (`F-CRIPTO-FUNDING-CARRY-PIT`, `NO_REPETIR`), señales OI semanales sin filo (`CRIPTO_OI_POSICIONAMIENTO`, `0/5` BH) y órdenes STOP intrabarra con exceso de ruido (`MINI_BUILDER_STOP_V4`) por un mini-builder de microestructura de flujo diaria (`klines/1d`: `taker_buy_quote_vol`, `count`, `quote_volume`) validado como proceso causal contra placebos.
- A diferencia de la selección ad hoc por `t` crudo en grillas intradiarias, el builder ordena sus 18 candidatos por estabilidad `Sharpe * (1 - top5_share)` dentro de `DESC`, exige descorrelación mensual (`|corr| < 0,70`), aplica encogimiento `50/50` (`inv_vol + igual peso`) y mide su exceso frente a `20` placebos de inversión aleatoria de signo mensual.

Antecedentes:
- `python tools/antecedentes.py "cripto flujo ordenes builder ofi microestructura" --familia CRIPTO_BUILDER_FLUJO`
- `docs/research/cripto_ofi_20261127/RESULTADO.md` (`OFI1_TakerFlow_21d_Stag5d` DR Sharpe `0,91`).
- `docs/research/cripto_microestructura_20261128/RESULTADO.md` (`CM4_Flow_Efficiency_14d` DR Sharpe `1,38`, `40 bps` Sharpe `1,18`).
- `docs/research/cripto_oi_posicionamiento_20261205/RESULTADO.md` (`0/5` BH; OI/L-S semanal descartado).
- `docs/research/mini_builder_stop_v4_20261205/RESULTADO.md` (`MINI_BUILDER_STOP_V4` no validado en H1 CME).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K28: sin simulador nuevo (usa `_pnl` de `tools/cripto_pit_v2.py`).
- K34: sensibilidad completa de costos explícitos `0, 5, 10, 20 (base), 40 bps RT + funding real` y penalidad `-30%` en delisting.
- K36: causalidad estricta por prefijo, neutralidad en dólares y custodia A5 verificadas en `tests/research/test_cripto_builder_flujo.py`.
- K51/K32: pre-registro committeado antes de contar `2` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` (`18m`) y `>= 2026-10-01` sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. Sobre `51m` útiles (`DESC 39m + REP 12m`), el error estándar mensual anualizado es `√(12/51) ≈ 0,485` y el MDE (`80%`) es Sharpe `≈ 1,21` (en WF OOS con `min_train_m = 12` quedan `~36m` activos, `SE ≈ 0,58`, `MDE ≈ 1,43`). Por debajo de MDE, un resultado con `p_placebo <= 0,10` y baja correlación queda para monitoreo en disco sin pasar a forward.

Diagnóstico de mecanismo: catálogo fijo de `18` candidatos (`9` bloques compuestos de flujo × `2` horizontes escalonados `Stag5d` y `Stag10d`, universo `top-20` PIT con histéresis a `25`, ex-TradFi, `vol60 >= 25%`, patas `top-4 / bot-4`, `max_w = 0,20`, `gross = 1,0`) evaluados exclusivamente a través de `2` procesos pre-registrados (`BH q <= 0,10` a `20 bps RT + funding`):
1. `WF_BUILDER_FLUJO`: selección walk-forward mensual causal usando únicamente meses `DESC < m` (`min_train_m = 12`, tope `K = 4` con `|corr| < 0,70`, ponderación `50/50 inv_vol + eq_w`), evaluada OOS en `DESC`, `REP` y `DESC+REP` y contrastada contra `20` placebos de signo mensual.
2. `ENS_DESC_FLUJO`: ensamble estable único entrenado sobre todo `DESC (39m)` y congelado hacia `REP (12m)`.

Se reportan: Sharpe/`t`/`p`/`q_BH` en `DESC`, `REP` y `DESC+REP` a `20 bps RT + funding`, sensibilidad a `0, 5, 10, 20, 40 bps`, `p_placebo_wf`, rotación mensual, `top5_days_share_DESC`, `beta_BTC` y correlaciones mensuales contra `CR3_XSMOM_21d_Stag5d`, `OFI1_TakerFlow_21d_Stag5d` y `CM4_Flow_Efficiency_14d`.

## Justificación económica
El flujo agresor (`taker buy/sell volume imbalance`), la aceleración del número de transacciones (`trade count`), el tamaño promedio de ticket (`quote_vol / count`) y la eficiencia direccional del precio capturan desequilibrios persistentes de demanda y descubrimiento de precio en perpetuos cripto durante varios días. Combinarlos mediante un builder disciplinado que penaliza picos extremos (`top5_share`), elimina redundancia por correlación y evita el sobreajuste de grilla busca un ensamble más estable y con menor fricción que las señales aisladas `OFI1` o `CM4`.

## Cómo podría refutarse
- Ni `WF_BUILDER_FLUJO` ni `ENS_DESC_FLUJO` alcanzan `q_BH <= 0,10` a `20 bps RT + funding`, o `REP` resulta `<= 0` o `p_placebo_wf > 0,10`.
- El builder queda dominado por días atípicos (`top5_days_share_DESC >= 0,65`) o su ganancia depende completamente de costos `0 bps` teóricos sin sobrevivir `20 bps RT`.
- No mejora ni diversifica (`corr >= 0,85`) a `OFI1_TakerFlow_21d_Stag5d` ni `CM4_Flow_Efficiency_14d`.
