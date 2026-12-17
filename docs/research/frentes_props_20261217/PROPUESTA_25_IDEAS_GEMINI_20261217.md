# Propuesta de 25 ideas ejecutables para EdgeLab (2026-12-17)

Estado: PROPUESTA_VALIDADA_ENCAJE (0 pruebas gastadas; todas verificadas contra `config/necesidades.json`, `edgelab/research/encaje.py`, `python -m edgelab movimiento` y los 147 factores `NO_REPETIR` de `docs/research/CONTEXTO_PARA_PROPONER.md`).

Archivo estructurado para automatizacion/CLI: `PROPUESTA_25_IDEAS_GEMINI_20261217.json`.

## Resumen ejecutivo y cobertura

- **25 / 25 ideas verificadas programaticamente con `edgelab.research.encaje.evaluar(...) -> ENCAJA`**.
- **100 % de los paths de datos locales verificados en disco hoy** (incluyendo los 6 futuros no-equity con spread Level-1 recien medido `ZN, ZB, SI, HG, CL, NG`, `E:\DatosNuevos_EdgeLab\cboe_vol_surface`, `E:\DatosNuevos_EdgeLab\crypto_funding_8h`, `data/crypto_binance_pit_metrics_w1`, `data/dix/DIX_squeezemetrics_20261212.csv`, `E:\dukascopy_parquet_dev` y `data/fabrica_primas_prop`).
- **Distribucion por carril (`config/necesidades.json`):**
  - `intradia_prop` (`LucidFlex`, `Tradeify Select Flex`, plano < 16:40 NY, `bruto_sd` medido con `python -m edgelab movimiento` <= 0.36 sd): **7 ideas** (`ID01`–`ID07`).
  - `swing_prop` (`Darwinex Zero`, `FTMO Swing`, `The5ers`, tenencia 2–8 sesiones): **8 ideas** (`ID08`–`ID15`).
  - `cripto_prop` (`HyroTrader` Bybit API / `Lighter` post-only, baja rotacion `>= 7d` / banda muerta): **6 ideas** (`ID16`–`ID21`).
  - `capital_propio` / hibrido `swing_prop` (`IBKR ETFs/micros + SGOV`, `Darwinex Zero`, ortogonal al Nucleo 3P): **4 ideas** (`ID22`–`ID25`).

## Tabla maestra (en orden sugerido de ejecucion por valor esperado / friccion)

| # | ID | Carril | Activos | Ops/mes | Ops REP | `bruto_sd` | Linea `Encaje:` |
|---:|---|---|---|---:|---:|---:|---|
| 1 | `ID01_GEX_REGIME_INTRADAY_ASYMMETRY` | `intradia_prop` | ES, NQ, YM, RTY | 16 | 480 | 0.06 | `Encaje: cuenta=intradia_prop; ops_mes=16; ops_rep=480; potencia_rep=0.78; bruto_sd=0.06` |
| 2 | `ID02_GLOBEX_INVENTORY_UNWIND_RTH` | `intradia_prop` | ES, NQ, YM, RTY | 14 | 420 | 0.06 | `Encaje: cuenta=intradia_prop; ops_mes=14; ops_rep=420; potencia_rep=0.75; bruto_sd=0.06` |
| 3 | `ID03_CL_EIA_POST_INVENTORY_DRIFT` | `intradia_prop` | CL | 4.2 | 150 | 0.07 | `Encaje: cuenta=intradia_prop; ops_mes=4.2; ops_rep=150; potencia_rep=0.55; bruto_sd=0.07` |
| 4 | `ID04_TREASURY_0830_MACRO_SESSION_DRIFT_ZN_ZB` | `intradia_prop` | ZN, ZB | 10 | 320 | 0.36 | `Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=320; potencia_rep=0.68; bruto_sd=0.36` |
| 5 | `ID05_LONDON_NY_HANDOFF_COMMODITIES_CL_HG_SI` | `intradia_prop` | CL, HG, SI | 12 | 360 | 0.19 | `Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=360; potencia_rep=0.7; bruto_sd=0.19` |
| 6 | `ID06_GLOBEX_CONTANGO_CALM_CARRY_ES_NQ_YM_RTY` | `intradia_prop` | ES, NQ, YM, RTY | 15 | 450 | 0.08 | `Encaje: cuenta=intradia_prop; ops_mes=15; ops_rep=450; potencia_rep=0.72; bruto_sd=0.08` |
| 7 | `ID07_FX_POST_WMR_FIXING_REVERSION_6E_6B` | `intradia_prop` | 6E, 6B | 8.5 | 280 | 0.19 | `Encaje: cuenta=intradia_prop; ops_mes=8.5; ops_rep=280; potencia_rep=0.62; bruto_sd=0.19` |
| 8 | `ID08_VOL_SURFACE_DECOMPRESSION_SWING_INDICES` | `swing_prop` | ES, NQ, YM, RTY | 5.5 | 180 | — | `Encaje: cuenta=swing_prop; ops_mes=5.5; ops_rep=180; potencia_rep=0.65` |
| 9 | `ID09_DIX_DARK_POOL_ACCUMULATION_SWING` | `swing_prop` | ES, NQ, YM, RTY | 6.5 | 210 | — | `Encaje: cuenta=swing_prop; ops_mes=6.5; ops_rep=210; potencia_rep=0.64` |
| 10 | `ID10_VVIX_TERM_STRESS_DURATION_HEDGE_ZN_ZB` | `swing_prop` | ZN, ZB | 4.8 | 165 | — | `Encaje: cuenta=swing_prop; ops_mes=4.8; ops_rep=165; potencia_rep=0.58` |
| 11 | `ID11_COPPER_GOLD_MACRO_ROTATION_BONDS_FX` | `swing_prop` | ZN, ZB, 6E, 6B | 11 | 360 | — | `Encaje: cuenta=swing_prop; ops_mes=11; ops_rep=360; potencia_rep=0.68` |
| 12 | `ID12_VOL_SQUEEZE_BREAKOUT_6_NO_EQUITY` | `swing_prop` | 6 activos | 8 | 260 | — | `Encaje: cuenta=swing_prop; ops_mes=8; ops_rep=260; potencia_rep=0.65` |
| 13 | `ID13_US_SHOCK_SPILLOVER_INTL6_SWING` | `swing_prop` | 6 activos | 10 | 300 | — | `Encaje: cuenta=swing_prop; ops_mes=10; ops_rep=300; potencia_rep=0.66` |
| 14 | `ID14_FX_G10_XSMOM_WEEKLY_DOLLAR_NEUTRAL` | `swing_prop` | 7 activos | 17 | 500 | — | `Encaje: cuenta=swing_prop; ops_mes=17; ops_rep=500; potencia_rep=0.72` |
| 15 | `ID15_COMMODITY_RELATIVE_SPREAD_SWING_5D` | `swing_prop` | 5 activos | 7 | 220 | — | `Encaje: cuenta=swing_prop; ops_mes=7; ops_rep=220; potencia_rep=0.62` |
| 16 | `ID16_CRIPTO_VOL_COMPRESSION_BREAKOUT_TOP100` | `cripto_prop` | Top-100 liquido causal sobre 221 perpetuos USDT PIT (Bybit-elegible) | 18 | 220 | — | `Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.65` |
| 17 | `ID17_CRIPTO_LIQUIDITY_SURGE_DIRECTIONAL_XS_7D` | `cripto_prop` | Top-50 liquido causal sobre 221 perpetuos USDT PIT | 18 | 220 | — | `Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.62` |
| 18 | `ID18_CRIPTO_FUNDING_VELOCITY_XS_7D_DB` | `cripto_prop` | Top-30 liquido causal sobre 221 perpetuos USDT PIT (2020-2026-09) | 18 | 220 | — | `Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.65` |
| 19 | `ID19_CRIPTO_BTC_RESIDUAL_MOMENTUM_7D_DB` | `cripto_prop` | Top-30 liquido causal sobre 221 perpetuos USDT PIT | 18 | 220 | — | `Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.68` |
| 20 | `ID20_CRIPTO_OFI_UNCONGESTED_FUNDING_XS_7D` | `cripto_prop` | Top-30 liquido causal sobre 226 perpetuos USDT PIT (ofi_1d + funding) | 18 | 220 | — | `Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.65` |
| 21 | `ID21_CRIPTO_AGGREGATE_FUNDING_BREADTH_HYRO` | `cripto_prop` | BTCUSDT, ETHUSDT | 6 | 110 | — | `Encaje: cuenta=cripto_prop; ops_mes=6; ops_rep=110; potencia_rep=0.55` |
| 22 | `ID22_CREDIT_LEAD_LAG_HYG_IEF_TO_EQUITY` | `capital_propio` | SPY, QQQ | 6 | 200 | — | `Encaje: cuenta=capital_propio; ops_mes=6; ops_rep=200; potencia_rep=0.62` |
| 23 | `ID23_SECTOR_XSMOM_20D_VOLADJ_WEEKLY_11ETF` | `capital_propio` | 11 activos | 16 | 480 | — | `Encaje: cuenta=capital_propio; ops_mes=16; ops_rep=480; potencia_rep=0.75` |
| 24 | `ID24_SKEW_VIX_DEFENSIVE_VS_CYCLICAL_SPREAD` | `capital_propio` | 6 activos | 5 | 160 | — | `Encaje: cuenta=capital_propio; ops_mes=5; ops_rep=160; potencia_rep=0.58` |
| 25 | `ID25_YIELD_CURVE_SLOPE_TREND_SHY_TLT_WEEKLY` | `capital_propio` | TLT, IEF, IEI, SHY | 4.3 | 150 | — | `Encaje: cuenta=capital_propio; ops_mes=4.3; ops_rep=150; potencia_rep=0.6` |

## Protocolo comun de ejecucion para Claude

1. **Triage barato por lotes en `DESC` primero** (agrupando por familia/dataset para no fragmentar scripts): cada idea incluye una **puerta de descarte rapido en `DESC`** (bruto reciente 2022–2026 >= 2× costo + placebo + correlacion contra Nucleo 3P). Solo las que pasen `DESC` pasan a lectura unica congelada en `REP`.
2. **Pre-registro obligatorio:** copiar la linea `Encaje:` de cada ficha directamente al `PREREGISTRO.md` creado con `python -m edgelab nueva-campana`, y verificar con `python -m edgelab buscar` que no haya surgido un factor nuevo mientras tanto.
3. **Reglas inviolables:** `K61` (rezago estricto `< fecha_sesion` en CBOE, DIX/GEX, funding y metrics_w1), `K68` (roll ajustado / exclusion de empalme en `m1nt8`), `K66` (exceso de `DTB3` en ETFs largos), corte `< 2026-10-01` (nunca `TERMINAL`), y simulacion de cuenta con `python -m edgelab cuenta` antes de recomendar cualquier prop.

---

## Fichas completas de las 25 ideas

### 1. `ID01_GEX_REGIME_INTRADAY_ASYMMETRY` — Asimetria intradia por regimen de Gamma de Dealers (GEX Q1 ruptura vs GEX Q5 fade)

- **Encaje: cuenta=intradia_prop; ops_mes=16; ops_rep=480; potencia_rep=0.78; bruto_sd=0.06** (`veredicto=ENCAJA`)
- **Activos:** ES, NQ, YM, RTY
- **Ventana / horizonte:** 10:30-15:55 NY (misma sesion CME, plano antes 16:40)
- **Mecanismo economico:** Los market makers de opciones SPX en gamma negativa (GEX en quintil inferior Q1, causal 250d) cubren delta en la direccion del movimiento amplificando tendencias intradia; en gamma positiva alta (Q5) venden subas y compran bajas amortiguando extensiones (pista viva F-GEX-DIA-TENDENCIA-REV).
- **Diferencia vs `NO_REPETIR`:** F-GEX-DIA-TENDENCIA-REV solo se probo como filtro sobre T+Franklin+SOM (con REP/HOLDOUT ya gastados). F-DIA-TENDENCIA-NO-ANTICIPABLE no uso GEX. Aqui es regla autonoma de dos regimenes opuestos sin tocar T/Franklin/SOM.
- **Regla congelada:** GEX diario con rezago K61 (fecha_gex < fecha_sesion), percentil causal rodante 250 sesiones. A las 10:30 NY medir retorno 09:30-10:30 r1h (en ATR20 previo). Si |r1h| >= 0.35 ATR20: (a) si GEX <= p20 -> entrar a favor de signo(r1h); (b) si GEX >= p80 -> entrar en contra de signo(r1h). Stop estructural 1.5 ATR20, salida 15:55 NY. K68: excluir sesiones con empalme roll_nt8.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\dix\DIX_squeezemetrics_20261212.csv`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' (ES 1.21 pb, NQ 0.57 pb, YM 0.99 pb, RTY 1.63 pb; micros MES 1.57, MNQ 0.73).
- **Placebo y puerta DESC:** Placebo 1: permutar etiqueta de regimen GEX (Q1 vs Q5) entre dias de la misma epoca (500 veces). Placebo 2: signo aleatorio en los mismos dias. Puerta DESC: bruto >= 2x costo en 2022-2026 y p_mensual < 0.05 en canasta 4 indices.
- **Riesgo principal / auditoria:** Serie DIX/GEX inicia 2011-05; cambio de microestructura 0DTE desde 2022 puede desplazar umbrales p20/p80 (mitigado por percentil rodante 250d).

### 2. `ID02_GLOBEX_INVENTORY_UNWIND_RTH` — Desarme RTH del inventario nocturno Globex (18:00-09:25) condicionado a ratio_9d_vix < 1.10

- **Encaje: cuenta=intradia_prop; ops_mes=14; ops_rep=420; potencia_rep=0.75; bruto_sd=0.06** (`veredicto=ENCAJA`)
- **Activos:** ES, NQ, YM, RTY
- **Ventana / horizonte:** 09:30-15:55 NY
- **Mecanismo economico:** Lou, Polk & Skouras (2019) y Bogousslavsky (2021): clientelas nocturna (flujos globales/ETF) y diurna (market makers US) son distintas. Cuando Globex (18:00-09:25) acumula un desequilibrio grande sin panico de corto plazo (ratio_9d_vix < 1.10), el inventario se revierte parcialmente durante RTH.
- **Diferencia vs `NO_REPETIR`:** F-GAP-Y-RUPTURA-PREVIO-M1 midio gap 09:30 vs 16:00 sin separar el recorrido Globex ni filtrar panico de superficie de volatilidad; F-DERIVA-APERTURA-EUROPEA-APAGADA operaba 01:30-03:30.
- **Regla congelada:** Medir retorno Globex r_globex = (c_0925 - o_1800) / ATR20_previo. Si |r_globex| >= 0.75 y ratio_9d_vix (K61) < 1.10: entrar a las 09:35 NY en direccion -signo(r_globex), stop 1.5 ATR20, salida 15:55 NY. K68: excluir dias de empalme.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`; `E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' (bruto necesario 0.03-0.06 sd en 09:30-15:55).
- **Placebo y puerta DESC:** Placebo: misma condicion |r_globex| >= 0.75 con signo invertido (continuacion) y control de dias sin condicion. Puerta DESC: neto > 0 en 2022-2026, p_mensual < 0.05 y correlacion < 0.25 con IBS_US2.
- **Riesgo principal / auditoria:** Dias de datos macro 08:30 ET que generan tendencia real durante RTH; se controla con stop 1.5 ATR y filtro ratio_9d_vix.

### 3. `ID03_CL_EIA_POST_INVENTORY_DRIFT` — Deriva post-EIA en Petroleo Crudo (CL, miercoles 10:45-15:55 NY) con spread real medido

- **Encaje: cuenta=intradia_prop; ops_mes=4.2; ops_rep=150; potencia_rep=0.55; bruto_sd=0.07** (`veredicto=ENCAJA`)
- **Activos:** CL
- **Ventana / horizonte:** 10:45-15:55 NY (miercoles con shock 10:25-10:45)
- **Mecanismo economico:** El informe semanal EIA de crudo (miercoles 10:30 NY) dispara re-coberturas de refinerias y flujos fisicos/CTA durante el resto de la sesion NYMEX. A diferencia de NG (11.52 pb de costo RT), CL cuesta solo 4.27 pb (0.07 sd en movimiento).
- **Diferencia vs `NO_REPETIR`:** F-NG-EIA-CONTINUACION solo midio Gas Natural (NG, jueves, casi 3x mas caro en bps). CL no se habia medido con spread real (recien medido 2026-12-17: 1.46 ticks RTH).
- **Regla congelada:** Todos los miercoles habiles (sin empalme K68): medir r_eia = (c_1045 - c_1025) / ATR20_previo. Si |r_eia| >= 0.30, entrar a las 10:45 NY en direccion signo(r_eia), stop 1.25 ATR20, salida 15:55 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\CL_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos('CL', 'base') = 3.862 ticks (4.27 pb) y 'adverso' (spread real 1.46 t ya en costos_canonicos.json).
- **Placebo y puerta DESC:** Placebo: aplicar exactamente la misma regla 10:25-10:45 -> 15:55 en martes y jueves (dias sin EIA crudo). Puerta DESC: exceso neto miercoles vs martes/jueves positivo y bruto 2022-2026 >= 2x costo.
- **Riesgo principal / auditoria:** Miercoles feriados donde el EIA se desplaza a jueves; la condicion |r_eia| >= 0.30 filtra automaticamente miercoles sin informe.

### 4. `ID04_TREASURY_0830_MACRO_SESSION_DRIFT_ZN_ZB` — Continuacion RTH en Bonos del Tesoro (ZN, ZB) tras shock macro 08:30 ET (08:45-15:00 NY)

- **Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=320; potencia_rep=0.68; bruto_sd=0.36** (`veredicto=ENCAJA`)
- **Activos:** ZN, ZB
- **Ventana / horizonte:** 08:45-15:00 NY
- **Mecanismo economico:** Los anuncios macro US (CPI, NFP, Retail Sales, PCE, GDP, Claims) se publican a las 08:30 ET ~10-12 veces/mes. Tras un salto inicial de tasas 08:25-08:45, los fondos de renta fija y aseguradoras reajustan duracion lentamente durante RTH. Ambos bonos ya tienen spread real medido (1.00 tick).
- **Diferencia vs `NO_REPETIR`:** F-ANUNCIOS-MACRO-DIAS fue largo incondicional en acciones; F-POST-FOMC-CONTINUACION-NO fue 10 dias post-FOMC (8 eventos/ano). Aqui son ~10 ops/mes intradia en bonos puros, sin depender de calendario manual.
- **Regla congelada:** En ZN y ZB (excluyendo empalmes K68): medir r_0830 = (c_0845 - c_0825) / ATR20_previo. Si |r_0830| >= 0.40, entrar a las 08:45 NY en direccion signo(r_0830), stop 1.25 ATR20, salida 15:00 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ZN_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ZB_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): ZN 3.17t (4.75 pb, 0.36 sd), ZB 3.09t (9.39 pb, 0.29 sd).
- **Placebo y puerta DESC:** Placebo: misma regla desplazada a 11:00-11:20 -> 15:00 NY (sin cluster macro) y permutacion de signos. Puerta DESC: bruto 2022-2026 >= 2x costo en ZN+ZB y correlacion < 0.15 con equity.
- **Riesgo principal / auditoria:** Slippage mayor a 1 tick en los primeros minutos post-08:30; por eso la entrada espera 15 minutos (08:45 NY) y se prueba en escenario 'adverso'.

### 5. `ID05_LONDON_NY_HANDOFF_COMMODITIES_CL_HG_SI` — Relevo Londres -> NY (08:00-14:30 NY) en commodities industriales (CL, HG, SI) tras compresion asiatica

- **Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=360; potencia_rep=0.7; bruto_sd=0.19** (`veredicto=ENCAJA`)
- **Activos:** CL, HG, SI
- **Ventana / horizonte:** 08:00-14:30 NY
- **Mecanismo economico:** En energia y metales industriales el flujo comercial real despierta en Londres (LME/ICE) y se consolida en NYMEX/COMEX. Una sesion asiatica comprimida seguida de ruptura limpia en Londres (03:00-08:00 NY) induce continuacion al entrar el flujo NY.
- **Diferencia vs `NO_REPETIR`:** F-ORO-INTRADIA-NO-PAGA-COSTO fue solo Oro (GC); F-ORB30-RR1-Y-EUROPA-REFUTADOS fue ORB 30m 1:1 sin filtro de compresion ni HG/SI (que recien hoy tienen spread real medido).
- **Regla congelada:** Medir rango Asia (18:00-03:00 NY) / ATR20_previo < 0.40 y retorno Londres r_lon = (c_0800 - c_0300) / ATR20_previo con |r_lon| >= 0.45. Entrar a las 08:05 NY a favor de signo(r_lon), stop 1.5 ATR20, salida 14:30 NY (cierre pit NYMEX/COMEX). K68: excluir empalmes.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\CL_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\HG_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\SI_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): CL 4.27 pb (0.07 sd), HG 3.27 pb (0.14 sd), SI 3.75 pb (0.19 sd).
- **Placebo y puerta DESC:** Placebo: dias con ruptura en Londres pero SIN compresion asiatica, y permutacion de signos. Puerta DESC: positivo en >= 2/3 activos, p_mensual < 0.05 en canasta y bruto 2022-2026 >= 2x costo.
- **Riesgo principal / auditoria:** En SI el spread sube en ETH, pero aqui la entrada es 08:05 NY y salida 14:30 NY (100% dentro de RTH liquido).

### 6. `ID06_GLOBEX_CONTANGO_CALM_CARRY_ES_NQ_YM_RTY` — Deriva nocturna CME (18:05-09:25 NY) condicionada a contango profundo + baja VVIX (stop amplio)

- **Encaje: cuenta=intradia_prop; ops_mes=15; ops_rep=450; potencia_rep=0.72; bruto_sd=0.08** (`veredicto=ENCAJA`)
- **Activos:** ES, NQ, YM, RTY
- **Ventana / horizonte:** 18:05-09:25 NY (misma sesion CME, plano toda la tarde y antes de 16:40)
- **Mecanismo economico:** F-C2VZ-VENTAJA-NOCTURNA y F-C2VZ-GLOBEX-HOLDOUT-A6 confirmaron que la prima de riesgo/cobertura en indices CME se cobra en la sesion nocturna 18:00-09:30 NY, pero el stop 0.5 ATR ahogaba el neto. Condicionar por superficie CBOE completa (ratio_vix_3m < 0.90 y VVIX < 95, K61) con stop amplio 2.0 ATR evita el ruido nocturno y captura el carry institucional.
- **Diferencia vs `NO_REPETIR`:** F-C2VZ-GLOBEX-HOLDOUT-A6 dejo anotado explicitamente: 'un stop mas ancho (friccion en R menor) seria una regla nueva con pre-registro'. Ademas sustituye VXN/VIX por ratio_vix_3m + VVIX de la nueva superficie CBOE.
- **Regla congelada:** Con datos CBOE K61 (< fecha_sesion): si ratio_vix_3m < 0.90 y VVIX < 95 y cierre RTH previo > SMA200: comprar 18:05 NY, stop 2.0 ATR20, salir 09:25 NY (100% dentro de sesion CME, cero overnight en corte 16:40). K68: excluir empalmes.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`; `E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' (0.04-0.08 sd en 18:00-09:30).
- **Placebo y puerta DESC:** Placebo: comparar exceso de R/op contra comprar TODAS las noches Globex del mismo ano (control de deriva pasiva). Puerta DESC: superar al control pasivo en Sharpe y Ret/MDD, y pasar simulador LucidFlex (`edgelab cuenta`).
- **Riesgo principal / auditoria:** Exposicion long-equity nocturna correlacionada con IBS_US2; medir correlacion diaria contra IBS_SESION antes de abrir REP.

### 7. `ID07_FX_POST_WMR_FIXING_REVERSION_6E_6B` — Reversion post-fixing WM/Reuters (11:05-15:55 NY) en 6E y 6B tras empuje 08:00-11:00 NY

- **Encaje: cuenta=intradia_prop; ops_mes=8.5; ops_rep=280; potencia_rep=0.62; bruto_sd=0.19** (`veredicto=ENCAJA`)
- **Activos:** 6E, 6B
- **Ventana / horizonte:** 11:05-15:55 NY
- **Mecanismo economico:** Evans (2018) y Melvin & Prins (2015): las ordenes mecanicas al fixing de las 16:00 Londres (11:00 NY) empujan temporalmente el precio entre 08:00 y 11:00 NY; al cesar el flujo forzado tras las 11:00 NY, el exceso de inventario revierte durante la tarde NY.
- **Diferencia vs `NO_REPETIR`:** H2 de huecos_intradia_prop_20261215 midio solo el fin de mes (1.4 ops/mes) ANTES del fixing (08:00-11:00). Aqui operamos todos los dias de empuje fuerte DESPUES del fixing (11:05-15:55 NY, ~8.5 ops/mes).
- **Regla congelada:** En 6E y 6B (sin empalme K68): medir r_pre = (c_1100 - c_0800) / ATR20_previo. Si |r_pre| >= 0.60 y |c_0845 - c_0825|/ATR20_previo < 0.35 (excluir shock macro 08:30): entrar 11:05 NY en direccion -signo(r_pre), stop 1.25 ATR20, salida 15:55 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\6E_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\6B_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): 6E 1.83 pb (0.13 sd), 6B 2.92 pb (0.19 sd).
- **Placebo y puerta DESC:** Placebo: misma condicion en ventana desplazada (12:00-15:00 -> 15:55) y signo invertido. Puerta DESC: positivo en 6E y 6B, bruto 2022-2026 >= 2x costo y correlacion ~0 con indices US.
- **Riesgo principal / auditoria:** Semanas de cambio de horario asincronico US/UK (2-3 semanas/ano) donde 16:00 Londres cae a las 12:00 NY; usar tz Europe/London exacta.

### 8. `ID08_VOL_SURFACE_DECOMPRESSION_SWING_INDICES` — Descompresion de panico de corto plazo en curva VIX (ratio_9d_vix cruza bajo 1.00 tras > 1.10)

- **Encaje: cuenta=swing_prop; ops_mes=5.5; ops_rep=180; potencia_rep=0.65** (`veredicto=ENCAJA`)
- **Activos:** ES, NQ, YM, RTY
- **Ventana / horizonte:** Swing 4 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** Cuando la volatilidad de 9 dias supera en >10% al VIX (panico inmediato) y luego revierte por debajo de 1.00, los fondos vol-control y dealers de opciones recompran exposicion sistematicamente durante los 3-5 dias siguientes.
- **Diferencia vs `NO_REPETIR`:** F-CRASH-VIX-INVERTIDA-REFUTADO usaba VIX9D/VIX >= 1 como veto sobre IBS. Aqui es una senal independiente de salida de backwardation (no compra durante la caida, sino en la descompresion).
- **Regla congelada:** Datos CBOE K61: condicion = max(ratio_9d_vix en t-5..t-2) > 1.10 AND ratio_9d_vix[t-1] < 1.00 (sin entrada previa en 5d). Comprar apertura/cierre de ES, NQ, YM, RTY, mantener 4 sesiones (salida al cierre t+4), stop 2.5 ATR20. K68: roll ajustado.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`; `E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') en futuros (Darwinex Zero Futures evita swap CFD).
- **Placebo y puerta DESC:** Control de exposicion: comparar contra ventanas aleatorias de 4 sesiones del mismo ano y medir solapamiento Jaccard con IBS_US2. Puerta DESC: exceso positivo sobre control de exposicion y Jaccard < 0.35 con IBS_US2.
- **Riesgo principal / auditoria:** Menor frecuencia en anos muy calmos (ej. 2017); evaluada como canasta 4 indices para superar >= 4 ops/mes.

### 9. `ID09_DIX_DARK_POOL_ACCUMULATION_SWING` — Acumulacion institucional en Dark Pools (DIX > p85 causal + retroceso 5d) -> swing 5 sesiones

- **Encaje: cuenta=swing_prop; ops_mes=6.5; ops_rep=210; potencia_rep=0.64** (`veredicto=ENCAJA`)
- **Activos:** ES, NQ, YM, RTY
- **Ventana / horizonte:** Swing 5 sesiones (Darwinex Zero Futures / IBKR)
- **Mecanismo economico:** DIX mide la fraccion de volumen en dark pools ejecutada como ventas cortas de market makers (es decir, compras institucionales ocultas). Cuando DIX alcanza su percentil > 85 durante un retroceso de 5 dias, la cobertura del inventario del dealer impulsa el precio a 5 dias.
- **Diferencia vs `NO_REPETIR`:** F-DIA-TENDENCIA-CLASES-NUEVAS-NULAS solo probo DIX para predecir dias de tendencia intradia; nunca se midio DIX como senal de acumulacion multi-dia (5 sesiones) en EdgeLab.
- **Regla congelada:** Con DIX K61 (< fecha_sesion): DIX[t-1] >= percentil_85_rodante_250d(DIX) AND retorno_5d_ES[t-1] < 0. Largo ES, NQ, YM, RTY por 5 sesiones (sin solape por activo), stop 2.5 ATR20. K68: roll ajustado.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\dix\DIX_squeezemetrics_20261212.csv`; `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') (0.6-1.6 pb, despreciable en swing 5d).
- **Placebo y puerta DESC:** Placebo: misma condicion retorno_5d < 0 pero con DIX < p50 (para aislar que DIX aporta sobre el mero rebote) y control de exposicion. Puerta DESC: delta R (DIX > p85 vs DIX < p50) > 0 con p < 0.05.
- **Riesgo principal / auditoria:** DIX inicia en mayo 2011; requiere validar que la ventaja no sea solo IBS disfrazado (chequear correlacion con IBS_US2).

### 10. `ID10_VVIX_TERM_STRESS_DURATION_HEDGE_ZN_ZB` — Demanda de duracion en Tesoros (ZN, ZB) por estres de VVIX + inversion larga VIX3M/VIX6M

- **Encaje: cuenta=swing_prop; ops_mes=4.8; ops_rep=165; potencia_rep=0.58** (`veredicto=ENCAJA`)
- **Activos:** ZN, ZB
- **Ventana / horizonte:** Swing 5 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** Shocks de volatilidad de volatilidad (VVIX > 115) combinados con inversion en el tramo largo de volatilidad (VIX3M > VIX6M) fuerzan desapalancamiento de fondos risk-parity hacia Tesoros largos, aportando cobertura de crisis (correlacion negativa con equity).
- **Diferencia vs `NO_REPETIR`:** F-DIV-ORT-NO-REPETIR-20261213 descarto FTQ_VIX (VIX simple) en bonos. Aqui se usan VVIX y slope_3m_6m (datos nuevos CBOE) y spread real de ZN/ZB (recien medido: 1.00 tick).
- **Regla congelada:** Con CBOE K61: si VVIX[t-1] > 115 AND slope_3m_6m[t-1] < 0 (VIX3M > VIX6M) -> largo ZN y ZB por 5 sesiones; opcional rama simetrica: si VVIX < 85 y pendiente_ZN_20d < 0 -> corto ZN y ZB 5 sesiones (verificar ambas por separado en DESC). K68 roll ajustado.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ZN_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ZB_M1_nonadj_utc.parquet`; `E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): ZN 4.75 pb, ZB 9.39 pb.
- **Placebo y puerta DESC:** Placebo: permutacion de fechas de entrada dentro del mismo ano (control de deriva de tasas). Puerta DESC: exceso positivo y correlacion negativa (< -0.10) con el Nucleo 3P en meses malos de acciones.
- **Riesgo principal / auditoria:** En regimenes inflacionarios tipo 2022 bonos y acciones cayeron juntos; verificar subperiodos 2022-2026 especificamente.

### 11. `ID11_COPPER_GOLD_MACRO_ROTATION_BONDS_FX` — Barometro macro Cobre/Oro (HG/GC z-20d) para swing 5d en Bonos (ZN, ZB) y FX (6E, 6B)

- **Encaje: cuenta=swing_prop; ops_mes=11; ops_rep=360; potencia_rep=0.68** (`veredicto=ENCAJA`)
- **Activos:** ZN, ZB, 6E, 6B
- **Ventana / horizonte:** Swing 5 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** El ratio HG/GC resume en tiempo real expectativas de crecimiento industrial frente a refugio monetario. Impulsos fuertes del ratio lideran el re-pricing lento de tasas soberanas (sentido inverso) y divisas europeas (mismo sentido).
- **Diferencia vs `NO_REPETIR`:** F-FABRICA-PRIMAS-PROP-V3 probo el ratio de metales operando los propios metales; aqui HG/GC es solo variable macro para operar bonos (ZN, ZB) y FX (6E, 6B) con spreads reales medidos.
- **Regla congelada:** Construir series back-adjusted K68 de HG y GC. Calcular z_hggc = z-score causal 60d del retorno 10d de log(HG/GC) (K61). Si z_hggc > +1.25: corto ZN/ZB y largo 6E/6B por 5 sesiones. Si z_hggc < -1.25: largo ZN/ZB y corto 6E/6B por 5 sesiones.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\HG_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\GC_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ZN_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ZB_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\6E_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\6B_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') en ZN, ZB, 6E, 6B (1.8-9.4 pb, todos medidos).
- **Placebo y puerta DESC:** Placebo: barajar en bloques de 1 mes el z_hggc (500 repeticiones). Puerta DESC: Sharpe mensual > 0.60 en canasta 4 mercados, p < 0.05 y positivo en >= 3/4 activos.
- **Riesgo principal / auditoria:** Cambios de correlacion macro entre metales y EUR/GBP en shocks geopoliticos especificos de energia europea.

### 12. `ID12_VOL_SQUEEZE_BREAKOUT_6_NO_EQUITY` — Ruptura swing tras compresion extrema de volatilidad (ATR5/ATR50 < 0.55) en 6 no-equity

- **Encaje: cuenta=swing_prop; ops_mes=8; ops_rep=260; potencia_rep=0.65** (`veredicto=ENCAJA`)
- **Activos:** ZN, ZB, SI, HG, CL, NG
- **Ventana / horizonte:** Swing 5-8 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** La volatilidad en tasas, metales y energia exhibe clustering pronunciado. Tras una contraccion extrema de rango (equilibrio transitorio de inventarios/posicionamiento), la ruptura direccional de 10 dias suele iniciar un tramo tendencial con recorrido amplio frente al costo.
- **Diferencia vs `NO_REPETIR`:** F-MOTOR-PROP-RETIROS probo NR7 STOP intradia sin overnight; F-SQX-CATALOGO-NO probo inside bar H4 con stop estrecho (anotando 'solo con stop mas ancho'). Nunca se probo compresion D1 en los 6 no-equity con spreads recien medidos.
- **Regla congelada:** Sobre series diarias back-adjusted K68: si ATR5 / ATR50 < 0.55 en t-1 y cierre t rompe max/min de ultimas 10 sesiones: entrar en direccion de la ruptura, stop estructural 2.0 ATR20, salida por tiempo a 8 sesiones (o cruce SMA10). Sin solape por activo.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ZN_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ZB_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\SI_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\HG_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\CL_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NG_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') con los 6 spreads recien medidos (3.3-11.5 pb vs recorrido 8d ~200-500 pb).
- **Placebo y puerta DESC:** Placebo: rupturas de 10 dias SIN compresion previa (ATR5/ATR50 > 0.90) y signos aleatorios. Puerta DESC: Sharpe > 0.60, positivo en >= 4/6 mercados y mejor que ruptura sin compresion.
- **Riesgo principal / auditoria:** NG tiene friccion de 11.52 pb; reportar canasta con y sin NG para verificar robustez.

### 13. `ID13_US_SHOCK_SPILLOVER_INTL6_SWING` — Transmision retardada US -> 6 indices internacionales (Asia/Europa) tras shock extremo en ES

- **Encaje: cuenta=swing_prop; ops_mes=10; ops_rep=300; potencia_rep=0.66** (`veredicto=ENCAJA`)
- **Activos:** DEUIDXEUR, FRAIDXEUR, GBRIDXGBP, JPNIDXJPY, AUSIDXAUD, HKGIDXHKD
- **Ventana / horizonte:** Swing 2-3 sesiones (M1 Dukascopy bid/ask reales; Darwinex Zero / The5ers)
- **Mecanismo economico:** Rapach, Strauss & Zhou (JF 2013): los retornos de EE.UU. lideran a los mercados internacionales por fricciones de informacion y rebalanceo diferido de fondos globales (ETFs EFA/regionales que ajustan T+1/T+2).
- **Diferencia vs `NO_REPETIR`:** F-IBS-INTL6-M1-Y-XS-MN-NO probo IBS <= 0.20 en estos 6 CFDs; F-TR-NO-TRANSFIERE-EUROPA-B probo T/R intradia. Aqui la senal proviene del shock lider de ES/NQ hacia la continuacion/ajuste en 6 plazas internacionales.
- **Regla congelada:** Cuando el retorno diario RTH de ES excede |r_ES| >= 1.5 ATR20_ES (conocido 16:00 NY, K61): entrar en los 6 indices internacionales en su apertura liquida siguiente (tras pasar el gap de apertura, 15 min despues de abrir bolsa local) en direccion signo(r_ES), salida al cierre local de 2 sesiones despues. Evaluar con spread real ask-bid M1 + swap overnight.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\dukascopy_parquet_dev\DEUIDXEUR\DEUIDXEUR_m1.parquet`; `E:\dukascopy_parquet_dev\FRAIDXEUR\FRAIDXEUR_m1.parquet`; `E:\dukascopy_parquet_dev\GBRIDXGBP\GBRIDXGBP_m1.parquet`; `E:\dukascopy_parquet_dev\JPNIDXJPY\JPNIDXJPY_m1.parquet`; `E:\dukascopy_parquet_dev\AUSIDXAUD\AUSIDXAUD_m1.parquet`; `E:\dukascopy_parquet_dev\HKGIDXHKD\HKGIDXHKD_m1.parquet`
- **Costo canonico:** Spread real bid/ask del propio parquet M1 Dukascopy + 1-2 ticks slippage + swap overnight (costos.swap_overnight_r en rama larga).
- **Placebo y puerta DESC:** Placebo: dias con |r_ES| < 0.5 ATR20 y signo invertido (reversion). Puerta DESC: neto > 0 tras spread real y swap en >= 4/6 indices, con p_mensual < 0.05.
- **Riesgo principal / auditoria:** Gran parte del spillover puede ocurrir en el gap de apertura local; por eso la entrada se fuerza 15 min DESPUES de abrir la bolsa local.

### 14. `ID14_FX_G10_XSMOM_WEEKLY_DOLLAR_NEUTRAL` — Momentum transversal semanal (20d, skip 1d) en 7 divisas G10 (100% dollar-neutral)

- **Encaje: cuenta=swing_prop; ops_mes=17; ops_rep=500; potencia_rep=0.72** (`veredicto=ENCAJA`)
- **Activos:** EURUSD, GBPUSD, AUDUSD, CADUSD, CHFUSD, JPYUSD, NZDUSD
- **Ventana / horizonte:** Rebalanceo semanal (viernes cierre / lunes apertura, Darwinex Zero / The5ers)
- **Mecanismo economico:** Menkhoff et al. (JFE 2012, Currency Momentum Strategies): el momentum transversal de 1 mes entre divisas G10 captura divergencias de politica monetaria y flujos de balanza de pagos, neutralizando la exposicion direccional al USD.
- **Diferencia vs `NO_REPETIR`:** F-LIT-MACRO-CFD probo TSMOM direccional sin fin de semana; F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES probo reversion. Nunca se probo XSMOM semanal dollar-neutral en las 7 divisas G10 de fabrica_primas_prop.
- **Regla congelada:** Cada miercoles o viernes (K61): ordenar las 7 divisas G10 por retorno 20d ajustado por vol 20d (skip 1d). Largo top-2, corto bottom-2, ponderacion inversa a volatilidad 20d, banda muerta (mantener si sigue en top-3 / bottom-3) para bajar rotacion. Costo: 3 pb por pata (6 pb stress).
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\fabrica_primas_prop\EURUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\GBPUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\AUDUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\CADUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\CHFUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\JPYUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\NZDUSD.parquet`
- **Costo canonico:** 3 pb por pata (equivalente a ~1.5-2.9 pb en futuros CME 6E/6B/6A/6C/6J) + estres 6 pb; carry neto aprox neutro al ser L/S.
- **Placebo y puerta DESC:** Placebo: permutacion transversal semanal de rankings (500 veces). Puerta DESC: Sharpe mensual > 0.65 a 6 pb, positivo 2020-2026 y correlacion < 0.15 con Nucleo 3P.
- **Riesgo principal / auditoria:** En pares CFD OTC el diferencial de swap puede afectar si el ranking queda largo divisas de tasa baja (JPY/CHF); verificar carry neto.

### 15. `ID15_COMMODITY_RELATIVE_SPREAD_SWING_5D` — Reversion swing 5d en spreads fisicos de commodities (GC/SI, GC/HG, CL/NG) por z-score 10d

- **Encaje: cuenta=swing_prop; ops_mes=7; ops_rep=220; potencia_rep=0.62** (`veredicto=ENCAJA`)
- **Activos:** GC, SI, HG, CL, NG
- **Ventana / horizonte:** Swing 5 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** Pares economicamente ligados (metales preciosos GC/SI, oro/cobre GC/HG, energia CL/NG) sufren desalineaciones de corto plazo por flujos especulativos o cierres de mes/roll que revierten en horizontes de 5 dias (no intradia).
- **Diferencia vs `NO_REPETIR`:** F-VALOR-RELATIVO-INTRADIA descarto SI:GC solo en intradia (donde el spread no vuelve en el mismo dia y las 2 patas comen el recorrido). En swing 5d la volatilidad es 5-8x mayor y todos los spreads ya estan medidos.
- **Regla congelada:** Sobre retornos diarios back-adjusted K68: para cada par (GC-SI, GC-HG, CL-NG) construir spread vol-neutral (beta = vol20_A / vol20_B, K61). Medir z-score causal 60d del retorno acumulado 10d del spread. Si |z| >= 2.0 y |ret_60d_spread| < 2.5*vol60 (evitar quiebre estructural): entrar contra el desvio por 5 sesiones (stop 2.0 ATR_spread).
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\GC_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\SI_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\HG_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\CL_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NG_M1_nonadj_utc.parquet`
- **Costo canonico:** Suma de costos.friccion_rt_puntos('base') de ambas patas (GC+SI ~5.3 pb, GC+HG ~4.8 pb, CL+NG ~15.8 pb).
- **Placebo y puerta DESC:** Placebo: emparejamiento aleatorio (pares falsos como GC-NG) y signo invertido. Puerta DESC: Sharpe > 0.60 en canasta 3 pares, positivo en >= 2/3 pares y correlacion ~0 con acciones.
- **Riesgo principal / auditoria:** Tendencias estructurales de ratio (ej. plata o gas en squeeze); mitigado por filtro de tendencia 60d y stop en spread.

### 16. `ID16_CRIPTO_VOL_COMPRESSION_BREAKOUT_TOP100` — Compresion-ruptura D1 en universo amplio Top-100 PIT (ATR5/ATR30 < 0.50 + ruptura 20d)

- **Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.65** (`veredicto=ENCAJA`)
- **Activos:** Top-100 liquido causal sobre 221 perpetuos USDT PIT (Bybit-elegible)
- **Ventana / horizonte:** Swing 5-10 dias (HyroTrader Bybit API / Lighter post-only)
- **Mecanismo economico:** En altcoins, largos periodos de contraccion de volatilidad (ATR5/ATR30 < 0.50) concentran stops y liquidez en bordes de rango; al romper el rango de 20 dias sobre un universo amplio (top-100) se captura la expansion tendencial con alta asimetria y frecuencia.
- **Diferencia vs `NO_REPETIR`:** F-CRIPTO-INTERDIA-EVENTO-RUIDOSO descarto eventos en top-20 pero anoto explicitamente: 'Lo que cambiaria esto: compresion-ruptura con un universo mucho mayor (top 100)'. Tambien evita F-CRIPTO-OI-POSICIONAMIENTO-SIN-VENTAJA (SIN_FACTOR en metrics_w1).
- **Regla congelada:** Universo: top-100 liquido causal (sin acciones tokenizadas ni stablecoins, >= 180d listado en Bybit para HyroTrader). Senal D1 K61: ATR5/ATR30 < 0.50 en t-1 y cierre t rompe max/min de 20d. Entrar a favor de la ruptura, stop 2.0 ATR20, salida a 7d o trailing 2.0 ATR, maximo 10 posiciones simultaneas (cap nocional <= 2x para HyroTrader). Costos 10/40 bps + funding real.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\crypto_binance_pit_4h`; `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`
- **Costo canonico:** 0 bps (Lighter post-only), 10 bps (Bybit/HyroTrader maker/VIP) y 40 bps (taker stress) + funding real 8h.
- **Placebo y puerta DESC:** Placebo: rupturas de 20d SIN compresion previa (ATR5/ATR30 > 0.90) y permutacion de signos (500x). Puerta DESC: Sharpe > 0.85 a 10 bps con funding incluido, correlacion < 0.30 con CRIPTO_COMBO y prueba en `edgelab cuenta` (HyroTrader).
- **Riesgo principal / auditoria:** Correlacion simultanea de rupturas en un mismo dia de BTC; controlar exposicion neta maxima (cap 60% del mismo lado).

### 17. `ID17_CRIPTO_LIQUIDITY_SURGE_DIRECTIONAL_XS_7D` — Expansion semanal de liquidez en USD (log qvol_7d/qvol_30d * signo_ret_7d, 100% dollar-neutral)

- **Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.62** (`veredicto=ENCAJA`)
- **Activos:** Top-50 liquido causal sobre 221 perpetuos USDT PIT
- **Ventana / horizonte:** Rebalanceo semanal con banda muerta top-6 / hold <= 12
- **Mecanismo economico:** La aceleracion sostenida de volumen en dolares (7d vs 30d) acompanada de retorno positivo refleja migracion real de capital y atencion institucional hacia un ecosistema; con tenencia >= 7d y banda muerta evita el ruido de picos de 1 dia.
- **Diferencia vs `NO_REPETIR`:** F-CRIPTO-INTERDIA-SIN-BRUTO probo picos de volumen de 1 dia en top-20; F-CRIPTO-MN-ORTOGONAL-DESC-NO probo ticket_size (tamano de orden), no aceleracion de volumen USD 7d/30d. Reemplaza OI/Top-Trader ya cerrado en F-CRIPTO-OI-POSICIONAMIENTO-SIN-VENTAJA.
- **Regla congelada:** Sobre top-50 liquido causal PIT (sin acciones tokenizadas): senal semanal K61 = log(qvol_7d / qvol_30d) * signo(ret_7d). 100% dollar-neutral, largo top-6 / corto bottom-6 con banda muerta hold <= 12. Medir con 0, 10 y 40 bps + funding real 8h.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\crypto_binance_pit_4h`; `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`
- **Costo canonico:** 0, 10 y 40 bps + funding real de funding_1d_panel_pre20261001.parquet.
- **Placebo y puerta DESC:** Placebo: permutacion transversal semanal (500x) + auditoria prefijo causal bit-a-bit. Puerta DESC: Sharpe > 0.80 a 10 bps + funding y correlacion < 0.30 con CRIPTO_COMBO y XS_TAKER_FLOW_7D_DB.
- **Riesgo principal / auditoria:** Picos transitorios de volumen en deslistados o pumps aislados; mitigado por universo top-50 liquido y promedio 7d.

### 18. `ID18_CRIPTO_FUNDING_VELOCITY_XS_7D_DB` — Velocidad/aceleracion de Funding Rate (7d vs 28d, 100% dollar-neutral con banda muerta)

- **Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.65** (`veredicto=ENCAJA`)
- **Activos:** Top-30 liquido causal sobre 221 perpetuos USDT PIT (2020-2026-09)
- **Ventana / horizonte:** Rebalanceo cada 7 dias con banda muerta top-6 / hold <= 12
- **Mecanismo economico:** El nivel estatico de funding esta arbitrado por cash-and-carry, pero el CAMBIO sostenido (media 7d menos media 28d) mide migracion reciente de demanda de apalancamiento perpetuo frente a spot sin sufrir el turnover de 8h/24h.
- **Diferencia vs `NO_REPETIR`:** F-CRIPTO-FUNDING-CARRY-PIT descarto carry por nivel y reversion de shock 8h. Aqui se mide aceleracion 7d-28d sobre el nuevo panel PIT completo 2020-2026-09 (221 monedas incluyendo deslistadas) con compresion de turnover.
- **Regla congelada:** Con funding_1d_panel_pre20261001.parquet (K61): signal = mean(funding, 7d) - mean(funding, 28d) sobre top-30 liquido causal (Bybit-elegible >= 180d, vol >= 50M para HyroTrader). 100% dollar-neutral, banda muerta top-6 / hold <= 12. Evaluar signo de momentum de demanda (+signal) con funding real descontado.
- **Datos locales verificados:** `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`; `E:\EdgeLab-rev1206\data\crypto_binance_pit_4h`
- **Costo canonico:** 0, 10 y 40 bps + funding real exacto pagado/cobrado cada 8h.
- **Placebo y puerta DESC:** Placebo: permutacion transversal semanal (500x). Puerta DESC: Sharpe > 0.80 a 10 bps tras funding, turnover anual controlado y baja correlacion con CRIPTO_COMBO.
- **Riesgo principal / auditoria:** Ir largo en monedas con funding acelerando paga funding; la prueba explicita con funding real 8h decide si el precio paga el carry.

### 19. `ID19_CRIPTO_BTC_RESIDUAL_MOMENTUM_7D_DB` — Continuacion del residuo de alts frente a BTC (beta-neutral 30d, 7d con banda muerta)

- **Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.68** (`veredicto=ENCAJA`)
- **Activos:** Top-30 liquido causal sobre 221 perpetuos USDT PIT
- **Ventana / horizonte:** Rebalanceo cada 7 dias con banda muerta top-6 / hold <= 12
- **Mecanismo economico:** Ortogonalizar los retornos de altcoins contra su beta rodante a BTC aisla fuerza idiosincratica genuina (flujo de ecosistema/liquidez) del mero apalancamiento a BTC, reduciendo drasticamente los latigazos en cambios de tendencia de Bitcoin.
- **Diferencia vs `NO_REPETIR`:** F-CRIPTO-INTERDIA-SIN-BRUTO probo reversion en top-20 y anoto explicitamente: 'continuacion del residuo de alts frente a BTC (signo contrario de D5) como hipotesis nueva'. F-CRIPTO-MN-14D-LVOL-DESC uso retorno bruto 14d, no residuo ortogonalizado.
- **Regla congelada:** Estimar beta_30d causal de cada moneda contra BTC con retornos diarios (K61). Calcular residuo acumulado 7d (skip 1d): sum(r_i - beta_30d * r_BTC) / vol_14d_residuo. 100% dollar-neutral top-6 / hold <= 12 sobre top-30 liquido PIT. Costos 0/10/40 bps + funding.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\crypto_binance_pit_4h`; `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`
- **Costo canonico:** 0, 10 y 40 bps + funding real 8h.
- **Placebo y puerta DESC:** Placebo: permutacion transversal (500x) + comparacion de correlacion contra CRIPTO_COMBO. Puerta DESC: Sharpe > 0.90 a 10 bps y correlacion < 0.40 con CRIPTO_COMBO.
- **Riesgo principal / auditoria:** Correlacion parcial con XSMOM de CRIPTO_COMBO; exigir aporte marginal positivo al Sharpe combinado con CRIPTO_COMBO.

### 20. `ID20_CRIPTO_OFI_UNCONGESTED_FUNDING_XS_7D` — OFI 7d acumulado filtrado por funding no congestionado (< p80, 100% dollar-neutral)

- **Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.65** (`veredicto=ENCAJA`)
- **Activos:** Top-30 liquido causal sobre 226 perpetuos USDT PIT (ofi_1d + funding)
- **Ventana / horizonte:** Rebalanceo cada 7 dias con banda muerta top-6 / hold <= 12
- **Mecanismo economico:** Flujo neto agresivo de ordenes positivo (OFI 7d) cuando el funding todavia NO esta recalentado senala acumulacion institucional antes de la euforia minorista; a la vez evita pagar funding extremo en la pata larga.
- **Diferencia vs `NO_REPETIR`:** XS_TAKER_FLOW_7D_DB uso taker_qvol puro sin ofi_1d ni filtro de crowding de funding; F-CRIPTO-INTRADIA-SIN-BRUTO uso OFI en barras de 1h (alto turnover taker).
- **Regla congelada:** Desde crypto_binance_pit_ofi_1d (K61): calcular OFI normalizado acumulado 7d. En pata larga exigir funding_7d <= p80 transversal; en pata corta exigir funding_7d >= p20 transversal (evitar pagar funding negativo extremo en shorts). Banda muerta top-6 / hold <= 12, 100% dollar-neutral.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\crypto_binance_pit_ofi_1d`; `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`
- **Costo canonico:** 0, 10 y 40 bps + funding real.
- **Placebo y puerta DESC:** Placebo: permutacion transversal (500x) y comparacion directa vs OFI 7d sin filtro de funding. Puerta DESC: Sharpe > 0.85 a 10 bps y mejora de carry/drawdown respecto a XS_TAKER_FLOW_7D_DB.
- **Riesgo principal / auditoria:** Correlacion alta con XS_TAKER_FLOW_7D_DB; medir correlacion en DESC y solo avanzar si supera o reemplaza limpiamente a taker flow.

### 21. `ID21_CRIPTO_AGGREGATE_FUNDING_BREADTH_HYRO` — Timing direccional BTC/ETH por Breadth + Funding agregado del top-20 (velocidad de cobro HyroTrader)

- **Encaje: cuenta=cripto_prop; ops_mes=6; ops_rep=110; potencia_rep=0.55** (`veredicto=ENCAJA`)
- **Activos:** BTCUSDT, ETHUSDT
- **Ventana / horizonte:** Swing semanal / 3-7 dias (HyroTrader Bybit API, tope 2x nocional)
- **Mecanismo economico:** El cuello de botella de CRIPTO_COMBO en HyroTrader fue el tope 2x nocional que comprime una cartera L/S a ~12% vol anual (solo 19% P(cobro 12m)). Un selector direccional en BTC/ETH con vol objetivo 22% (largo cuando breadth > 60% y funding agregado < p75; plano/corto cuando funding agregado > p90 y breadth cae) aprovecha el tope 2x con riesgo de cola acotado.
- **Diferencia vs `NO_REPETIR`:** No es CRIPTO_COMBO (XSMOM+CM4), ni carry por moneda, ni eventos > 2.5 sigma (F-CRIPTO-INTERDIA-EVENTO-RUIDOSO). Usa el nuevo panel completo funding_1d_panel_pre20261001.parquet como indicador agregado de apalancamiento del mercado.
- **Regla congelada:** Cada dia (K61) sobre top-20 liquido PIT: breadth = fraccion con cierre > SMA20; f_agg = mediana transversal de funding_7d. Exposicion BTC+ETH (50/50): +1.0x si breadth >= 0.60 y f_agg < p80_250d; 0x en zona neutra; -0.5x si breadth <= 0.35 y f_agg > p70_250d (euforia rompiendo a la baja). Stop diario 3% (respetando 5% DLL de HyroTrader).
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\crypto_binance_pit_4h`; `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`
- **Costo canonico:** 10 bps (Bybit HyroTrader) y 40 bps stress + funding real BTC/ETH.
- **Placebo y puerta DESC:** Control: Buy & Hold BTC/ETH vol-matched + evaluacion directa en `python -m edgelab cuenta` con reglas HyroTrader. Puerta DESC: superar B&H en Ret/MDD y alcanzar P(cobro <= 12m) >= 0.50 en simulador HyroTrader (con ventaja al 50%).
- **Riesgo principal / auditoria:** Exposicion beta a cripto en crashes subitos; mitigado por stop duro y reduccion a 0x al caer breadth.

### 22. `ID22_CREDIT_LEAD_LAG_HYG_IEF_TO_EQUITY` — Lead-lag Credito High-Yield (HYG/IEF 10d) -> swing 5d en SPY/QQQ (cobertura ortogonal a IBS)

- **Encaje: cuenta=capital_propio; ops_mes=6; ops_rep=200; potencia_rep=0.62** (`veredicto=ENCAJA`)
- **Activos:** SPY, QQQ
- **Ventana / horizonte:** Swing 5 sesiones (IBKR ETFs + SGOV / Darwinex Zero)
- **Mecanismo economico:** Friewald, Wagner & Zechner (2014): los spreads de credito high-yield (HYG vs IEF/LQD) incorporan antes el estres de liquidez y balances corporativos que el S&P 500. Divergencias bajistas de credito preceden debilidad en acciones y viceversa.
- **Diferencia vs `NO_REPETIR`:** F-COBERTURA-COLA-IBS-DESC-NO probo IBS SOBRE bonos/credito. Aqui HYG/IEF es la variable senal de credito para operar SPY/QQQ en exceso de caja K66.
- **Regla congelada:** Calcular z_cred = z-score causal 60d del retorno 10d de log(HYG/IEF) menos retorno 10d de log(SPY/IEF) (K61). Si z_cred <= -1.5: posicion corta/defensiva en SPY/QQQ (o largo IEF) 5 sesiones; si z_cred >= +1.5: largo SPY/QQQ 5 sesiones. Medir en exceso de DTB3 (K66) + 2/5 bps.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\fabrica_primas_prop\HYG.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\LQD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\IEF.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\SPY.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\QQQ.parquet`
- **Costo canonico:** 2 bps base / 5 bps stress + exceso K66 sobre DTB3.
- **Placebo y puerta DESC:** Placebo: permutacion de fechas de entrada (500x). Puerta DESC: Sharpe en exceso > 0.55 y correlacion <= 0.10 con IBS_US2 / IBS_11ETF.
- **Riesgo principal / auditoria:** En la rama corta de ETFs en IBKR existe borrow fee (~30-50 bps/ano en SPY/QQQ, bajo); alternativamente ejecutar con micros MES/MNQ.

### 23. `ID23_SECTOR_XSMOM_20D_VOLADJ_WEEKLY_11ETF` — Rotacion sectorial semanal Momentum 20d/vol (skip 2d, L3/S3 dollar-neutral) en 11 ETFs

- **Encaje: cuenta=capital_propio; ops_mes=16; ops_rep=480; potencia_rep=0.75** (`veredicto=ENCAJA`)
- **Activos:** XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, EEM, EFA
- **Ventana / horizonte:** Rebalanceo semanal con banda muerta (IBKR ETFs / Darwinex Zero)
- **Mecanismo economico:** Moskowitz & Grinblatt (JF 1999): el momentum transversal de industrias a 1 mes refleja revisiones graduales de ganancias y flujos de fondos sectoriales. Al ser 100% dollar-neutral y de signo opuesto a IBS, diversifica directamente a IBS_11ETF.
- **Diferencia vs `NO_REPETIR`:** F-IBS-INTL6-M1-Y-XS-MN-NO descarto reversion 1d (IBS) entre sectores; F-FABRICA-PRIMAS-PROP-V3 probo momentum 12m sin skip ni ajuste por volatilidad. Aqui es 20d/vol20 con skip 2d y banda muerta semanal.
- **Regla congelada:** Cada viernes cierre (K61): score = retorno_20d(t-22..t-2) / vol_20d(t-22..t-2) sobre los 11 ETFs. Largo top-3, corto bottom-3 con banda muerta (mantener si sigue en top-4 / bottom-4), pesos iguales vol-adjusted, 100% dollar-neutral. Costos 2/5 bps + borrow 50 bps/ano en pata corta.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLB.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLE.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLF.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLI.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLK.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLP.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLU.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLV.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLY.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\EEM.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\EFA.parquet`
- **Costo canonico:** 2 bps base / 5 bps stress + 50 bps/ano de borrow en la pata corta (K66 neutro al ser dollar-neutral).
- **Placebo y puerta DESC:** Placebo: permutacion transversal semanal (500x). Puerta DESC: Sharpe > 0.65 a 5 bps y correlacion <= 0.10 con IBS_11ETF.
- **Riesgo principal / auditoria:** Reversiones bruscas de rotacion sectorial (ej. nov-2020 vacuna); mitigado por skip 2d y ajuste por volatilidad 20d.

### 24. `ID24_SKEW_VIX_DEFENSIVE_VS_CYCLICAL_SPREAD` — Spread defensivo vs ciclico (XLP+XLU+IEF vs XLY+XLI+HYG) activado por SKEW > 140 y VIX/VIX3M > 0.98

- **Encaje: cuenta=capital_propio; ops_mes=5; ops_rep=160; potencia_rep=0.58** (`veredicto=ENCAJA`)
- **Activos:** XLP, XLU, IEF, XLY, XLI, HYG
- **Ventana / horizonte:** Swing 5 sesiones (IBKR ETFs / Darwinex Zero)
- **Mecanismo economico:** Cuando la proteccion de cola izquierda esta cara (SKEW > 140) y la estructura temporal VIX se aplana/invierte (VIX/VIX3M > 0.98), el capital institucional rota desde ciclicos y credito basura hacia defensivos y Tesoros sin necesidad de acertar el timing de un crash.
- **Diferencia vs `NO_REPETIR`:** Usa la combinacion nueva SKEW + ratio_vix_3m (recien descargada en cboe_vol_surface) sobre un spread neutral de sectores/bonos, nunca probado en EdgeLab.
- **Regla congelada:** Con CBOE K61: si SKEW[t-1] > 140 AND ratio_vix_3m[t-1] > 0.98 -> largo equiponderado (XLP, XLU, IEF) y corto equiponderado (XLY, XLI, HYG) durante 5 sesiones (sin solape). Evaluar tambien regimen opuesto (SKEW < 120 y ratio_vix_3m < 0.88 -> ciclicos vs defensivos) como segunda rama con BH.
- **Datos locales verificados:** `E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLP.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLU.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\IEF.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLY.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\XLI.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\HYG.parquet`
- **Costo canonico:** 2 bps base / 5 bps stress + borrow 50 bps/ano en shorts.
- **Placebo y puerta DESC:** Placebo: mantener el spread defensivo/ciclico en fechas aleatorias del mismo ano (500x). Puerta DESC: exceso positivo sobre placebo, Sharpe > 0.55 y cobertura positiva en meses negativos del Nucleo 3P.
- **Riesgo principal / auditoria:** Frecuencia irregular segun regimen de SKEW; la rama simetrica asegura >= 5 ops/mes estables.

### 25. `ID25_YIELD_CURVE_SLOPE_TREND_SHY_TLT_WEEKLY` — Tendencia semanal de pendiente de curva de rendimientos (TLT vs SHY/IEI vol-neutral)

- **Encaje: cuenta=capital_propio; ops_mes=4.3; ops_rep=150; potencia_rep=0.6** (`veredicto=ENCAJA`)
- **Activos:** TLT, IEF, IEI, SHY
- **Ventana / horizonte:** Rebalanceo semanal (IBKR ETFs / Darwinex Zero)
- **Mecanismo economico:** Brooks & Moskowitz (2017): los ciclos de politica monetaria de la Fed generan fuerte persistencia direccional (autocorrelacion a 20-40d) en la pendiente de la curva (steepening vs flattening). Operar la tendencia del spread vol-neutral TLT vs SHY/IEI tiene beta ~0 con acciones y cripto.
- **Diferencia vs `NO_REPETIR`:** F-FABRICA-PRIMAS-PROP-V3 probo un steepener estatico sin timing de regimen; F-FLUJOS-PRIMAS-MULTIDIA-DESC-NO probo TSMOM 252-21 mensual. Aqui es tendencia de corto/mediano plazo (20d-40d) sobre el spread neutralizado en duracion.
- **Regla congelada:** Construir retorno diario del spread vol-neutral s_t = r_TLT / vol20_TLT - r_IEI / vol20_IEI (K61). Cada viernes: posicion = signo(media_movil_20d(s_t) con banda muerta |z_20d| >= 0.50 para evitar whipsaws en curva plana). Costos 2/5 bps + exceso K66.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\fabrica_primas_prop\TLT.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\IEF.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\IEI.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\SHY.parquet`
- **Costo canonico:** 2 bps base / 5 bps stress (y equivalente futuros ZB vs ZN/ZF en Darwinex Zero Futures).
- **Placebo y puerta DESC:** Placebo: steepener estatico siempre largo + permutacion en bloques de 1 mes (500x). Puerta DESC: superar al steepener estatico, Sharpe > 0.60 y correlacion ~0 con Nucleo 3P.
- **Riesgo principal / auditoria:** Apalancamiento nocional necesario en la pata corta (SHY/IEI) para igualar la volatilidad de TLT; usar IEI (3-7y) o IEF (7-10y) en vez de SHY si el margen limita.
