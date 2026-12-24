Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Nuevos Datasets Descargados (`< 2026-10-01`) — Superficie de Volatilidad CBOE y Funding Rate Cripto 8H

> [!IMPORTANT]
> Todos los archivos se guardaron fuera de `E:\EdgeLab-rev1206` en **`E:\DatosNuevos_EdgeLab\`** (sin pisar el trabajo activo de Claude en `e6245b5a3` `cripto_taker_auditoria_20261216`) y con **corte estricto verificado `< 2026-10-01` (`TERMINAL` y sellado intactos)**.

---

## 1. Superficie de Volatilidad CBOE (`E:\DatosNuevos_EdgeLab\cboe_vol_surface\`)

Fuente oficial: CDN diario de CBOE (`https://cdn.cboe.com/api/global/us_indices/daily_prices/*_History.csv`).
- Archivo principal: [`vol_surface_daily_pre20261001.parquet`](vol_surface_daily_pre20261001.parquet) (`9.288` filas × `9` columnas, `1990-01-02 → 2026-09-30`).
- Manifiesto: [`MANIFEST.json`](MANIFEST.json).

| Serie / Columna | Origen | Filas válidas | Cobertura exacta | Uso prop-firm (con lag K61) |
|---|---|---:|---|---|
| `VIX` | CBOE CDN | `9.284` | `1990-01-02 → 2026-09-30` | Nivel implícito spot 30d |
| `VIX9D` | CBOE CDN | `3.958` | `2011-01-04 → 2026-09-30` | Volatilidad de muy corto plazo (9d) para régimen intradía/prop |
| `VIX3M` | CBOE CDN | `4.284` | `2009-09-18 → 2026-09-30` | Pata media de estructura temporal |
| `VIX6M` | CBOE CDN | `4.716` | `2008-01-02 → 2026-09-30` | Pata larga de estructura temporal |
| `VVIX` | CBOE CDN | `5.115` | `2006-03-06 → 2026-09-30` | Volatilidad de la volatilidad (aviso temprano de transición de cola) |
| `SKEW` | CBOE CDN | `9.238` | `1990-01-02 → 2026-09-30` | Precio relativo de puts OTM (cola izquierda institucional) |
| `ratio_9d_vix`, `ratio_vix_3m`, `slope_3m_6m` | Derivadas | `3.958–4.284` | `2009/2011 → 2026-09-30` | Backwardation (`VIX/VIX3M > 1`) vs contango para filtrar o graduar tamaño en props |

---

## 2. Histórico de Funding Rate Perpetuos Cripto (`E:\DatosNuevos_EdgeLab\crypto_funding_8h\`)

Fuente oficial: API pública de Binance USDT-M (`fapi/v1/fundingRate`).
- Cobertura: **`221 / 221`** pares USDT del universo `crypto_binance_pit_4h` (`0` vacíos, incluyendo deslistados como **`FTTUSDT`, `LUNAUSDT`, `OMGUSDT`, `SRMUSDT`, `WAVESUSDT`**).
- Archivos listos en disco:
  - Panel 8H/horario alineado: [`funding_8h_panel_pre20261001.parquet`](funding_8h_panel_pre20261001.parquet) (`19.243` slots × `221` pares, `2020-01-01 00:00 → 2026-09-30 23:00`).
  - Panel diario agregado (`sum` 24h): [`funding_1d_panel_pre20261001.parquet`](funding_1d_panel_pre20261001.parquet) (`2.465` días × `221` pares, `2020-01-01 → 2026-09-30`).
  - Series individuales (`221` parquets en `por_simbolo/` con `dt_utc, funding_rate, mark_price`) y [`MANIFEST.json`](MANIFEST.json).

---

## 3. Cómo encajan ahora con tu prioridad Prop-First (Swing + Intradía)

1. **Inmediato cuando termine Claude (`cripto_taker_auditoria_20261216`):** ya tiene en disco el funding real de los `221` pares para medir exactamente cuánto paga o cobra `XS_TAKER_FLOW_7D_DB` + `CRIPTO_COMBO` y probar si combinar ambos acelera los cobros en cuentas prop cripto o propias con capital chico.
2. **Apenas termine tu descarga `HD_USA` en JForex:** cerrar `ftmo_swing_sin_swap_20261216` (`IBS por sesión CME + PRE_FOMC + TEMPORADA_INTL4`) y evaluar después si `VIX9D/VIX`, `VIX/VIX3M` o `VVIX` mejoran la tasa de pase sin destruir rebotes (a diferencia del filtro simple de `VIX > 1,15*SMA20`, que falló).
3. **Lo único útil que queda de tu lado (además de `HD_USA`):**
   - **Spreads Level-1 de NinjaTrader** en bonos (`ZN, ZB`), metales (`SI, HG`) y energía (`CL, NG`) para destrabar estrategias intradía/swing de commodities y tasas que hoy están bloqueadas por falta de costo medido.
   - *(Opcional luego)* Barras intradía (`15m`) de índices internacionales o ETFs si FTMO Swing aprueba y querés afinar salidas antes de las `16:40 ET`.
