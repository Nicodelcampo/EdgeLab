# 15 Estrategias Intradía Nuevas para Props (Investigación Web en Navegador Integrado, 2026-12-22)

- **Estado:** PROPUESTA DE INVESTIGACIÓN WEB (`0` backtests corridos, `0` kernels, `0` lecturas de `REP` ni `HOLDOUT`, `0` cuentas/logins/descargas de programas).
- **Rama:** `feat/ideas-web-neon-20261222` (rama propia, sin tocar `motor/fichas-20261221` ni `E:\EdgeLab-rev1206`).
- **Cobertura de los 4 ejes solicitados:** (1) Papers académicos 2023–2026 (arXiv/SFI/JoF/BoC/BIS/RoF/GFJ/EJ/FRL), (2) Blogs y foros quant con reglas exactas y OOS (Concretum, Quantitativo, Quantpedia, QuantConnect), (3) Flujos institucionales y calendario (Gotobi Tokio, Subastas Tesoro `13:00 ET`, FX Fixings W-shape, rebalanceo ETFs commodities), (4) Cripto intradía para **HyroTrader** (Deribit `08:00 UTC`, BRRNY/sesión US, basis clamp perpetuos, cascadas subcríticas + OI flush, flujos on-chain `1–6h`, volatilidad cripto fin de semana → lunes).
- **Anti-duplicación verificada:** Cruzado contra los 531 factores de `docs/research/FACTORES.jsonl` (180 `NO_REPETIR`) y las 88 ideas de `docs/research/ideas_masivas_20261221/LISTA.md`. Ninguna de las 15 repite estrategias ya medidas o descartadas.
- **Criterios de ordenamiento (1 → 15):** (i) solidez del mecanismo económico/flujo forzado, (ii) cobertura de huecos de EdgeLab (lados cortos, FX, energía, metales, cripto descorrelacionado), (iii) margen esperado frente a costos reales medidos en EdgeLab, (iv) disponibilidad inmediata de datos en disco (`< 2026-10-01`) o vía API pública gratuita, y (v) compatibilidad directa con `LucidFlex`/`Tradeify` (planas `< 16:40 NY`, `>= 4 ops/mes`) o `HyroTrader` (Bybit perps USDT, DD estático `5%` diario / `10%` total).

---

## Tabla Resumen (Top 15 Ordenado)

| # | Código / Nombre | Tema | Mercados | Lado | Frec. est. | Datos en EdgeLab | Prioridad de prueba (`DESC`) |
|---:|---|---|---|---|---:|---|---|
| **1** | `NOISE_AREA_MOM_30M` (Zarattini-Aziz-Barbon 2024/25) | Acad+Blog | `ES, NQ, YM, RTY` (+ multi-futuros) | **L + S** | `20–38/m` | **100% en disco** | **INMEDIATA** (cubre lado corto + OOS 2024–25) |
| **2** | `TOKYO_GOTOBI_6J_PRE_POST` (Bessho et al. 2023) | Flujos | `6J` (`USDJPY`) | **L + S** | `6–10/m` | **100% en disco** | **INMEDIATA** (`6J` barato `1,15t`, 0 corr equity) |
| **3** | `FAST_ALPHA_5M_OVERLAY_ATR_OPEN` (Pagani-Zarattini 2026) | Blog OOS | `ES, NQ, YM, RTY` | **L + S** | `20–30/m` | **100% en disco** | **ALTA** (regla + palanca de ejecución 5m) |
| **4** | `TREASURY_AUCTION_1300_FX_SPILLOVER` (BoC Nov 2025) | Acad+Flujo | Señal `ZN` → operar `6J, 6E, 6B` | **L + S** | `5–6/m` | **100% en disco** (+ cal. pub.) | **ALTA** (evita costo de `ZN`, opera FX barato) |
| **5** | `DERIBIT_0800_EXPIRY_GAMMA_REVERSAL` (Weiss et al. 2026) | Cripto Hyro | `BTCUSDT, ETHUSDT` (Bybit) | **L + S** | `8–20/m` | M1/15m sí; falta OI/GEX Deribit (API gratis) | **ALTA** (flujo forzado `$50M/año` en `08:00 UTC`) |
| **6** | `FX_FIXING_W_SHAPE_CONDICIONAL` (JoF 2024) | Acad+Flujo | `6E, 6B, 6J` | **L + S** | `6–12/m` | **100% en disco** | **MEDIA-ALTA** (solo días alta vol / pasivo) |
| **7** | `CRYPTO_WEEKEND_VOL_MONDAY_EXPANSION` (Oct 2026) | Acad+Cripto | Señal `BTC/ETH/XRP` → `ES, GC, BTC` | **L + S** | `4/m` | **100% en disco** | **MEDIA-ALTA** (régimen post-ETF 2024–26) |
| **8** | `CRYPTO_BRRNY_FLOW_AND_2100_UTC` (CFB + Quantpedia) | Cripto Hyro | `BTCUSDT, ETHUSDT` (Bybit) | **L + S** | `8–12/m` | M1/15m sí; flujos IBIT gratis | **MEDIA-ALTA** (requiere orden maker `4 bps`) |
| **9** | `CRYPTO_PERP_BASIS_CLAMP_MEANREV` (He et al. Sep 2026) | Cripto Hyro | Top-10 perps Bybit (`BTC/ETH/SOL/BNB/DOGE/ADA`) | **L + S** | `6–15/m` | Perp+fund sí; falta spot `15m/1H` (API gratis) | **MEDIA** (solo colas extremas post-2022) |
| **10** | `CRYPTO_POST_CASCADE_30M_OI_FLUSH` (Garcia Seuma + Sepper 2026) | Cripto Hyro | `BTC, ETH, SOL` (top líquidos) | **L** | `4–6/m` | Perp sí; falta `OI 5m` Bybit/Binance (API gratis) | **MEDIA** (corrige falla de `S3_LIQUIDACION`) |
| **11** | `LEVERAGED_COMMODITY_ETF_CLOSE_REBAL` (Todorov RoF 2024) | Flujos | `NG, CL` (NYMEX) | **L + S** | `6–10/m` | **100% en disco** | **MEDIA** (energía pura, 0 corr índices) |
| **12** | `ONCHAIN_EXCHANGE_INFLOW_1H_6H` (Chi et al. Sep 2025) | Cripto Hyro | `BTCUSDT, ETHUSDT` (Bybit) | **L + S** | `10–25/m` | Falta flujo on-chain horario (externo) | **MEDIA** (señal 100% externa, pata corta ETH) |
| **13** | `GOLD_SILVER_SHFE_NIGHT_SPILLOVER` (GFJ 2025) | Acad | `GC, SI` (`MGC/MSI`) | **L + S** | `10–20/m` | **100% en disco** | **MEDIA-BAJA** (validar margen vs spread `20:00 ET`) |
| **14** | `EIA_1030_3RD_HALF_HOUR_TO_CLOSE_CL` (EJ 2023) | Acad | `CL` (`MCL`) | **L + S** | `4/m` | **100% en disco** | **MEDIA-BAJA** (solo miércoles EIA, `4/m` justo) |
| **15** | `MULTISCALE_CUBIC_TREND_REVERSION_H1` (Aug 2025) | Acad | `ES, NQ, GC, CL, 6E, 6B, 6J` | **L + S** | `15–30/m` | **100% en disco** | **EXPLORATORIA** (ley cúbica `2–4h`, costo exigente) |

---

## Detalle Completo de las 15 Mejores Ideas

### 1. `NOISE_AREA_MOM_30M` — Ruptura de Área de Ruido Horaria con Trailing Stop `max(Banda, VWAP)` (Largo y Corto)
- **Enlace:**
  - Paper SFI N° 24-97 (rev. 22 sep 2025, PDF 43 pp.): https://concretumgroup.com/wp-content/uploads/2026/02/Beat-the-Market.pdf (ficha SFI: https://www.sfi.ch/en/publications/no-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-sp-500-etf-spy)
  - Replicación en futuros `ES`/`NQ` (Quantitativo, 16 ene 2025): https://www.quantitativo.com/p/intraday-momentum-for-es-and-nq
- **Regla exacta:**
  - **Mercados:** `MES`, `MNQ`, `MYM`, `M2K` (extensible a los 14 futuros CME en disco; el paper prueba 33 futuros).
  - **Construcción causal del Área de Ruido (ventana `N = 14` días base; `N = 90` en Quantitativo):** para cada marca semi-horaria `HH:MM` (`10:00, 10:30, ..., 15:30 ET`), calcular `sigma_{t,HH:MM} = media_N(|Close_{t-i,HH:MM} / Open_{t-i,09:30} - 1|)`.
  - **Bandas ajustadas por gap:** `Upper = max(Open_{t,09:30}, Close_{t-1,16:00}) * (1 + sigma_{t,HH:MM})`; `Lower = min(Open_{t,09:30}, Close_{t-1,16:00}) * (1 - sigma_{t,HH:MM})`.
  - **Entrada (`10:00–15:30 ET`, evaluada SOLO al cierre de velas `:00` y `:30`):** comprar si `Close > Upper`; vender en corto si `Close < Lower` (revierte si cruza la banda opuesta).
  - **Stop y salida:** trailing stop evaluado cada 30 min en `max(Upper, VWAP_RTH)` para largos y `min(Lower, VWAP_RTH)` para cortos (más stop de emergencia prop `1,5 ATR` intrabarra para proteger el límite diario); **cierre plano obligatorio a las `16:00 ET`** (40 min antes de `16:40 NY`).
  - **Frecuencia estimada:** `~20–38 ops/mes` (`1,3–1,8` ops/día en `ES/SPY`).
- **Por qué existiría:** Combina sub-reacción institucional a noticias/desequilibrios intradía (capital lento + efecto disposición) con amplificación por cobertura de dealers en gamma negativa cuando el mercado rompe el rango de ruido esperado para esa hora exacta del día. El trailing `VWAP/Banda` en reloj de 30 min corta rápido los falsos quiebres (`hit rate 37–43%`, `skew +1,22`, payoff `> 2,0`) sin ser barrido por ruido de 1 minuto. *Diferencia clave frente a ORB30/RQ5/Dual Thrust:* la banda varía dinámicamente en cada media hora según el perfil intradía de volatilidad y se ancla al `max/min(Open, PrevClose)`.
- **Evidencia que da la fuente y su período:**
  - `SPY` (mayo 2007–abril 2024, neto IBKR + slippage medido en vivo): **CAGR `19,6%`, Sharpe `1,33` (`1,17` bajo modelo de impacto Kissell-Malamut), Alpha `19,6%`, Beta `-0,07`, Skew `+1,22`, `7.668` ops** (`+12 bps/día`, `t = 5,34`). **2022 bajista: `+24,4%`** (positiva en los 10 peores trimestres del S&P 500; pata corta sola `> +300%` sin filtro VIX/SMA).
  - **OOS post-publicación:** 2024 completo **`+32,2%`**, ene–ago 2025 **`+1,0%`**.
  - **33 futuros globales (ene 2007–sep 2024):** `31/33` positivos, cartera `Sharpe 1,65`; **`ES` `19,8%` CAGR / `Sharpe 1,32`**, **`NQ` `16,8%` CAGR / `Sharpe 1,23`** (`Quantitativo 2010–2025` con `N=90`: **`ES Sh 1,25`, `NQ Sh 1,67`, `+6 bps/op`**).
- **Datos que hacen falta y si los tenemos:** **100% EN DISCO** (`data/m1nt8/{ES,NQ,YM,RTY,EMD,GC,SI,CL,NG,6E,6B,6J}_M1_nonadj_utc.parquet`, con volumen para `VWAP_RTH`).
- **Costo contra movimiento esperado:** En RTH (`10:00–16:00 ET`), `MES` cuesta `~1,1t` + comisión (`~1,2–1,8 bps` RT) y `MNQ` `~3,6t` + comisión (`~2,2–3,0 bps` RT). La fuente reporta `+2` a `+6 bps/op` netos en `ES`/`NQ` (`+12 bps/día` promedio en `SPY`, `payoff 2,09–2,25`), dejando margen positivo en `ES`/`NQ` (más holgado con `N=90` y `MNQ`/`MES` que con `RTY`).
- **Principal motivo para dudar:** En la replicación de Quantitativo, `ES` base (`N=14`) estuvo prácticamente plano entre 2010 y 2017 y aceleró fuerte desde 2018 (posible dependencia de regímenes de mayor volatilidad intradía/0DTE); además, al hacerse viral en 2024–2025 existe riesgo de crowding en las marcas exactas `:00/:30` y el stop revisado solo cada 30 min puede sufrir colas intrabarra sin un tope duro de emergencia.

---

### 2. `TOKYO_GOTOBI_6J_PRE_POST` — Anomalía de Pagos *Goto-barai* en el Tokyo Fix `09:55 JST` (`6J`)
- **Enlace:**
  - Bessho, Sugimoto & Suzuki (29 ene 2023, HTML completo): https://arxiv.org/html/2301.13204v1
  - Ito & Yamada (NBER WP 22820 / *Journal of International Economics* 2017, PDF completo): https://business.columbia.edu/sites/default/files-efs/imce-uploads/Research/Research_Papers/WP_352.Ito-Yamada.Tokyo_Fixing_Puzzles.pdf
- **Regla exacta:**
  - **Mercado:** Futuro CME Yen japonés `6J` (o micro `M6J`, inverso de `USDJPY`).
  - **Calendario:** Días **Gotobi** (5, 10, 15, 20, 25, 30 de cada mes; si cae feriado japonés o fin de semana, se adelanta al día hábil previo en Tokio), martes a viernes (`~5–6` fechas/mes = **`10–12` operaciones/mes** si se operan ambas patas).
  - **Pata 1 (Pre-fix — venta `6J` / compra `USDJPY`):** entrar corto `6J` a las `18:30 ET` (evitando el spread de reapertura `18:05 ET`; el paper usa `03:00 JST = 13:00/14:00 ET`, pero la segunda mitad de la sesión CME permite mantenerlo 100% plano antes de `16:40 NY` sin cruzar el corte diario; opcional filtro de tendencia `MA25/MA100` en M1), salir a las **`09:54 JST` (`19:54 EST / 20:54 EDT`)** con stop `0,75 ATR`.
  - **Pata 2 (Post-fix — compra `6J` / venta `USDJPY`):** si `6J` cayó en la ventana pre-fix (confirmando presión compradora de USD), entrar largo `6J` a las **`09:55 JST` (`19:55 EST / 20:55 EDT`)** y salir a las **`12:00 JST` (`22:00 EST / 23:00 EDT`)**, stop `0,50–0,75 ATR`. Ambas patas quedan **planas 18 horas antes de `16:40 NY`**.
- **Por qué existiría:** Costumbre comercial japonesa (*Goto-barai*): los importadores japoneses liquidan facturas en USD en días múltiplos de 5 al tipo oficial **TTM de las `09:55 JST`**. Los bancos locales pre-compran USD antes de las `09:55 JST` (depreciando `6J`) y descargan inventario excedente inmediatamente después de las `09:55 JST` (rebotando `6J`). Flujo comercial real, 0% correlacionado con renta variable US.
- **Evidencia que da la fuente y su período:**
  - Bessho et al. (2023, EBS `USDJPY`, **ene 2018–dic 2020**, `185` días Gotobi vs `185` no-Gotobi, **neto de bid-ask**): H1 sin filtro `PF 1,46`, `WR 60%`, `+545 pips` (no-Gotobi `PF 0,51`, `-520 pips`); H1 con cruce `25m/100m` `PF 2,62`, `WR 68%`; H2 post-fix `N = 113`, **`PF 2,09`, `PR 1,51`, `WR 57%`, `+345 pips`**; combinado H1+H2 `N = 167`, **`PF 2,60`, `PR 1,48`, `WR 63%`, `+4,85 pips/op` (`~4,8 bps`)**.
  - Ito & Yamada (1999–2013, `4.111` días): probabilidad de salto en `09:55 JST` = `27,6%` en días 5/10 y `53,8%` a fin de mes (`t = 42,5`).
- **Datos que hacen falta y si los tenemos:** **100% EN DISCO** (`data/m1nt8/6J_M1_nonadj_utc.parquet`, con ajuste DST EE.UU. vs Japón sin DST y calendario de feriados de Japón — librería `holidays` o tabla pública). También descargable en Dukascopy `USDJPY` M1 bid/ask.
- **Costo contra movimiento esperado:** En nuestra medición real (`costo_1805_multiactivo_20261221`), **`6J` es uno de los futuros más baratos del CME a las `18:30–22:00 ET`: `1,15–1,20 ticks` (`~0,8–1,1 bps` + comisión)**, frente a `+3,0` a `+4,85 pips/op` (`~3–5 bps`) netos documentados en 2018–2020 (ratio bruto/costo `~3×–4×`).
- **Principal motivo para dudar:** Ito & Yamada ya documentaron compresión del markup bancario tras 2008 y Bessho et al. solo cubren 2018–2020 (3 años). En 2022–2026 la anomalía es muy conocida por bots retail en Japón (crowding que puede adelantar la entrada o achatar la reversión post-`09:55`), y restringir H1 a `18:30–19:54 ET` recorta parte del tramo `03:00–08:30 JST`.

---

### 3. `FAST_ALPHA_5M_OVERLAY_ATR_OPEN` — Ruptura `Open ± 0,5 ATR14` (15m) con Overlay de Retroceso 5m (Largo y Corto)
- **Enlace:**
  - Pagani & Zarattini (Concretum Group, QuanTips #2, 16 feb 2026, PDF): https://concretumgroup.com/wp-content/uploads/2026/02/Improving-Performance-with-Fast-Alphas-A-Tactical-Overlay-for-Intraday-Trend-Trading.pdf (artículo: https://concretumgroup.com/quantip-improving-performance-with-fast-alphas-a-tactical-overlay-for-intraday-trend-trading/)
  - Análisis asimétrico largo/corto EOD vs overnight (Pagani, 2026): https://concretumgroup.com/breaking-the-rules-of-intraday-trading/
- **Regla exacta:**
  - **Mercados:** `MES`, `MNQ`, `MYM`, `M2K`, `09:30–16:00 ET`, **plana a las `16:00 ET`**.
  - **Bandas de apertura:** `Upper = Open_{09:30} + 0,5 * ATR(14)` diario (Wilder); `Lower = Open_{09:30} - 0,5 * ATR(14)`.
  - **Señal base (velas de 15 min `HH:00, :15, :30, :45`):** dispara largo si `Close_15m > Upper`, corto si `Close_15m < Lower`. Stop estructural en **`Open_{09:30}`**.
  - **Overlay Fast-Alpha 5m (diferenciador clave):** tras dispararse la ruptura 15m, **posponer la entrada** hasta que cierre una sola vela de 5 min contraria (`ret_5m < 0` para entrar largo; `ret_5m > 0` para entrar corto). *(En EdgeLab probar también con y sin postergación del stop en `Open` por control de cola).*
  - **Frecuencia estimada:** `~20–30 ops/mes`.
- **Por qué existiría:** La reversión a 1 vela de 5 minutos (`S_t = -sign(R_t)`) tiene un alfa bruto enorme (`Sharpe 2,10` bruto) que muere solo por rotación (`78,8 ops/día`), pero usado como **filtro de timing/ejecución sobre una ruptura lenta de tendencia intradía**, captura la reversión de microestructura sin sumar una sola operación ni comisiones extra. Además evita el sesgo de selección adversa de las órdenes límite pasivas porque exige confirmación previa de ruptura `0,5 ATR`.
- **Evidencia que da la fuente y su período:**
  - `SPY` (**ene 2007–ene 2026**, 19 años, IQFeed M5 + Norgate): reversión 5m sola `31,9%` CAGR bruto → `-0,7%` neto (`Sh 0,01`). Ruptura base `Open ± 0,5 ATR` neta: **`13,3%` CAGR, Sharpe `0,87`** (bruto `2006–2026`: largo `7,3% / Sh 0,76`, corto `6,3% / Sh 0,52`, ambos positivos en EOD puro!). Con el **Overlay 5m**: **`15,3%` CAGR, Sharpe `0,99`** (`+200 bps/año` netos adicionales).
- **Datos que hacen falta y si los tenemos:** **100% EN DISCO** (`data/m1nt8/{ES,NQ,YM,RTY}_M1_nonadj_utc.parquet`, agregable a M5 y M15).
- **Costo contra movimiento esperado:** En `MES`/`MNQ` RTH el costo es `~1,2–2,5 bps` RT (`~0,015–0,025 ATR`). Con stop estructural de `0,5 ATR`, el costo pesa apenas `~0,03–0,05 R` por viaje, muy por debajo del retorno esperado de una ruptura tendencial intradía.
- **Principal motivo para dudar:** La fuente descontó comisiones IBKR + tasas SEC pero **0 slippage**; además, posponer la ejecución del stop-loss esperando una vela de 5m favorable puede agravar la pérdida exacta en días de quiebre violento en V invertida (por eso conviene medir el overlay en la entrada separado del stop).

---

### 4. `TREASURY_AUCTION_1300_FX_SPILLOVER` — Shock de Demanda en Subastas del Tesoro US (`13:00 ET`) Operado en Divisas Baratas (`6J, 6E, 6B`)
- **Enlace:** Krohn, Uthemann, Vala & Yang (3 nov 2025, Bank of Canada Staff Working Paper 2025-29, PDF 56 pp.): https://www.bankofcanada.ca/wp-content/uploads/2025/11/swp2025-29.pdf
- **Regla exacta:**
  - **Eventos:** Todas las subastas nominales del Tesoro US a las `13:00 ET` (`2Y, 3Y, 5Y, 7Y, 10Y, 20Y, 30Y`, ~`65–70` subastas/año = **`~5,5 ops/mes`**).
  - **Señal causal (`D_t`):** retorno logarítmico de `ZN` entre `12:50 ET` y `13:10 ET` (`p_{13:10} - p_{12:50}`), estandarizado por su desvío rodante de 60 subastas (`|z| >= 0,75` o `1,0`). **Filtro de régimen post-2020 (Table VII):** operar cuando la correlación intradía `5m` previa entre `ES` y `ZN` es positiva ("risky days", donde el traspaso a FX es `2,5×` mayor).
  - **Entrada (`13:11 ET`):** **si `D_t > 0`** (demanda sorpresa fuerte en Tesoros → USD se deprecia), comprar canasta de divisas baratas **`6J` (mayor sensibilidad) + `6E` + `6B`**; **si `D_t < 0`**, vender en corto `6J + 6E + 6B`.
  - **Salida y stop:** stop `1,0 ATR` intradía; **cierre plano a las `16:35 ET`** (`< 16:40 NY`).
- **Por qué existiría:** Arbitraje de hábitat preferido segmentado (Greenwood et al. 2023): cuando inversores indirectos/extranjeros absorben sorpresivamente una subasta del Tesoro, los arbitrajistas globales con balance limitado liberan riesgo de duración USD y rebalancean gradualmente hacia FX carry y bonos soberanos extranjeros. *Por qué supera nuestro descarte previo de subastas:* antes operábamos `ZN/ZB` (donde el costo es `0,12–0,13 ATR`!); aquí `ZN` es solo el **sensor de demanda** y ejecutamos en **`6J/6E/6B`**, que cuestan `5×` menos en ATR y presentan deriva post-subasta.
- **Evidencia que da la fuente y su período:**
  - `1.395` subastas (**2004–2024**): por cada `1 SD` de `D_t`, el impacto FX `12:50–13:10` es **`+4,09 bps` en `6J` (`SE 0,43, R² = 0,23`)**, `+2,12 bps` en `6E`, `+1,88 bps` en `6B`, y la **deriva post-subasta continúa creciendo por encima de `+5 bps` en `t+1`** (alcanzando `~20 bps` en días 7–10). Placebo de 10.000 días no-subasta a las `13:00 ET`: `-0,25 bps` (nulo). En días con correlación `ES–ZN` positiva ("risky days", dominantes post-2020), el efecto FX sube a **`~3,5 bps` iniciales (`~2,5×` vs días seguros)**.
- **Datos que hacen falta y si los tenemos:** **100% EN DISCO** (`ZN, 6J, 6E, 6B, ES` M1 NT8 `2006–2026`); solo hace falta el calendario histórico público gratuito de fechas/horas de subastas de TreasuryDirect (`api.fiscaldata.treasury.gov`, 100% abierto sin clave).
- **Costo contra movimiento esperado:** En `6J/6E/6B` a las `13:10–16:35 ET`, el spread real es `~1,0–1,2 ticks` (`~0,8–1,1 bps` RT). En shocks `>= 1,5 SD` (`6–10+ bps` de shock inicial + continuación de la tarde), el movimiento esperado supera `2×–4×` la fricción; en shocks chicos (`< 0,75 SD`) el costo se lo comería.
- **Principal motivo para dudar:** Gran parte del impacto (`+4,09 bps` en `6J`) ocurre **contemporáneamente** entre `12:50` y `13:10 ET`; entrar a las `13:11 ET` depende de cuánto de la deriva post-subasta (`t+0` tarde → `t+1`) se materializa ya entre `13:11` y `16:35 ET` (y además en crisis 2008–2015 los shocks de *convenience yield* invirtieron el signo, por lo que el filtro de correlación `ES–ZN` es crítico).

---

### 5. `DERIBIT_0800_EXPIRY_GAMMA_REVERSAL` — Reversión Post-Vencimiento de Opciones Deribit (`08:00 UTC`) Bajo Gamma Negativa (HyroTrader)
- **Enlace:**
  - Weiss, Gaudiosi, Zhou & Webb (2026, *Finance Research Letters*, Vol. 107, DOI `10.1016/j.frl.2026.110340`, registro IDEAS/RePEc): https://ideas.repec.org/a/eee/finlet/v107y2026ics1544612326008688.html
  - Especificaciones oficiales Deribit (`07:30–08:00 UTC` TWAP 30m y decaimiento lineal de delta): https://support.deribit.com/hc/en-us/articles/29734325712413-Settlement y https://support.deribit.com/hc/en-us/articles/25944751433757-Delta-decay-during-settlement
- **Regla exacta:**
  - **Mercados (HyroTrader / Bybit perps):** `BTCUSDT` y `ETHUSDT` perpetuos.
  - **Condición previa (`07:25 UTC`):** día de vencimiento relevante en Deribit (viernes semanales/mensuales + vencimientos diarios con OI ATM en percentil `>= P75` de 60 días y GEX estimado negativo en Deribit dentro de `±3%` del spot; **`~8–16 ops/mes`**).
  - **Señal:** observar el desplazamiento direccional forzado `r_pre` durante la ventana de pre-hedging y TWAP de entrega **`06:00–08:00 UTC`** (o `07:00–08:00 UTC`). Exigir `|r_pre| >= 0,5%` (`50 bps`).
  - **Entrada (`08:01 UTC`, orden límite/maker o mercado tras el cierre del TWAP):** operar en **sentido contrario a `r_pre`** (fade de la presión de cobertura de dealers una vez que el contrato expira y el delta se anula).
  - **Salida y stop:** salida fija a las **`12:00 UTC` (`4h`)** o **`14:00 UTC` (`6h`)**; stop duro en **`1,25%`–`1,5%`** (compatible con límite diario `5%` HyroTrader con sizing `<= 1%` de riesgo por operación).
- **Por qué existiría:** Deribit concentra `>80%` del volumen global de opciones cripto y liquida TODAS sus opciones a las **`08:00 UTC`** usando un TWAP de 30 minutos (`07:30–08:00 UTC`) durante el cual el delta de los contratos que vencen decae linealmente a cero. Cuando los market makers llegan cortos de gamma cerca de strikes ATM con alto OI, se ven forzados a cubrir pro-cíclicamente antes de `08:00 UTC`, generando presión temporal en perpetuos y en los exchanges spot del índice que **revierte mecánicamente apenas expiran las opciones a las `08:00 UTC`**.
- **Evidencia que da la fuente y su período:** Weiss et al. (2026, *Finance Research Letters*) documentan una **reversión intradía estadística y económicamente significativa alrededor del vencimiento `08:00 UTC`**, concentrada en días de alto OI ATM y GEX acumulado negativo, con aumentos de volumen en perpetuos y exchanges del índice y **transferencias de riqueza de `~$50 millones/año`** entre lanzadores y compradores de opciones. *(Nota honesta: el PDF completo está tras paywall de Elsevier; las cifras exactas de `bps/op` y período exacto no figuran en el abstract público).*
- **Datos que hacen falta y si los tenemos:** Velas `1m/15m/1H` de `BTCUSDT` y `ETHUSDT` **YA EN DISCO**. **Falta:** snapshot histórico diario (`07:00 UTC`) de OI/strikes/gamma de opciones Deribit — **disponible vía API pública gratuita de Deribit** (`public/get_book_summary_by_currency`, `public/get_last_trades_by_currency_and_time` / historia en Tardis/Deribit history API), o versión inicial proxy en `DESC` usando días de vencimiento semanal/mensual de viernes `08:00 UTC` (`~4–5 ops/mes`) sin OI!
- **Costo contra movimiento esperado:** En Bybit `BTCUSDT`/`ETHUSDT`, taker RT = `10–11 bps` (`4 bps` maker). Filtrando por `|r_pre| >= 50 bps` en días de vencimiento, una reversión parcial del `40–60%` equivale a `+20 a +40+ bps` brutos (`2×–4×` el costo taker y `5×–10×` maker), sin cruzar el corte de funding `08:00 UTC` (entra a las `08:01 UTC`, paga `0` funding!).
- **Principal motivo para dudar:** Al estar el artículo completo detrás del paywall de Elsevier, desconocemos el `bps/op` exacto post-2024 y si el efecto se redujo tras el crecimiento de opciones sobre `IBIT` en EE.UU. o tras el cambio de proceso de liquidación de opciones inversas de Deribit el 1 de agosto de 2026.

---

### 6. `FX_FIXING_W_SHAPE_CONDICIONAL` — Reversión Condicional en Forma de "W" Alrededor de Fixings FX (`6E, 6B, 6J`)
- **Enlace:**
  - Krohn, Mueller & Whelan (2024, *Journal of Finance* 79(1), pp. 541–578; manuscrito aceptado completo 54 pp.): https://wrap.warwick.ac.uk/id/eprint/177333/1/WRAP-foreign-exchange-fixings-returns-around-clock-Mueller-2023.pdf
  - Bank of Canada SWP 2021-48 (PDF): https://www.bankofcanada.ca/wp-content/uploads/2021/10/swp2021-48.pdf
- **Regla exacta:**
  - **Mercados:** `6E`, `6B` (en ventana Europa; `6J` solo en Tokio, **excluido post-Londres** porque el yen deprecia `-1,16 bps` tras el fix de Londres!).
  - **Filtro condicional obligatorio (clave para superar spread — Table VIII):** operar **SOLO** los días en que (a) la volatilidad FX previa (`ATR5/ATR20`) o el VIX están en el quintil superior (`>= P80`), **Y/O** (b) el movimiento pre-fix (`02:00–08:00 ET` para Europa; `18:30–19:55/20:55 ET` para Tokio) muestra depreciación fuerte de la divisa (`<= -0,50 ATR`), garantizando `~6–12 ops/mes` en vez de operar a ciegas todos los días.
  - **Entrada y salida (100% planas `< 16:40 NY`):**
    - *Pata Post-Londres (`6E`, `6B`):* entrar largo a las **`11:03 ET`** (tras el cierre de la ventana WM/R `15:57:30–16:02:30` Londres) con orden límite pasiva (`bid`) y respaldo a mercado `11:05`, salir a las **`16:00 ET`**, stop `0,75 ATR`.
    - *Pata Post-Tokio (`6J`, `6E`, `6B`):* entrar largo a las **`09:56 JST` (`19:56 EST / 20:56 EDT`)** y salir a las **`02:00 ET`**, stop `0,75 ATR`.
- **Por qué existiría:** Demanda incondicional de USD por usuarios finales en los 3 fixings de referencia (desequilibrio inter-dealer mediano `~$20M`, `6–10%` del volumen del fix de Londres). Los dealers con balance restringido acumulan USD antes de cada fix y lo descargan inmediatamente después — en días de alta volatilidad el costo de inventario de los dealers se dispara y la reversión post-fix crece hasta `5×`. *Diferencia con nuestro descarte previo:* solo probamos fixing de fin de mes (`1/mes`); nunca probamos las ventanas diarias condicionadas a alta volatilidad / desplazamiento pre-fix.
- **Evidencia que da la fuente y su período:**
  - `1999–2019` (`5.264` días, G9 spot + CME futures `2006–2019`): estrategia Europa bruta en `EUR` **`+6,26 bps/día` (`t = 9,95`, `15,6%/año`, `SR 2,01`)** y `GBP` **`+4,95 bps/día` (`t = 7,96`, `12,4%/año`, `SR 1,57`)**; Tokio `DOL` **`+4,09 bps/día` (`t = 14,46`, `SR 3,17`)**. En **CME FX futures (`2006–2019`, Table III)** el patrón W replica (`pre-T -1,46`, `post-T +1,80`, `pre-E -1,64`, `post-L +0,64 bps`). En días de alta volatilidad FX (Table VIII), la reversión europea alcanza **`29–30 bps`**. Con ejecución pasiva (`LP`, Table X): `GBP +3,95` a `+4,21 bps` (`t = 4,83`).
- **Datos que hacen falta y si los tenemos:** **100% EN DISCO** (`data/m1nt8/{6E,6B,6J}_M1_nonadj_utc.parquet` + `VIX`).
- **Costo contra movimiento esperado:** La propia Table X demuestra que **cruzar el spread todos los días pierde dinero** (`GBP -0,98 bps`, `AUD -7,34 bps`). En futuros CME `6E/6B/6J` el spread medido es `1,1–1,4t` (`~0,9–1,2 bps` RT) — mucho menor que el spread D2C spot — pero **solo** tiene margen real al filtrar por días de alta volatilidad/desplazamiento (`+10 a +30 bps` esperados vs `~1,2 bps` de costo).
- **Principal motivo para dudar:** El paper documenta **decaimiento secular claro en `2014–2019`** (`pre-T -0,63 bps`, `post-T +0,82 bps`, `post-L +0,86 bps`) tras la ampliación de la ventana WM/R a 5 min (feb 2015) y el cambio horario del BCE (jul 2016); podría haberse reducido aún más en `2020–2026`.

---

### 7. `CRYPTO_WEEKEND_VOL_MONDAY_EXPANSION` — Factor de Volatilidad Cripto de Fin de Semana como Disparador de Expansión del Lunes (`ES`, `GC`, `BTC`)
- **Enlace:** Ebadollahyvahed & Umeorah (26 oct 2026, Cardiff University, PDF 35 pp.): https://arxiv.org/abs/2610.35702 (PDF: https://arxiv.org/pdf/2610.35702)
- **Regla exacta:**
  - **Señal causal (calculada domingo `17:55 ET`, 100% libre de lookahead):** varianza de rango (Parkinson / Garman-Klass) de sábado+domingo (`vie 17:00 ET → dom 17:00 ET`) promedio estandarizado (1.er componente común) de `BTCUSDT`, `ETHUSDT` y `XRPUSDT`, expresada como `z-score` de las últimas 26 semanas (`z_wknd`).
  - **Mercados y regla intradía de lunes (`~4 ops/mes`, o `2–3` lunes activos/mes por mercado × 2 mercados = `4–6 ops/mes`):**
    - Cuando `z_wknd >= +0,75` (alto estrés/información de fin de semana), en el lunes siguiente operar **ruptura de rango de apertura (`09:30–10:00 ET` en `ES`/`NQ`; `08:20–08:50 ET` en `GC`)** en dirección de la ruptura (largo o corto), stop en el extremo opuesto (o `1,0 ATR`), **salida plana a las `15:55 ET`**.
    - Complemento para **HyroTrader (`BTCUSDT`)**: en lunes con `z_wknd >= +0,75`, operar ruptura direccional en apertura US (`13:30–14:00 UTC → 20:00 UTC`, stop `1,5%`) aprovechando la expansión de rango.
- **Por qué existiría:** Asimetría de calendario de negociación: los mercados tradicionales cierran el fin de semana mientras cripto cotiza 24/7 absorbiendo noticias geopolíticas, macro y de apetito al riesgo. Tras la institucionalización vía ETFs spot en 2024, el factor común de varianza cripto de fin de semana predice de manera robusta la expansión de rango del lunes en acciones, oro y bonos (mientras la volatilidad del viernes NO tiene poder predictivo). *Diferencia con Idea 48 (`BITCOIN_DE_FIN_DE_SEMANA_A_INDICES`, descartada):* aquella usaba el signo direccional del hueco de BTC (~1/mes); aquí explotamos la **varianza común multi-moneda (`BTC+ETH+XRP`) para predecir expansión de rango (largo o corto) los lunes**, con foco especial en **`GC` (+54% varianza!)**.
- **Evidencia que da la fuente y su período:**
  - `2017–2026` (con quiebre estructural endógeno detectado a fines de 2023): en la era **post-2024**, un aumento de `1 SD` en el factor común cripto de fin de semana predice **`+28%` mayor varianza el lunes en S&P 500, `+54%` en Oro y `+27%` en Tesoros**, reduciendo el error OOS `QLIKE` en **`11%–22%`** incluso controlando por VIX y varianza del viernes (significativo en `9/9` pares cripto–tradicional).
- **Datos que hacen falta y si los tenemos:** **100% EN DISCO** (`crypto_binance_pit_4h`/`1H` para `BTC/ETH/XRP` + `ES/NQ/GC` M1 NT8 `2018–2026`).
- **Costo contra movimiento esperado:** Al dispararse únicamente en lunes donde la varianza esperada es `+28%` a `+54%` superior al promedio, el costo fijo de `MES` (`~1,2 bps`) y `MGC` (`~3t RTH ~1,5–2,0 bps`) cae a una fracción mínima del rango esperado del lunes.
- **Principal motivo para dudar:** El efecto **solo existe desde 2024** (`~100–140` lunes en total hasta hoy, muestra muy corta para potencia estadística en `DESC+REP`), los autores reconocen explícitamente que las interacciones con flujos de ETF no explican el mecanismo (mecanismo aún no resuelto), y predice **varianza/rango**, no dirección — convertir predicción de varianza en retorno direccional intradía depende de que el lunes de alta volatilidad sea tendencial y no un látigo bidireccional.

---

### 8. `CRYPTO_BRRNY_FLOW_AND_2100_UTC` — Flujo de Fijación ETF Spot US (`BRRNY 15:00–16:00 NY`) + Ventana Post-Cierre NYSE (`21:00–23:00 UTC`, HyroTrader)
- **Enlace:**
  - Metodología oficial `CME CF BRRNY` (`15:00–16:00 NY`, referencia de `IBIT, ARKB, BITB, EZBC, BRRR, BTCW`): https://www.cfbenchmarks.com/data/indices/brrny
  - Quantpedia — estacionalidad horaria `21:00–23:00 UTC` (18 feb 2022) y cambio post-ETF (12 nov 2024): https://quantpedia.com/are-there-seasonal-intraday-or-overnight-anomalies-in-bitcoin/ y https://quantpedia.com/how-to-profitably-trade-bitcoins-overnight-sessions/
  - Mallory (May 2026, `arXiv:2605.29309`, vínculo IBIT–BRRNY–CME): https://arxiv.org/abs/2605.29309
- **Regla exacta:**
  - **Mercados (HyroTrader / Bybit):** `BTCUSDT` y `ETHUSDT` perpetuos (ejecución **maker post-only** obligatoria para pagar `4 bps` RT en vez de `11 bps` taker).
  - **Regla condicionada (evita operar 365 días planos):** días hábiles de NYSE (`lun–vie`, excluyendo feriados US) donde:
    - *Variante A (Post-fijación BRRNY / descarga de liquidez):* si `BTC` cayó o subió `>= 1,0%` en la ventana de creación/redención ETF **`15:00–16:00 NY`** (`20:00–21:00 UTC` EST / `19:00–20:00 UTC` EDT) con volumen `>= P75` de 20 días, **entrar a las `16:01 NY` (`21:01 UTC` EST / `20:01 UTC` EDT)** a favor de la ventana estacional post-cierre (o fade si el movimiento fue en contra del flujo ETF de la víspera) y **salir exactamente 2–3 horas después (`23:00–00:00 UTC`)**, stop `1,2%`.
    - *Variante B (Cierre de ventana estacional solo en días rojos RTH US):* comprar `BTCUSDT` a las `21:00 UTC` (post-cierre NYSE, vacío global de bolsas) solo cuando el retorno de la sesión US (`14:30–21:00 UTC`) fue `< -0,5%`, salir a las `23:00 UTC` (o `02:00 UTC`), stop `1,5%`.
  - **Frecuencia estimada:** `~8–12 ops/mes`.
- **Por qué existiría:** Los mayores ETFs spot de Bitcoin (`IBIT`, `ARKB`, `BITB`, `EZBC`) liquidan su NAV y ejecutan creaciones/redenciones institucionales contra el índice **`BRRNY` (`15:00–16:00 NY`)**, concentrando el flujo institucional en la última hora de Wall Street. Inmediatamente después (`21:00–23:00 UTC`), todos los mercados tradicionales (NY, Europa, Tokio, Hong Kong, Sídney) están cerrados y la liquidez cae, generando un vacío de flujo vendedor institucional donde históricamente se concentra una prima alcista de 2 horas.
- **Evidencia que da la fuente y su período:**
  - Quantpedia (`2015-10-09` a `2022-02-03`, BTC/USD horario): comprar `21:00 UTC` y salir `23:00 UTC` generó **`33%` CAGR, `20,93%` vol (Sharpe implícito `~1,58`), `-22,45%` MDD** (mientras `03:00–04:00 UTC` fue la peor hora). La actualización de nov 2024 (`2015–2024`) confirma que tras la llegada de los ETFs (`BITO` oct 2021+), el retorno de la sesión diurna US (`10:00–16:00 EST`) se aplanó mientras la sesión nocturna/post-cierre retuvo la mayor deriva.
- **Datos que hacen falta y si los tenemos:** Velas `1m/15m/1H` de `BTCUSDT`/`ETHUSDT` **YA EN DISCO** (`< 2026-10-01`). Flujos diarios de `IBIT` descargables gratis del endpoint público de BlackRock citado por Mallory (`ishares.com`) o Farside.
- **Costo contra movimiento esperado:** Sin filtro (`365 ops/año`), `33%/año` equivale a apenas **`~9 bps/op`** — **NO cubre `11 bps` taker en Bybit!** Solo es viable si (1) se ejecuta con **órdenes límite maker (`4 bps` RT)** y (2) el filtro condicional (días de estrés/volumen alto en `BRRNY`) eleva el bruto esperado a `>= 20–30 bps/op`.
- **Principal motivo para dudar:** Como ya advertimos, el borde promedio incondicional (`~9 bps/op`) está debajo del fee taker de Bybit; además `21:00–23:00 UTC` fue publicado en 2022 (riesgo de arbitraje/erosión en `2023–2026`), y hay que verificar el desplazamiento de 1 hora por horario de verano US (EDT `20:00 UTC` vs EST `21:00 UTC`).

---

### 9. `CRYPTO_PERP_BASIS_CLAMP_MEANREV` — Reversión Intradía/Multi-Hora de Desviaciones Extremas Perpetuo–Spot con Banda *Clamp* (HyroTrader)
- **Enlace:** He, Manela, Ross & von Wachter (v7, 17 sep 2026, PDF 109 pp.): https://arxiv.org/abs/2212.06888 (HTML: https://arxiv.org/html/2212.06888v7)
- **Regla exacta:**
  - **Mercados (HyroTrader / Bybit):** Top-10 perpetuos USDT líquidos (`BTC, ETH, SOL, BNB, XRP, DOGE, ADA, AVAX, LINK, SUI`).
  - **Señal (evaluada cada 15m/1h):** calcular el desvío anualizado `rho_t` entre el perpetuo y su precio teórico libre de arbitraje ajustado por el **clamp de funding (`±0,05%` / `8h`)** y tasa de préstamo (`rho = 0` es el atractor empírico verificado en Fig. 6 del paper, mucho mejor que el modelo sin clamp).
  - **Adaptación HyroTrader (perp-only sin spot cross-margin):**
    - *Versión Neutralizada por Pares (recomendada para HyroTrader):* cuando el desvío `rho_i,t` de una moneda líquida excede su banda extrema de costos (`|rho_i,t| > rho_umbral`, p. ej. `>= P98` rodante o `|basis| >= 25 bps` en alts / `15 bps` en BTC/ETH), abrir **corto en el perp con `rho > +umbral`** (o largo si `rho < -umbral`) y cubrir beta con posición opuesta en `BTC`/`ETH` (o en la moneda con menor `|rho|`).
  - **Salida y stop:** cerrar en cuanto `rho_i,t` revierte hacia `0` (duración media empírica *Open-to-Close* **`3 a 11 horas`**, Tabla 6!) o tope máximo `24h`; stop duro `2,0%` por par.
  - **Frecuencia estimada:** `~6–15 ops/mes` (al filtrar solo colas extremas de desviación).
- **Por qué existiría:** Los usuarios finales demandan apalancamiento direccional en perpetuos tras impulsos bruscos, empujando temporalmente el perpetuo fuera de su banda de no-arbitraje con clamp cuando el capital de arbitrajistas spot-perp choca con restricciones de margen/balance. Cuando el desequilibrio cede, el perpetuo converge de vuelta al atractor `rho = 0` en cuestión de horas (`3–11h`).
- **Evidencia que da la fuente y su período:**
  - Binance horario `2020–2024` (`32.151`–`36.578` horas por moneda): arbitraje spot+perp con banda teórica de clamp genera en `BTC` **Sharpe `3,35` (`3,27` tras bid-ask)** a fees retail altos y **`11,65` (`10,46` tras bid-ask)** a fees maker; en `ETH` **`12,77`**, `BNB` **`17,66`**, `DOGE` **`14,90`**, `ADA` **`19,76`**, con duración media *Open-to-Close* de **`4,1–5,5 horas`** (y **`3,0–4,6h`** en 2022–2023; `6,6–13,9h` en 2024).
- **Datos que hacen falta y si los tenemos:** Perpetuos `1H/15m` y funding `8H` **YA EN DISCO**. **Falta:** barras históricas `15m/1H` de **spot** (`BTCUSDT, ETHUSDT, ...`) de Binance/Bybit — **100% descargables gratis por API pública** (`data.binance.vision` / API Bybit).
- **Costo contra movimiento esperado:** Exigiendo que la dislocación supere `25–40 bps` (en alts) o `15–25 bps` (en BTC/ETH) antes de entrar, la convergencia parcial + funding cobrado en el corte `8H` cubre los `10–20 bps` taker (`4–8 bps` maker) de las dos patas.
- **Principal motivo para dudar:** Dos riesgos críticos demostrados por el propio paper: (1) el margen **se comprimió `~22` puntos porcentuales por año** tras el *portfolio margin* de Binance (abril 2022), y (2) en HyroTrader **no se puede hacer spot+perp con cross-margin**: sustituir la pata spot por un hedge en `BTC/ETH` introduce riesgo de base direccional si la altcoin sigue moviéndose antes de que el basis cierre.

---

### 10. `CRYPTO_POST_CASCADE_30M_OI_FLUSH` — Compra Post-Cascada Confirmada por Limpieza de Open Interest (`30m`) y Filtro `SaR` (HyroTrader)
- **Enlace:**
  - Garcia Seuma (4 ago 2026, `arXiv:2608.03616`, PDF 13 pp.): https://arxiv.org/abs/2608.03616 (y Parte I, 29 jul 2026: https://arxiv.org/abs/2607.27070)
  - Sepper (10 mar 2026, *Slippage-at-Risk*, `arXiv:2603.09164`, PDF 32 pp.): https://arxiv.org/abs/2603.09164
- **Regla exacta:**
  - **Mercados (HyroTrader / Bybit):** **EXCLUSIVAMENTE monedas de bajo `SaR` / alta liquidez** (`BTCUSDT`, `ETHUSDT`, `SOLUSDT`, `XRPUSDT`, donde Table 11 de Sepper 2026 muestra `S_adj <= 0,93%` y `N_eff >= 18`; prohibidas alts ilíquidas como `WIF/STX/NEAR` donde `S_adj = 16–24%`!).
  - **Condición de disparo (3 filtros físicos que NO tenía `S3_LIQUIDACION_REBOTE`):**
    1. Caída brusca en `30–60 min` (`<= -2,5%` en `BTC`/`ETH` o `<= -4,0%` en `SOL`/`XRP`),
    2. **Limpieza real de Open Interest** en la ventana de `30–60 min`: `ΔOI <= -5%` (o `<= -8%` en cascadas grandes), confirmando que el apalancamiento forzado ya fue barrido,
    3. **Salto de acoplamiento inter-activo (`>= +1,6 σ`)** seguido de **30 minutos post-clímax** (una vela 15m sin nuevo mínimo + contracción del volumen vendedor).
  - **Entrada:** largo escalonado (o 1 disparo) tras confirmar el cierre de la ventana de `30 min` de liquidación forzada (cuando el `88%` de la venta forzada ya aterrizó).
  - **Salida y stop:** salida fija a **`4h` u `8h`** (o objetivo `+1,5% / +2,5%`), stop duro **`-1,5%`** bajo el mínimo del clímax (sizing `<= 0,75%` de riesgo para respetar el `5%` diario HyroTrader).
  - **Frecuencia estimada:** `~4–6 ops/mes` sumando micro-cascadas y barridos en los 4 pares líquidos (bajando el umbral de `ΔOI` a `-3%/-5%` en episodios medianos; las mega-cascadas son solo ~2/año).
- **Por qué existiría:** Garcia Seuma (2026) demuestra empíricamente sobre el registro real de fills que las cascadas de liquidación son **profundamente subcríticas (`λ ≈ 0,1–0,2`)** y **front-loaded**: el **`88%` de toda la venta forzada cae dentro de los primeros `30 minutos`** y el `63%` es absorbido fuera del libro por el backstop, limpiando `25%–70%` del Open Interest. Entrar a ciegas durante una caída de 1h sin OI (`S3_LIQUIDACION_REBOTE`, descartado) compra cuchillos cayendo en selloffs orgánicos sin desapalancamiento; esperar **confirmación de OI flush + cierre de la ventana `30m`** en monedas de bajo `SaR` aísla el rebote mecánico de liquidez tras el agotamiento de órdenes forzadas.
- **Evidencia que da la fuente y su período:**
  - Garcia Seuma (2022–2025, `7` grandes cascadas en Binance USDT-M + Hyperliquid on-chain, incl. el récord de `$19B` del 10 oct 2025): `88%` de la venta forzada cae en `30 min`, `λ ≈ 0,1–0,2`, `OI` cae `25%–70%`, el acoplamiento inter-activo salta `+1,6 a +4,4 σ` en `7/7` eventos, y el impacto en precio salta `3,2–9,1×` antes de normalizarse. En Parte I, la compresión previa de varianza del taker order-flow pasa un placebo de 300 ventanas (`Fisher p ≈ 5×10^-6`).
  - Sepper (2026, top 20 tokens por OI): cuantifica la ruptura de liquidez por token (`BTC 0,42%`, `ETH 0,51%`, `SOL 0,78%` vs `ARB 3,34%`, `WIF 24,38%`).
- **Datos que hacen falta y si los tenemos:** Velas `1m/15m/1H` de `BTC/ETH/SOL/XRP` **YA EN DISCO**. **Falta:** serie histórica `5m` de **Open Interest** (`openInterestHist` de Binance Futures / Bybit) — **API pública gratuita** (aunque el endpoint REST estándar limita a ~30 días hacia atrás, el archivo masivo en `data.binance.vision/data/futures/um/daily/metrics/` provee **OI histórico `5m` gratuito desde 2021**!).
- **Costo contra movimiento esperado:** El rebote post-limpieza en `BTC/ETH/SOL` mide `80–250 bps`, superando holgadamente `10–20 bps` taker + slippage elevado (`20–40 bps` post-estrés).
- **Principal motivo para dudar:** Los papers de 2026 estudian la **física de 7 mega-cascadas**, NO publican un backtest de P&L sobre decenas de micro-cascadas mensuales; al bajar el umbral de `ΔOI` para lograr `4–6 ops/mes`, existe riesgo real de volver a caer en el problema de `S3_LIQUIDACION_REBOTE` (segundas olas bajistas por noticias macro exógenas) y sufrir slippage extremo justo al entrar.

---

### 11. `LEVERAGED_COMMODITY_ETF_CLOSE_REBAL` — Rebalanceo Diario de Apalancamiento de ETFs de Gas Natural y Petróleo (`NG`, `CL`)
- **Enlace:** Todorov (2024, *Review of Finance* 28(3), pp. 831–863; BIS Working Paper No. 952, PDF completo): https://www.bis.org/publ/work952.pdf (ficha *Review of Finance*: https://ideas.repec.org/a/oup/revfin/v28y2024i3p831-863..html)
- **Regla exacta:**
  - **Mercados:** Futuros NYMEX **`NG`** (Gas Natural, `16,9%` participación ETFs) y **`CL`** (Petróleo WTI, `13,5%` participación ETFs; micros `MNG`/`MCL`).
  - **Señal causal (evaluada a las `13:30 ET`, 1 hora antes del settlement NYMEX `14:30 ET`):** calcular el retorno del día `r_t` desde el settlement previo (`14:30 ET` de `t-1` hasta `13:30 ET` de `t`). Activar **SOLO en días de movimiento extremo** (`|r_t| >= 1,5 ATR` o `|r_t| >= 2,5%` en `CL` / `>= 4,0%` en `NG`), lo que dispara **`~6–10 ops/mes`** entre ambos contratos.
  - **Entrada (`13:35 ET`):** operar **en la dirección de `r_t`** (largo si `r_t > 0`, corto si `r_t < 0`) para capturar el flujo forzado de rebalanceo `L(L-1)A_t r_t` de ETFs apalancados e inversos (`BOIL/KOLD`, `UCO/SCO`) que operan en el **mismo sentido** que el retorno del día cerca del cierre. *(Probar también variante B: reversión inmediatamente post-settlement `14:31–16:00 ET` en `NG`/`CL` tras el choque temporal).*
  - **Salida y stop:** salida plana a las **`14:28 ET`** (antes del cierre de settlement NYMEX, y 2 horas antes de `16:40 NY`), stop `0,75 ATR`.
- **Por qué existiría:** Todorov (2024) demuestra que los ETFs apalancados e inversos (`L > 1` y `L < 0`) tienen `L(L-1) > 0` en ambos lados, obligándolos a comprar tras subas y vender tras caídas al cierre diario. En **Gas Natural (`BOIL/KOLD`) y Petróleo (`UCO/SCO`)**, la participación de ETFs sobre el mercado de futuros es masiva (`14%–17%` del OI!), mucho mayor que en índices S&P/Nasdaq (donde ya descartamos `CIERRE_LETF`, Idea 10). Nunca se probó esta mecánica en `NG` y `CL`.
- **Evidencia que da la fuente y su período:**
  - `2006–2020` (`2.519–2.958` días, NYMEX `NG` vs control ICE, WTI `CL` vs control Brent): un aumento de `1 SD` en demanda de rebalanceo de apalancamiento mueve significativamente los spreads/precios de futuros en **Gas (`+0,35%***`)** y **Petróleo (`+0,17%****`)** (Table V), mientras el rebalanceo de calendario deprime el mes frontal (`-0,31%***` Gas, `-0,04%***` Oil).
- **Datos que hacen falta y si los tenemos:** **100% EN DISCO** (`data/m1nt8/{CL,NG}_M1_nonadj_utc.parquet`).
- **Costo contra movimiento esperado:** En `CL`/`NG` a las `13:30–14:30 ET` (hora pico de liquidez NYMEX), el spread es mínimo (`~1–2 ticks` en `CL` `~1,5–3 bps`; `~2–4 ticks` en `NG` `~5–8 bps`), frente a movimientos de `15–40+ bps` en la última hora de días `|r_t| >= 1,5 ATR`.
- **Principal motivo para dudar:** Todorov mide el impacto en **spreads de vencimiento (`1m–2m` basis) a frecuencia diaria**, no publica un backtest intradía direccional `13:35–14:28 ET` en el mes frontal; además, tras el colapso de `USO` en abril 2020, varios ETFs de commodities diversificaron vencimientos y distribuyen el rebalanceo en ventanas TAS más amplias.

---

### 12. `ONCHAIN_EXCHANGE_INFLOW_1H_6H` — Flujos Netos On-Chain a Exchanges (`USDT` Alcista / `ETH` Bajista en `1–6h`, HyroTrader)
- **Enlace:** Chi, Chu & Hao (v2, 1 sep 2025, `arXiv:2411.06327`): https://arxiv.org/abs/2411.06327
- **Regla exacta:**
  - **Mercados (HyroTrader / Bybit):** `BTCUSDT` y `ETHUSDT` perpetuos.
  - **Señales horarias (evaluadas al cierre de cada hora UTC, usando `z-score` rodante de 30 días de la misma hora del día para desestacionalizar):**
    - *Pata Larga (`USDT` dry powder):* cuando el **flujo neto entrante de `USDT` a exchanges** en la última hora excede `z >= +2,0` (sin inflow simultáneo grande de `ETH`/`BTC`), comprar `BTCUSDT` y `ETHUSDT`.
    - *Pata Corta (`ETH` selling pressure — raro y valioso en cripto!):* cuando el **flujo neto entrante de `ETH` a exchanges** excede `z >= +2,0`, **vender en corto `ETHUSDT`**.
  - **Salida y stop:** salida fija a **`4h` o `6h`**; stop duro **`1,5%`–`2,0%`** (compatible con límite diario `5%` HyroTrader).
  - **Frecuencia estimada:** `~10–25 ops/mes` (dependiendo de umbral `z = 2,0` vs `2,5`).
- **Por qué existiría:** Información física **100% externa al libro de órdenes**: mover `USDT` desde billeteras frías a exchanges anticipa intención de compra en efectivo (`1–6h` mientras se divide/ejecuta la orden), mientras mover `ETH` a exchanges anticipa liquidación/venta spot que presiona los perpetuos. (Notablemente, los flujos de `BTC` no predicen de forma confiable salvo a `4h`, reforzando la especificidad del mecanismo en `USDT` y `ETH`).
- **Evidencia que da la fuente y su período:** Chi, Chu & Hao (sep 2025, datos horarios **`2017–2023`**) reportan que a horizontes **`1–6h`**: (1) los flujos netos entrantes de `USDT` predicen **retornos positivos** de `BTC` y `ETH` y menor volatilidad; (2) los flujos netos entrantes de `ETH` predicen **retornos negativos** de `ETH` en todos los intervalos `1–6h` (y menor volatilidad); (3) los autores reportan ganancias económicas con una estrategia de trading basada en esta señal. *(Nota honesta: solo se verificó el abstract abierto en `arxiv.org/abs/2411.06327`, no se extrajo la tabla exacta de bps/Sharpe del PDF).*
- **Datos que hacen falta y si los tenemos:** Precios `1H` de `BTCUSDT`/`ETHUSDT` **YA EN DISCO**. **Falta el dato clave:** serie histórica y en vivo horaria de **exchange net inflows de `USDT` y `ETH`** (no está en disco; requiere API externa tipo CryptoQuant/Glassnode/CoinMetrics o indexador público de direcciones etiquetadas).
- **Costo contra movimiento esperado:** En horizontes de `4–6h` en `BTC`/`ETH`, la volatilidad típica es `80–180 bps`, por lo que una ventaja direccional de `30–50 bps` en colas `z >= 2,0` cubriría `10–15 bps` taker (`4 bps` maker) en Bybit.
- **Principal motivo para dudar:** Dos riesgos fuertes: (1) el etiquetado retrospectivo de billeteras de exchanges en proveedores on-chain puede introducir **sesgo de lookahead** si las direcciones se descubrieron después, y (2) las transferencias internas de rebalanceo de exchanges (cold→hot wallet) generan falsos positivos masivos si no se limpian correctamente; además la muestra termina en 2023 (pre-ETF).

---

### 13. `GOLD_SILVER_SHFE_NIGHT_SPILLOVER` — Propagación de la Apertura Nocturna de Shanghái (`09:00 ET`) a la Apertura Diurna (`21:00 ET`) en `GC` y `SI`
- **Enlace:**
  - Ma, Bouri, Xu & Zhou (2025, *Global Finance Journal* Vol. 64): https://ideas.repec.org/a/eee/glofin/v64y2025ics1044028325000110.html
  - Working paper PDF completo (45 pp.): https://acfr.aut.ac.nz/__data/assets/pdf_file/0008/686816/4a-Z-Ivy-Zhou.pdf
- **Regla exacta:**
  - **Mercados:** `MGC` (Oro) y `MSI` (Plata) en CME.
  - **Señal causal:** retorno `r_night1` de la primera media hora de la sesión nocturna de Shanghái (`21:00–21:30 BJT`, equivalente a **`09:00–09:30 EDT` / `08:00–08:30 EST`**, solapada con la apertura COMEX), filtrada por días de **alta volatilidad o alto volumen** (tercil superior de 20 días, donde el efecto es estadísticamente más fuerte) y `|r_night1| >= 0,25 ATR`.
  - **Entrada (`20:59 EDT` / `19:59 EST` = apertura diurna Shanghái `09:00 BJT`, misma sesión CME post-`18:30`!):** largo si `r_night1 > 0`, corto si `r_night1 < 0`.
  - **Salida y stop:** salida a las **`21:30 EDT` / `20:30 EST`** (`30m` en `GC`; probar también `60–90m` y en `SI` ventana `01:30–02:30 EDT = 13:30–14:30 BJT` si pasa costo), stop `0,50 ATR`. **100% plana mucho antes de `16:40 NY`**.
  - **Frecuencia estimada:** `~8–15 ops/mes` (filtrada a días de alta vol/desplazamiento).
- **Por qué existiría:** Los participantes domésticos chinos (joyeros, bancos comerciales, fondos) reaccionan con rezago en la apertura diurna de Shanghái (`09:00 BJT`) a la información internacional de COMEX/LME ya incorporada en la apertura nocturna (`21:00 BJT`), produciendo continuación predecible en la apertura asiática — especialmente en días de iliquidez/alta volatilidad. *Distinto de Oro Overnight CME (descartado):* aquí no se compra ciegamente la noche entera, sino que se opera **largo o corto en la ventana exacta de apertura asiática** en función del impulso matutino NY.
- **Evidencia que da la fuente y su período:**
  - `2013–2021` (`N = 1.900` sesiones SHFE, régimen post-sesión nocturna):
    - *Oro (`night1 → day1`):* `beta = 0,0530` (`t = 3,00`), **OOS `R² = 0,24%` (`Clark-West = 1,87**`)**, retorno anualizado bruto **`6,77%` (`t = 3,71`, `54%` acierto)** vs `1,00%` siempre largo.
    - *Plata (`night1 → day1, day5, day6`):* `beta = 0,0657` (`t = 3,75`), **OOS `R² = 0,76%` (`CW = 2,46***`)**, retorno anualizado bruto **`10,20%` (`t = 2,68`, `52%` acierto)** vs `-1,77%` siempre largo.
- **Datos que hacen falta y si los tenemos:** **100% EN DISCO** (`data/m1nt8/{GC,SI}_M1_nonadj_utc.parquet`, con ajuste DST EE.UU. vs China sin DST).
- **Costo contra movimiento esperado:** Retornos brutos de `6,8%–10,2%` anualizados en `~240` barras/año equivalen a apenas **`~3–4,5 bps/op` incondicionales**, demasiado justo frente al spread nocturno medido en `MGC` (`~3,5–4,0 ticks ≈ 2,0–2,5 bps` RT a las `20:00 ET`). **Solo puede sobrevivir** condicionando a la cola de alta volatilidad / `|r_night1|` grande (donde el paper demuestra concentración de la señal) y verificando si el efecto en SHFE se traslada a COMEX `GC`/`SI`.
- **Principal motivo para dudar:** Las cifras del paper son **brutas de costos en SHFE (CNY)** y terminan en octubre 2021; trasladar una señal de `30 min` de SHFE a CME `MGC`/`MSI` en sesión asiática (menor liquidez en COMEX) puede no cubrir `3–4 ticks` de spread + comisión.

---

### 14. `EIA_1030_3RD_HALF_HOUR_TO_CLOSE_CL` — Continuación Post-EIA (`10:30–11:00 ET`) hacia el Settlement NYMEX en Petróleo (`CL`)
- **Enlace:** Wen, Indriawan, Lien & Xu (2023, *The Energy Journal*, Vol. 44(5), pp. 149–172, DOI `10.5547/01956574.44.4.zwen`, registro verificado en EconPapers): https://econpapers.repec.org/RePEc:sae:enejou:v:44:y:2023:i:5:p:149-172
- **Regla exacta:**
  - **Mercado:** `CL` / `MCL` (WTI Crude Oil CME).
  - **Calendario:** Todos los miércoles (o jueves tras feriado US) con publicación semanal de inventarios de petróleo de la EIA a las `10:30 ET` (**`~4,3 ops/mes`**).
  - **Señal causal:** observar el retorno `r_3` de la 3.ª media hora (`10:30–11:00 ET`, ya absorbido el salto inicial de spreads del anuncio). Exigir `|r_3| >= 0,30 ATR` para filtrar anuncios neutros.
  - **Entrada (`13:59 ET`, o `13:30 ET`):** entrar **en la dirección de `r_3`** (largo si `r_3 > 0`, corto si `r_3 < 0`) para capturar la última media hora hacia el settlement NYMEX (`14:30 ET`).
  - **Salida y stop:** salida plana a las **`14:29 ET`** (`< 16:40 NY`), stop `0,50 ATR`.
- **Por qué existiría:** Llegada de traders informados y reducción de liquidez tras el dato semanal de inventarios EIA, cuya digestión por participantes físicos y fondos energéticos continúa hasta la ventana de liquidación oficial de NYMEX (`14:00–14:30 ET`). *Distinto de nuestra prueba descartada de inventarios EIA:* antes entrábamos justo al dato (`10:30`) y aguantábamos 4 horas de ruido hasta `14:25`; aquí **se espera al cierre de `11:00` y se opera exclusivamente la ventana final de settlement (`13:59–14:29 ET`)** con spread normalizado.
- **Evidencia que da la fuente y su período:** Wen et al. (2023, *The Energy Journal*) muestran que en días de anuncio EIA, el retorno de la 3.ª media hora (`10:30–11:00 ET`) **predice positiva y significativamente el retorno de la última media hora**, desplazando por completo el poder predictivo de la 1.ª media hora (que solo rige en días sin EIA). *(Nota honesta: el PDF completo está tras Cloudflare/paywall en SAGE; solo se verificó el abstract en EconPapers, sin bps/t-stats numéricos).*
- **Datos que hacen falta y si los tenemos:** **100% EN DISCO** (`data/m1nt8/CL_M1_nonadj_utc.parquet` + fechas semanales públicas de EIA).
- **Costo contra movimiento esperado:** En `CL` a las `13:59–14:29 ET` (hora de mayor liquidez del día), el spread es `1–2 ticks` (`~1,5–3 bps` RT), mucho más barato que a las `10:30 ET`; con filtro `|r_3| >= 0,30 ATR`, el rango típico de la última media hora de miércoles EIA es `25–50 bps`.
- **Principal motivo para dudar:** Frecuencia en el piso mínimo (`~4 ops/mes`, y menor si se filtra `|r_3|`), falta de cifras de Sharpe/neto de costos en el abstract abierto, y el hecho de que las señales de "última media hora" (`Gao et al.`) ya fallaron en índices US en EdgeLab.

---

### 15. `MULTISCALE_CUBIC_TREND_REVERSION_H1` — Modelo No-Lineal Cúbico de Tendencia-Reversión Multi-Escala (`1h–4h`) en 7 Futuros
- **Enlace:** Safari & Schmidhuber (20 ago 2025, `arXiv:2501.16772v2`, PDF completo 38 pp.): https://arxiv.org/pdf/2501.16772
- **Regla exacta:**
  - **Mercados:** Cartera diversificada en 4 clases que ya tenemos en disco: `ES, NQ` (índices), `GC` (metal), `CL, NG` (energía), `6E, 6B, 6J` (FX).
  - **Señal causal (`phi_T(t)`):** fuerza de tendencia normalizada en escalas intradía **`T = 64, 128, 256` minutos** (nunca `T <= 16m`, que los autores prueban inviable tras costos!): suma ponderada con kernel `w_T(n) ~ n * exp(-2n/T)` de retornos logarítmicos normalizados por volatilidad rodante (`sum w^2 = 1`, acotado a `±2,5`).
  - **Regla cúbica universal (`b > 0, c < 0`):** predicción direccional `S(t) = b*phi + c*phi^3` (con coeficientes fijos/universales estimados en `DESC`, no ajustados por activo):
    - Cuando `0,6 <= |phi| <= 1,6` (tendencia moderada naciente): operar **a favor de `phi`** (efecto herding, `b > 0`).
    - Cuando `|phi| >= 2,2` (sobreextensión intradía extrema): operar **en contra de `phi`** (reversión al valor intrínseco, `c < 0`).
  - **Ventana, salida y stop:** evaluado en barras de `30–60 min` dentro de `08:30–14:00 ET`; tenencia fija `2–3 horas` (o hasta cambio de signo de `S(t)`), stop `1,0 ATR`, **cierre plano a las `15:55 ET`**.
  - **Frecuencia estimada:** `~15–30 ops/mes` (agregado en la canasta multi-activo).
- **Por qué existiría:** Ley empírica universal documentada en 16 futuros de 4 clases de activos: por encima de `1 hora`, el comportamiento de manada genera persistencia en tendencias moderadas (`b > 0`), mientras la aversión al riesgo y arbitraje fundamental generan reversión cuando la tendencia se sobreextiende (`c < 0`). Una regla puramente lineal (solo momentum o solo reversión) mezcla ambos regímenes y cancela la señal.
- **Evidencia que da la fuente y su período:**
  - `2010–2023`, 16 futuros líquidos (Equities, 10Y Rates, FX, Commodities en US/EU/Asia), validación cruzada 12-fold OOS (Table 6, escalas `T = 64` a `1.024 min`): **`b = +0,132% ± 0,046%` (`t = +2,9`)**, **`c = -0,039% ± 0,014%` (`t = -2,8`)**, estadísticamente **universal** en las 4 clases de activos y 3 zonas horarias (Fig. 6).
- **Datos que hacen falta y si los tenemos:** **100% EN DISCO** (`data/m1nt8/{ES,NQ,GC,CL,NG,6E,6B,6J}_M1_nonadj_utc.parquet`).
- **Costo contra movimiento esperado:** Es el punto más delicado: el `R²` OOS por minuto (`0,020 bp`) es diminuto, por lo que **solo** puede superar los `1,2–3,0 bps` RT de los futuros CME si se opera exclusivamente en los regímenes de mayor convicción (`|S(t)|` en top/bottom decil) y con horizonte `2–4h` (menor rotación).
- **Principal motivo para dudar:** Los autores no reportan un backtest neto de costos a horizonte intradía de `2–4h` (señalan que las escalas más fuertes emergen de multi-hora a multi-mes) y la magnitud del efecto intradía (`t = 2,8–2,9` sobre 13 años × 16 futuros) puede quedar absorbida por la fricción de los micros CME.

---

## Anexo: Fuentes Verificadas en Navegador y Descartadas (Para No Repetir Esfuerzo)

| Fuente verificada en navegador | Por qué NO entró al Top 15 (lección útil para EdgeLab) |
|---|---|
| **Adams, Dim, Eraker, Fontaine, Ornthanalai, Vilkov (jul 2026)** — *Do S&P 500 Options Increase Market Volatility? Evidence from 0DTEs* (`jean-sebastienfontaine.com/papers/0dte-options-volatility.pdf`) | Hallazgo clave de mecanismo: dealers están largos de gamma `88%` del tiempo (por 0DTE *stale* abiertos 1–5 días antes), generando reversión `60–120m` en Q4 (`-2,89 bps`, `t=-4,18`). **Descartada como estrategia directa** porque los propios autores (p. 34) concluyen que `NetΓ` es **inobservable en tiempo real sin datos Cboe Open-Close firmados de 10 min**. |
| **Ludwig J. Marx (nov 2026, QuantConnect Forum #21814)** — *ORB 5m QQQ-Volume en MNQ* (`quantconnect.com/forum/discussion/21814/...`) | Pre-registrada con rigor ejemplar: IS `2020–2026` dio `Sh 0,63`, pero **falló en OOS sellado `2015–2019` (`Sh -0,33`, `-31,7% MDD`)**. Confirma nuestro cierre de ORB en `NQ` y alerta sobre slippage `0,16 R` en barras M1 vs `0,04 R` en 1s. |
| **Mathias Mesfin (may 2026, `arXiv:2605.04004v3`)** — *Structural Limits of OHLCV Intraday Momentum in MNQ* | Falsifica **14/14** familias OHLCV de 5m en `MNQ` (confirma `F-CATALOGO-62-M1-NO`). Sus 2 controles positivos (`RTH Confluence T=3,11`, `London Signal B T=4,30`) dependen de un GMM ajustado en 2022 y **cambian de signo a `T = -2,78` con 1 vela de retraso** — demasiado frágil para el Top 15. |
| **Quantpedia (3 artículos SPY: sep 2026 & abr 2025)** — *Weakening Morning Order Flow*, *Retail TRF Trend*, *Correlated Stress Reversal* | **Ninguno es intradía plano `< 16:40 NY`** (todos entran `15:59 ET` y duermen overnight hasta `09:31` o `15:59` siguiente) y los dos de 2026 exigen **Algoseek TAQ** pago (TradeAtAsk/Bid y TRF off-exchange). *(Nota: *Correlated Stress Reversal* con `SPY/IEF/GLD/USO/UUP` podría evaluarse aparte en swing, no intradía prop).* |
| **Quantitativo (dic 2024)** — *Fast Trend Following (Kalman QTI 1m NQ)* (`quantitativo.com/p/fast-trend-following`) | Opera 24h (no plana) y reporta `PF 1,07` sobre `3.972 ops/año` **asumiendo `0` comisiones y `0` slippage** → muere al instante con costos reales de `MNQ`. |
| **Henry Zhang (dic 2026, `arXiv:2612.02319`)** — *Options Flow in Spot Crypto ETFs Does Not Predict the Weekend* | **Resultado nulo pre-registrado** en 60 fines de semana (`jul 2025–sep 2026`, 84 celdas, nada pasa Bonferroni). Su única pista contraria en `ETH` es a horizonte de **2 semanas** (swing, `0` disparos aún en forward). Ahorra probar flujos de opciones ETF cripto para fin de semana. |
| **Jasiak & Zhong (may 2025, `arXiv:2505.20508`)** — *Intraday Functional PCA Forecasting of BTC* | Al auditar las Tablas 1–2 del PDF, la precisión direccional (`Sign`) es solo **`45,0%–49,7%`** (peor que tirar una moneda). Descartada. |
| **Bogousslavsky (JoF 2016)** & **Caminschi & Heaney (JFM 2014, LBMA Gold Fix)** | Bogousslavsky explica periodicidad de rebalanceo semanal (5d) e intradía en acciones (2001–2005, sin costos); LBMA PM Gold Fix (`10:00 NY`) solo muestra ventaja de 4 minutos para participantes dentro de la llamada del fix (antes de publicación, y sustituido por subasta electrónica ICE en 2015). |
| **Sitios con bloqueo / login (respetados sin evadir):** | `papers.ssrn.com`, `core.ac.uk`, `quantifiedstrategies.com`, `journals.sagepub.com` (Cloudflare/bot check); `old.reddit.com/r/algotrading`, `robotwealth.com` RW Pro, `quantpedia.com/screener/` (login/paywall). Se usaron exclusivamente fuentes abiertas verificadas en el navegador. |
