---
name: edgelab-sdk-y-cartera
description: >-
  Uso obligatorio del SDK unificado (edgelab.sdk), registro de datasets locales (config/datasets_locales.json),
  CLI transaccional (python -m edgelab), Núcleo 3P confirmado (IBS_US2 + TEMPORADA_INTL4 + CRIPTO_COMBO),
  análisis de swap overnight / venues IBKR+Lighter y generación de boletas en edgelab.live_swing.
---

# EdgeLab SDK, Cartera Confirmada y Flujo Sin Duplicación

## 1. Reutilización Obligatoria (`edgelab.sdk` + `python -m edgelab`)
- **Nunca reescribir** cargadores de NT8/Dukascopy/VIX, `bh_fdr`, `sharpe_ic90_bloques`, `bootstrap_p_mensual` ni plantillas de `PREREGISTRO.md`: importar siempre de `edgelab.sdk` (`docs/SDK_QUICKSTART.md`).
- **Inventario local:** consultar `config/datasets_locales.json` vía `python -m edgelab doctor-datos` y el directorio completo en `docs/RECURSOS_EDGELAB.md` (`python -m edgelab recursos`).
- **Indicadores causales integrados:** importar `edgelab.sdk.indicadores` (`calcular_tod_rvol`, `perfil_rth_diario`, `condiciones_perfil_y_rvol`).
- **Ramas paralelas sin choques:** registrar ensayos con `--shard` (`python -m edgelab bloquear <id> ... --shard`) para crear `trial_shard.json`; luego `python tools/registro_global.py consolidar` los une a la cadena hash global.
- **Gráficos:** siempre dentro de `viz/` (prohibido importar `matplotlib` en `edgelab/` o `tools/`).

## 2. Estado Vigente de la Cartera Operativa (Confirmada en `HOLDOUT A5`)
- **Núcleo 3P Confirmado (`HOLDOUT A5 Sh = 3,07`, `N_eff = 2,71`):**
  1. `IBS_US2` (`YM`/`DIA` + `RTY`/`IWM`, cierre `15:55 NY`, `IBS < 0,10 -> > 0,50`, tope `10d`).
  2. `TEMPORADA_INTL4` (`DAX`/`EWG`, `CAC`/`EWQ`, `Nikkei`/`EWJ`/`1321.T`, `ASX`/`EWA`/`IOZ.AX`, lunes-viernes en ventana `10–45d` post-trimestre).
  3. `CRIPTO_COMBO` (`50% 1D + 50% 4H` market-neutral en `Lighter Post-Only 0 bps` o `Binance USDT-M Post-Only -> fallback taker 15m`).
- **Swap y Venues:** ejecutar en **IBKR ETFs (`1x` cash + `SGOV`, `0%` swap)** hasta `$75k` o **IBKR Micro Futuros (`MYM`, `M2K`, `FESX`/`FDXM`, `MNK`) + `SGOV`** desde `$75k+`, más `25%–30%` en `Lighter/Binance`. Evitar CFDs largos multi-día (`-6,65%/año` swap) y props intradía (`sin overnight`).
- **Boleta operativa:** `python tools/boleta_diaria_nucleo3p.py --capital <USD> --modo <etf|futuros> --fecha <AAAAMMDD>` (`edgelab.live_swing`).
