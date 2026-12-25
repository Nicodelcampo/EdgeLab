# Hallazgos Cuantitativos en Substack (2 Agentes Helium en Navegador Integrado, 2026-12-22)

- **Estado:** INVESTIGACIÓN WEB COMPLEMENTARIA A `IDEAS.md` (`0` backtests corridos, `0` lecturas de `REP`/`HOLDOUT`, `0` compras/suscripciones pagas/interacciones).
- **Rama:** `feat/ideas-web-neon-20261222`.
- **Cobertura:** 2 subagentes `Gemini Helium (Medium)` navegando la sesión gratuita de Substack — uno en **Futuros/Índices/Oro/FX/Volatilidad** y otro en **Cripto Intradía/Perpetuos/Microestructura (HyroTrader)**.

---

## 1. Hallazgos Más Accionables (Ordenados por Valor Real para EdgeLab)

### A. Nuevas Estrategias y Palancas de Ejecución

1. **`UPBIT_KRW_LISTING_SHORT` (Cripto HyroTrader — Pata Corta Pura, Event-Driven)**
   - **Fuente:** `dima` (*dimaquant.substack.com*, 26 oct 2026) — https://dimaquant.substack.com/p/a-15-sharpe-crypto-short-strategy
   - **Regla:** Ante anuncio oficial de listado spot KRW en Upbit de una moneda con perp USDT en Bybit, esperar la **primera vela diaria roja** (`close(d) < close(d-1)` en cierre `00:00 UTC` / `09:00 KST`, en días `0..2` post-anuncio) y entrar **corto a las `01:00 UTC`**. Hard stop en el máximo del pump (tope `+25%`, sizing `0,5%–0,75%` riesgo/trade para HyroTrader). Salida `< 24h`: `12h–24h` (base autor: `3d`). Frecuencia: **`~6,7 ops/mes`** (`~80`/año en `2025–2026`).
   - **Evidencia (`2020–oct 2026`, `30 bps` RT + funding real + deslistados):** `2025–2026` **Sharpe neto `1,50`**, CAGR `14,6%`, DD `-7,7%`, WR `67%`, **`+90 bps` netos en `12h` / `+280 bps` netos en `3d`** (placebos aleatorios `-10 bps`, pumps no-Upbit `-20 bps`).
   - **Datos:** Perps y funding **en disco**; falta histórico de anuncios Upbit KRW (público). **Riesgo:** funding cuesta `4×` más que fees (`-110 bps/op`), liquidez fina en small-caps y dependencia de la cadencia de listings post-2025.

2. **`QUEUE_2X_MAKER_TAKER_OVERLAY` (Módulo de Ejecución para Bots Bybit / HyroTrader)**
   - **Fuente:** *The Microstructure Lab* (17 nov y 17 dic 2026) — https://themicrostructurelab.substack.com/p/how-to-use-the-visible-order-book y https://themicrostructurelab.substack.com/p/the-mathematics-of-the-order-book
   - **Regla:** Si `own_queue < 2× opposite_queue` en L1, postear **límite maker `1 bp` detrás** (`5–30s`); si `own_queue >= 2× opposite_queue` (selección adversa fuerte), **cruzar a mercado** inmediatamente. Complemento taker: esperar `<= 2 min` hasta que `s * I_t >= theta` (`0,9` BTC/ETH, `0,7` SOL, `0,5` BNB/XRP/DOGE).
   - **Evidencia:** Ganó `6/6` días OOS (`11,6M` órdenes OKX BTC perp) y **duplicó la captura neta (`3,5 → 6,8 bps`)** en estrategias de `20 bps` con abandono a `30s`; el timing `2m` ahorró `0,3–0,8 bps` en **todos** los meses OOS (`may–nov 2026`). Trivial de implementar en vivo vía WebSocket L1 de Bybit.

3. **`AUDITORIA_TICK_NOISE_AREA_QQQ_1X` (Ajuste Crítico para nuestra Idea #1 de `IDEAS.md`!)**
   - **Fuente:** *Fill or Kill* — https://substack.com/home/post/p-228794136
   - **Hallazgo:** Auditoría tick-level con NBBO real + `127 ms` de latencia sobre `Noise Area` (Zarattini-Aziz-Barbon): el sizing `4×` vol-targeted en `SPY` cae a **`0,55` Sharpe / `44,2%` DD**, mientras **`1× QQQ` sin apalancar** sostiene **`1,04` Sharpe (`1,07` OOS `2023–2026`, `1,15` post-publicación mayo 2024+)**. *Implicación directa para Claude:* priorizar `MNQ` (`1×` / riesgo fijo) sobre `ES` vol-targeted `4×` al probar Idea #1.

4. **`ML_MEAN_REVERSION_30M_INDICES_Y_1H_CRIPTO` (OOS Congelado 3 Años)**
   - **Fuente:** *Delphic Alpha* (10 nov 2026) — https://substack.com/home/post/p-224112481 / https://delphicalpha.substack.com/p/the-mean-reversion-atlas-a-recipe
   - **Hallazgo:** Sobre `15.984–27.600` modelos walk-forward (refit cada `84d`) con **OOS congelado `oct 2023–oct 2026`** (`1–6 bps` RT), **solo dos clases intradía** fueron rentables los 3 años OOS: **Futuros de Índices `30m`** (**Sharpe OOS neto `0,53–1,11`**, top `0,83 → 0,78`) y **Cripto `1H`** (**Sharpe OOS neto `0,37–0,88`**), mientras `1H` acciones US (`-1,14`) y `1H` energía (`-1,06`) colapsaron. Datos **100% en disco** (`ES/NQ/YM/RTY` y Binance `1H`). **Riesgo:** código tras paywall y sesgo alcista en 2023–2026 (`Sh largo 0,92 vs corto -0,42`).

5. **`MONDAY_INTRADAY_SHORT_VOL_SVXY` (`VIX <= VIX3M` viernes → Largo `SVXY` `09:30–16:00 ET`)**
   - **Fuente:** *Lay Quant* (19 ene 2026) — https://substack.com/home/post/p-185108643
   - **Regla:** Si al cierre del viernes `VIX <= VIX3M` (contango), comprar `SVXY` a las `09:30 ET` MOO y vender a las `16:00 ET` MOC (`~4 ops/mes`). Reporta **`+30 bps/op`**, **Sharpe `1,6–1,9`**, `p ≈ 0,013` vs mar–vie (`VIX` sube overnight el lunes `77%` y revierte intradía `65%`). **Límite:** para capital propio/IBKR (o `VXM` si está habilitado en prop); faltan datos `open/close` de `SVXY` y tabla exacta pre/post-2018.

6. **`GOLD_SQUEEZE_BREAKOUT_MGC` (`GC 60m` → `MGC 1m`, plano `16:40 NY`)**
   - **Fuente:** *Empirica Lab* (18 dic 2026) — https://substack.com/home/post/p-224744477
   - **Regla:** Squeeze Bollinger `(20, 2.0)` dentro de Keltner `(20, 1.5 ATR)` en `GC 60m`, ruptura alcista sobre máximo del squeeze con `close > SMA200` y `linreg_mom(20) > 0` creciente, stop `3 ATR` (tope `$350`), target `6 ATR`, plano `< 16:40 NY` (`~4,1 ops/mes`). Reporta `+$9.878` (`+$8.231` a `3×` costos) en `sep 2023–sep 2026` (`Sh 1,54`). Datos **100% en disco**. **Alerta fuerte:** seleccionado de `43.905+` corridas, `long-only` en rally histórico del oro y `5` trades explican `58%` del PnL.

7. **Otros ángulos con cautela:**
   - *Closed-Market Stock Perpetuals LightGBM* (`blog.aperiodic.io/p/closed-market-stock-perps`, nov 2026): OOS IC `5,2%` fuera de horario NYSE vs `-0,3%` RTH, `+11 bps` neto a `3 bps` RT (`Sh 3,2`), pero inviable como taker (`10–20 bps`), decaimiento rápido y capacidad mínima.
   - *Composite Microstructure BTC-Beta Hedged* (`blog.aperiodic.io/p/microstructure-5-minute-vs-daily`, dic 2026): `38,3 bps` breakeven OOS (`Sh 0,80` neto, `15d` hold) + prueba que `5m` imbalance (`0,77 bps`) y `1H OI` (`-1,83 bps`) solos NO superan spread taker.
   - *Crypto Stat-Arb 4H `TS Mom + XS Reversal*vol_z`* (`substack.com/home/post/p-193128925`, abr 2026): `Sh 2,10` reportado en `2022–2026`, **pero** pondera por Sharpe *in-sample* (re-testear solo *equal-weight* / walk-forward).
   - *0DTE Lunchtime Iron Condor & 60m ORB Credit Spreads* (*Math & Markets* / *Quantish*): solo para cuenta de opciones (fuera de futuros prop puros) y el primero usa Black-Scholes sin skew/bid-ask real.

---

## 2. Resultados Negativos Verificados en Substack (Ahorro Directo de Cómputo)

- **`dima` (`dimaquant.substack.com/p/do-crypto-calendar-effects-actually`):** probó **14 mitos de calendario/horarios cripto** (dump `10am NY`, sesiones US vs Asia, pre-funding) → **todos fallan tras `5 bps/lado`**.
- **`hengyan quantitative` (`substack.com/home/post/p-229439390`):** filtro de ancho de banda VWAP Londres en `@6E` (`2020–2026`) → **colapsó a PF `0,24–0,88` en 2026 OOS**.
- **`Theta Desk` (`substack.com/home/post/p-213636126`, `p-228505962`):** en `SPXW` 0DTE con NBBO real 1m (`2022–2026`), spread crudo `09:35` pierde `-$4,67/op`, `50% TP` destruye `-$10,59/op`, y entradas de tarde en días FOMC pierden `-$147`.

---

## 3. Top Publicaciones Quant de Substack que Vale Seguir

- **Futuros / Opciones / Multi-Activo:**
  1. **Quant Trading Rules (Quantitativo)** — `https://www.quantitativo.com`
  2. **Fill or Kill** — `https://fillorkillresearch.substack.com` (auditorías tick-level/NBBO brutales)
  3. **Delphic Alpha** — `https://delphicalpha.substack.com` (OOS congelados de 3 años)
  4. **Math & Markets** — `https://mathandmarkets.com` (0DTE / VRP / `VIX1D`)
  5. **Theta Desk** — `https://thetadesk.substack.com` (NBBO real 1m en opciones)
  6. **hengyan quantitative** — `https://hengyanquant.substack.com` (futuros CME intradía OOS)
  7. **Empirica Lab** — `https://empiricalab.substack.com` (micro-futuros `MGC` con estrés `3×`)
- **Cripto / Perpetuos / Microestructura:**
  1. **Unexpected Correlations by Aperiodic** — `https://blog.aperiodic.io/` *(gratis, nivel institucional)*
  2. **dima** — `https://dimaquant.substack.com/` *(gratis, perps con deslistados y funding real)*
  3. **The Microstructure Lab** — `https://themicrostructurelab.substack.com/` *(orderbook/colas/OFI)*
  4. **AI & Quant Edge** — `https://aiquantedge.substack.com/` *(higiene de ejecución en perps)*
