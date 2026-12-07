---
name: edgelab-universo-datos
description: >-
  Inventario de datasets locales auditados (< 2026-10-01) en data/m1nt8, data/fabrica_primas_prop
  y data/crypto_*, junto con funciones de carga seguras y patrones rápidos en Python/Numba para
  EdgeLab. Activar al escribir nuevos módulos o backtests sobre datos reales locales.
---

# EdgeLab — Universo de Datos Locales y Carga Rápida

## 1. Fuentes Auditadas Locales (todas cortadas `< 2026-10-01`)
- **`data/m1nt8/` (`14` futuros CME `M1` en UTC + metadatos diarios):**
  - Índices Equity US: `ES`, `NQ`, `YM`, `RTY`, `EMD`.
  - Metales y Energía: `GC`, `SI`, `HG`, `CL`, `NG`.
  - Tasas y Divisas FX: `ZB`, `ZN`, `6E`, `6B`.
  - Diarios auxiliares: `cboe_volatility_daily.parquet` (`vix_*`, `vix9d_*`, `vxn_*`, `rvx_*`, `gvz_*`, `risk_free_dtb3_prev`, `risk_free_dff_prev`) y `us_market_events_calendar_2006_2026.parquet` (`is_fomc_day`, `market_days_to_next_fomc`, `is_monthly_opex`, `is_vix_expiry`).
- **`data/fabrica_primas_prop/` (`28` activos diarios limpios `< 2026-10-01`, actualizables con `tools/descargar_primas_diarias.py`):**
  - `7` pares FX G10: `EURUSD, GBPUSD, JPYUSD, AUDUSD, CADUSD, CHFUSD, NZDUSD`.
  - `21` ETFs Yahoo `adjclose`: `SHY, IEI, IEF, TLT, GLD, DBC, SPY, QQQ, EFA, EEM, HYG, LQD` y `9` SPDR sectoriales (`XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLB`).
- **`data/crypto_binance_*`:** paneles `1D`, `4H`, `15m`, métricas `W1` y `OFI` PIT Binance (para estudios cripto).

## 2. Patrones de Carga Segura y Rendimiento
- **Futuros `M1`:** usar `edgelab.research.m1_intradia.leer_m1nt8(path)` (corta automáticamente en `HOLDOUT_APERTURA_UTC_NS` y devuelve índice `America/New_York` tz-naive). Cargar **un instrumento por vez**, precomputar sesiones y liberar RAM (`del df_m1`).
- **Sesiones CME en NumPy (evitar `strftime` en millones de filas):**
  ```python
  ny = pd.DatetimeIndex(df_m1.index).tz_localize(None)
  ses_dt = (ny + pd.Timedelta(hours=6)).normalize()
  keep = ses_dt < pd.Timestamp("2026-10-01")
  ses_int = ses_dt[keep].year.to_numpy(np.int64) * 10000 + ses_dt[keep].month.to_numpy(np.int64) * 100 + ses_dt[keep].day.to_numpy(np.int64)
  ```
- **Barras `D1` CME:** `edgelab.fabrica_primas_prop.cargar_cme_d1_limpio(insts, fecha_fin=20260930)`.
- **ETFs y FX diarios:** usar `_cargar_yahoo_v2` (27 activos; para incluir `DBC`, usar `_cargar_yahoo_v4` de `edgelab/fabrica_frecuente_prop_v4.py`).
- **Sellado A5 obligatorio:** toda serie diaria de research debe pasar por `_sellar_a5` y `exigir_sin_holdout_no_abierto(...)` antes de calcular métricas.
