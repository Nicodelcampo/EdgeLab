# Optimización de Implementación, Venues y Swap Overnight (`2026-12-13`)

Estado: ANÁLISIS OPERATIVO Y DE COSTOS FINANCIEROS (`DESC+REP+HOLDOUT <= 2026-09-30`; `TERMINAL >= 2026-10-01` 100% sellado; tiempo `24.1s`).

## 1. Síntesis de Claude Duet (10–12 dic y 27 nov–6 dic) aplicada a nuestra Super-Cartera
- **`TASA_BASE_V2` y `RESULTADO_MAPA` (PR 211 / `generador_ronda2_20261211`):**
  - Las hipótesis con mecanismo económico sobreviven **40%** frente a **15%** en reglas técnicas.
  - En `Equity_US` (`ES, NQ, YM, RTY, EMD`), el `N_eff = 1,28` (ρ = 0,85): sumar índices de EE. UU. no diversifica riesgo.
  - **Cómo lo resuelve nuestra cartera confirmada en `HOLDOUT A5`:** combinamos únicamente **`IBS_US2 (YM+RTY)`** + **`TEMPORADA_INTL4` (DAX, CAC, Nikkei, ASX en 3 zonas horarias reales Dukascopy M1)** + **`CRIPTO_COMBO` (`1D+4H` market-neutral)**, elevando el `N_eff` real medido en `HOLDOUT A5` a **`2,71` (de `3` teóricos, casi ortogonalidad perfecta)** con `Sharpe = 3,07` (`16m` comunes) y `2,77` (`28m` macro).
- **`conclusiones_revisadas_20261211` (PR 210/219):** las celdas con `< 400` ops carecen de potencia bajo `MDE80 <= 0,10 R`, por lo que `VOLCOMP_M1__JPNIDXJPY` (`+0,140 R, Sh=0,65, p=0,134` en `HOLDOUT`) y `TT_M1__JPNIDXJPY` (`+0,125 R, Sh=0,52, p=0,190`) quedan como **pistas vivas en seguimiento** sin peso operativo frente al Núcleo 3P.
- **`ftmo_swap_20261130`, `censo_prop_swing_intradia_20261206` y `motor_prop_retiros_20261206`:**
  - Las props de futuros intradía (`LucidFlex`, `Topstep`) exigen cierre forzoso (`16:40 ET`), imposibilitando correr nuestros pilares multi-día (`IBS` 2,5d, `TEMPORADA_INTL4` 4d, `CRIPTO` continuo); truncar estrategias a `sin_overnight` cayó a `Sh = -0,296`.
  - El swap overnight de CFDs (`DTB3 + 2,5% ≈ 6,65%/año`) recorta drásticamente el Sharpe de estrategias multi-día largas.

## 2. Impacto exacto del Swap Overnight por Pata (`2006–2026-09`, tasa actual `4,15% + 2,50% = 6,65%`)

| Pata | `N` ops | Noches med. | Nocional / `1R` | `R` Neto s/Swap | Swap Hist (`DTB3+2,5%`) | **Swap Actual (`6,65%`)** | **`R` Neto CFD Actual** | `% Comido por Swap` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **IBS__YM** | 335 | 2.4 | 91x | +0.180 | -0.026 | **-0.041** | **+0.139** | 23% |
| **IBS__RTY** | 146 | 2.4 | 61x | +0.173 | -0.021 | **-0.027** | **+0.146** | 16% |
| **TEMPORADA__DEUIDXEUR** | 208 | 3.9 | 80x | +0.215 | -0.042 | **-0.057** | **+0.158** | 27% |
| **TEMPORADA__FRAIDXEUR** | 208 | 3.9 | 81x | +0.206 | -0.041 | **-0.057** | **+0.149** | 28% |
| **TEMPORADA__JPNIDXJPY** | 201 | 3.9 | 72x | +0.270 | -0.037 | **-0.051** | **+0.219** | 19% |
| **TEMPORADA__AUSIDXAUD** | 207 | 3.9 | 106x | +0.154 | -0.055 | **-0.074** | **+0.079** | 48% |
| **TEMPORADA_INTL4 (4 ind)** | 824 | 3.9 | 85x | +0.211 | -0.044 | **-0.060** | **+0.151** | 28% |
| **VOLCOMP_M1__JPNIDXJPY (pista)** | 326 | 2.8 | 71x | +0.159 | -0.027 | **-0.037** | **+0.122** | 23% |

- **Cripto Combo (`2021–2026-09`, dollar-neutral `50% long / 50% short`):** `Sharpe Lighter Post-Only (0 bps)` = **`1.74`**, `Binance BNB Post-Only` = `1.71`, `Binance Taker` = `1.61`. Al ser neutral en dólares, el funding perpetuo se netea entre largas y cortas (~`0%` neto).
- **Efecto conjunto en la pata Macro (`IBS_US2 + TEMPORADA_INTL4` @ `10% vol`):** apalancamiento nocional medio = `0.48x` (`p95 = 1.69x`), abierta el `41%` de los días. En CFD con swap (`6,65%`), el Sharpe histórico de la pata macro baja de **`1.06`** a **`0.74`** (`-3.18%/año` a `10% vol`).

## 3. Simulación FTMO Swing 100K (Con vs Sin Swap `6,65%` sobre Núcleo Macro calibrado `0,65x`)

| `R_base` (USD diario) | Sin Swap: `P(cobro)` / `EV` / `EV/mes` / `Q_DLL` | **Con Swap `6,65%`: `P(cobro)` / `EV` / `EV/mes` / `Q_DLL`** |
|---:|---|---|
| `$400` | `53.3%` / `$+2750` / `$+86/m` / `29%` | **`35.1%`** / **`$+1382`** / **`$+43/m`** / `29%` |
| `$600` | `59.9%` / `$+4139` / `$+192/m` / `20%` | **`41.4%`** / **`$+2398`** / **`$+121/m`** / `37%` |
| `$800` | `37.8%` / `$+2625` / `$+269/m` / `63%` | **`29.5%`** / **`$+1726`** / **`$+176/m`** / `63%` |
| `$1000` | `38.0%` / `$+3102` / `$+404/m` / `62%` | **`30.7%`** / **`$+2136`** / **`$+280/m`** / `62%` |

## 4. Ranking de Venues por Retorno Neto Esperado (`@ 12% vol` objetivo, escenario vivo calibrado conservador)

| Venue / Arquitectura | Capital mínimo | `Sh` vivo c/Carry | Alpha estrategia | Carry / Swap anual | **Retorno Neto Esperado** | `MDD p95` | Ventaja clave |
|---|---|---:|---:|---:|---:|---:|---|
| **1. IBKR Micro Futuros + T-Bills + Lighter** | $75k–$150k+ | **1.34** | +13.40% | +2.65% | **+16.0% / año** | -12.5% | 0% recargo swap; 85% margen en SGOV (+4,15%); requiere >=$75k por tamaño contratos |
| **2. IBKR ETFs 1x Cash + T-Bills + Lighter** | $10k–$75k | **1.19** | +13.40% | +0.85% | **+14.2% / año** | -12.5% | 0% swap hasta 1x cash; EWG/EWQ exactos 11:25 ET = 17:25 CET; granularidad desde $1 |
| **3. CFD Personal (Dukascopy/Pepperstone)** | $5k–$50k | **0.85** | +13.40% | -3.18% | **+10.2% / año** | -14.8% | Paga swap 6,65%/año sobre nocional largo abierto y pierde interés T-bill en caja ociosa |
| **4. FTMO Swing 100K (con Swap 6,65%)** | $580 fee (acotado) | **0.48** | +5.53% | -1.67% | +$280/mes (sobre $580) | -10.0% | DLL -5% y ML -10% más swap -6,65% reducen mucho la ventaja vs cuenta propia |
| **5. Prop Futuros Intradía (Lucid/Topstep)** | $150–$215 fee | **0.40** | +0.00% | +0.00% | +$54–$90/mes lateral | -4.5% | Prohíbe overnight (cierre 16:40 ET): incompatible con IBS/TEMPORADA/CRIPTO; sólo opción lateral |

## 5. Hoja de ruta exacta de implementación por tramo de capital
- **`$10.000 – $75.000` (Máximo retorno neto sin swap):** **`IBKR ETFs (70%–75% capital)` + `Lighter / Binance Post-Only (25%–30% capital)`**.
  - `IBS_US2`: `DIA` + `IWM` a las `15:55–16:00 ET` (`0%` swap hasta `1,0x` efectivo).
  - `TEMPORADA_INTL4`: `EWG` (DAX) + `EWQ` (CAC) ejecutados en vivo a las **`11:25 ET` = `17:25 CET`** (coincide exacto con el cierre europeo M1!); para `JPN` (`EWJ` o `1321.T` Tokio) y `AUS` (`EWA` o `IOZ.AX` ASX). El efectivo ocioso (`~55%–60%` del tiempo) queda en **`SGOV`/`BIL`** cobrando `+4,15%/año`.
  - `CRIPTO_COMBO`: `Lighter` (`0 bps` maker, `Sh=1.74` hist) o `Binance USDT-M Post-Only` (`$3.000` mínimo).
- **`>= $75.000 – $150.000+` (Máxima eficiencia total):** **`IBKR Micro Futuros (`MYM`, `M2K`, `FESX`/`FDXM`, `MNK`) + Colateral T-Bills (`SGOV`) + `Lighter`**. `85%` del capital gana `4,15%` en T-bills simultáneamente sobre todo el margen.
- **Qué evitar:** operar estas patas largas en **CFDs personales** (regala `~5%/año` en swap + costo de oportunidad de T-bills) o **Props Intradía** (prohíben overnight). **FTMO Swing 100K** sólo tiene sentido como opcionalidad de riesgo acotado (`$580`) con `R_base` alto y enfocado en las patas con mayor `R/noche` (`TEMPORADA_INTL4` e `IBS_RTY/YM`), nunca como vehículo principal de capital.
