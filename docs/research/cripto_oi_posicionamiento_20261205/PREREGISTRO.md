# CRIPTO_OI_POSICIONAMIENTO: Open Interest, Top-Trader L/S y Crowding Minorista en Perpetuos USDT-M PIT (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF2. Evalúa estrictamente `DESC` (`39m`) y `REP` (`12m`) sobre perpetuos Binance USDT-M PIT (`2022-01 → 2026-09`); `HOLDOUT A5` (`18m`) y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos). Familia nueva `CRIPTO_OI_POSICIONAMIENTO` (padres `CRIPTO_ORDERFLOW_PIT`, `CRIPTO_MICROESTRUCTURA_PIT`, `CRIPTO_BINANCE`). **Pruebas:** `5` (`OI1..OI4` + `OI_Canasta_InvVol`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): avanzar en el frente cripto no-OHLC (`AUDITORIA.md` ítem J) usando datos históricos sin esperar a SQX y sin mandar prematuramente a forward.

Cambio respecto a falla previa:
- `F-CRIPTO-FUNDING-CARRY-PIT` (`NO_REPETIR`) usaba carry puro y shocks de tasa de fondeo 8h; `CM1_Crowding_Unwind` quedó inactivo (`0` operaciones) por exigir simultáneamente cruce exacto de funding+basis con flujo taker.
- Acá no se usa carry ni funding como señal ni shocks de tasa: la señal se extrae de una fuente **nueva e inexplorada** de `data.binance.vision/data/futures/um/daily/metrics/` (**Open Interest USD**, **Top-Trader Long/Short ratio** y **Global Account Long/Short ratio**), con rebalanceo semanal cada lunes y sin grilla de parámetros.

Antecedentes:
- `python tools/antecedentes.py "cripto binance open interest top trader long short perpetuos" --familia CRIPTO_OI_POSICIONAMIENTO`
- `docs/research/cripto_ofi_20261127/RESULTADO.md` (`OFI1` DR Sharpe `0,91`).
- `docs/research/cripto_microestructura_20261128/RESULTADO.md` (`CM4` DR Sharpe `1,38`, `CM1` `0,0`).
- `docs/research/auditoria_descartes_20261205/AUDITORIA.md` §2 ítem J (`OI + Top-Trader L/S`).
- `F-CRIPTO-FUNDING-CARRY-PIT` (`NO_REPETIR`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K28: sin simulador nuevo (usa `_pnl` de `tools/cripto_pit_v2.py`).
- K34: costos explícitos `10, 20 (base), 30, 40 bps RT + funding real` y penalidad del `-30%` en delisting (`_pnl`).
- K36: causalidad estricta verificada (`shift(1)`, snapshots semanales de lunes `<= t`, aplicados desde el martes siguiente; test `test_causalidad_estricta_por_prefijo_y_neutralidad`).
- K51/K32: pre-registro committeado antes de contar `5` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` (`18m`) y `>= 2026-10-01` intactos.

Potencia previa: no abre `HOLDOUT A5`. Sobre `~51m` útiles (`DESC 39m + REP 12m`, desde `2022-01` por disponibilidad de `daily/metrics`), el error estándar mensual anualizado es `√(12/51) ≈ 0,485`, por lo que el MDE con potencia `0,8` es Sharpe `≈ 1,21`. Por debajo de `1,21`, un positivo moderado queda `EN_SEGUIMIENTO` para evaluar ortogonalidad contra `OFI1`/`CM4`/`XSMOM`.

Diagnóstico de mecanismo: cero grilla paramétrica (`4` reglas fijas rebalanceadas los lunes, universo `top-20` PIT ex-TradFi con `vol60 >= 25%`, patas `top-4 / bot-4`, neutral en dólares `gross = 1,0`, `max_w = 0,20`, `min_n = 8`):
1. `OI1_SmartVsRetail_Div`: divergencia `z_cs(log(sum_toptrader_long_short_ratio)) - z_cs(log(count_long_short_ratio))` suavizada `14d`.
2. `OI2_CrowdedRetail_Fade`: contrarian `-z_cs(log(count_long_short_ratio))`.
3. `OI3_OI_Trend_Confirm`: `z_cs(Δlog(sum_open_interest_value, 14d) * sign(ret_14d))`.
4. `OI4_Leverage_Unwind`: `-z_cs(log(OI_USD / quote_vol_30d) * ret_14d)`.
5. `OI_Canasta_InvVol`: canasta causal `DESC` (`DESC usd_mes > 0` y `top5_days_share_DESC < 0,65`, ponderada por `1/sd_DESC`).

Se reportan: Sharpe/`t`/`p`/`q_BH` en `DESC`, `REP` y `DESC+REP` (`20 bps + funding` y estrés `40 bps`), rotación mensual, `top5_days_share_DESC`, `beta_BTC` y correlaciones mensuales contra `CR3_XSMOM_21d_Stag5d`, `OFI1_TakerFlow_21d_Stag5d` y `CM4_Flow_Efficiency_14d`.

## Justificación económica
En perpetuos cripto, las métricas de posicionamiento publicadas por Binance separan la exposición neta por tamaño de cuenta (`Top-Traders` vs masa de cuentas globales minoristas) y miden expansión real de contratos abiertos en dólares (`Open Interest`). Divergencias entre cuentas grandes y saturación retail o exceso de apalancamiento respecto al volumen (`OI/vol`) reflejan fragilidad de liquidaciones e información de flujo que no aparece en OHLC ni en tasas de fondeo.

## Cómo podría refutarse
- Ninguno de `OI1..OI4` ni `OI_Canasta_InvVol` supera `20 bps RT + funding` con `q_BH <= 0,10` o quedan con `Sharpe <= 0` en `REP`.
- Lo que gana proviene de concentración (`top5_days_share_DESC >= 0,65`) o presenta correlación `>= 0,60` contra `XSMOM`, `OFI1` o `CM4` (sin aportar diversificación real).
