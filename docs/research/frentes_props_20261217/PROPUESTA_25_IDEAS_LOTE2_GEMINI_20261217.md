# Propuesta Lote 2: 25 ideas adicionales ejecutables para EdgeLab (ID26–ID50, 2026-12-17)

Estado: PROPUESTA_VALIDADA_ENCAJE (0 pruebas gastadas; complementa sin solapamiento al Lote 1 `PROPUESTA_25_IDEAS_GEMINI_20261217.md`).
Depuradas contra **147 `NO_REPETIR`**, **19 `SIN_FACTOR`** (`docs/research/FACTORES.jsonl`), `config/necesidades.json`, `edgelab/research/encaje.py` y `python -m edgelab movimiento`.

Archivo estructurado para automatizacion/CLI: `PROPUESTA_25_IDEAS_LOTE2_GEMINI_20261217.json`.

## Resumen ejecutivo (Lote 2: ID26–ID50)

- **25 / 25 ideas verificadas programaticamente con `edgelab.research.encaje.evaluar(...) -> ENCAJA`**.
- **100 % de los paths de datos locales verificados en disco hoy**.
- **Distribucion por carril (`config/necesidades.json`):**
  - `intradia_prop` (`LucidFlex`, `Tradeify Select Flex`, plano < 16:40 NY, `bruto_sd` medido <= 0.36 sd): **7 ideas** (`ID26`–`ID32`).
  - `swing_prop` (`Darwinex Zero`, `FTMO Swing`, `The5ers`, 2–10 sesiones): **8 ideas** (`ID33`–`ID40`).
  - `cripto_prop` (`HyroTrader` Bybit API / `Lighter` post-only, `>= 7d` / banda muerta): **6 ideas** (`ID41`–`ID46`).
  - `capital_propio` / hibrido `swing_prop` (`IBKR ETFs/micros + SGOV`, `Darwinex Zero`, ortogonal al Nucleo 3P): **4 ideas** (`ID47`–`ID50`).

## Tabla maestra (ID26–ID50)

| # | ID | Carril | Activos | Ops/mes | Ops REP | `bruto_sd` | Linea `Encaje:` |
|---:|---|---|---|---:|---:|---:|---|
| 26 | `ID26_CROSS_INDEX_DISPERSION_SINGLE_LEG_RTH` | `intradia_prop` | NQ, RTY, ES, YM | 12 | 360 | 0.06 | `Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=360; potencia_rep=0.7; bruto_sd=0.06` |
| 27 | `ID27_CL_NYMEX_PIT_OPEN_TREND_REASSERTION` | `intradia_prop` | CL | 7.5 | 240 | 0.07 | `Encaje: cuenta=intradia_prop; ops_mes=7.5; ops_rep=240; potencia_rep=0.62; bruto_sd=0.07` |
| 28 | `ID28_TREASURY_POST_1300_CONCESSION_UNWIND_ZN_ZB` | `intradia_prop` | ZN, ZB | 8 | 260 | 0.36 | `Encaje: cuenta=intradia_prop; ops_mes=8; ops_rep=260; potencia_rep=0.6; bruto_sd=0.36` |
| 29 | `ID29_EUR_EUROPE_SHOCK_TO_COMMODITIES_US_INTRADAY` | `intradia_prop` | GC, SI, HG, CL | 14 | 420 | 0.19 | `Encaje: cuenta=intradia_prop; ops_mes=14; ops_rep=420; potencia_rep=0.72; bruto_sd=0.19` |
| 30 | `ID30_GLOBEX_SQUEEZE_CONDITIONAL_RTH_BREAKOUT` | `intradia_prop` | ES, NQ, RTY | 10 | 300 | 0.06 | `Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=300; potencia_rep=0.68; bruto_sd=0.06` |
| 31 | `ID31_MONDAY_WEEKEND_HEDGE_UNWIND_RTH_INDICES` | `intradia_prop` | ES, NQ, YM, RTY | 6 | 190 | 0.06 | `Encaje: cuenta=intradia_prop; ops_mes=6; ops_rep=190; potencia_rep=0.6; bruto_sd=0.06` |
| 32 | `ID32_FX_LONDON_OPEN_ASIA_FADE_6E_6B` | `intradia_prop` | 6E, 6B | 10 | 320 | 0.16 | `Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=320; potencia_rep=0.66; bruto_sd=0.16` |
| 33 | `ID33_VIX_3DAY_SPIKE_EXHAUSTION_SWING` | `swing_prop` | ES, NQ, YM, RTY | 4.5 | 150 | — | `Encaje: cuenta=swing_prop; ops_mes=4.5; ops_rep=150; potencia_rep=0.6` |
| 34 | `ID34_BOND_SHOCK_LEAD_LAG_PRECIOUS_METALS` | `swing_prop` | GC, SI | 6 | 200 | — | `Encaje: cuenta=swing_prop; ops_mes=6; ops_rep=200; potencia_rep=0.62` |
| 35 | `ID35_FX_G10_VOL_EXPANSION_CHANNEL_SWING` | `swing_prop` | 7 activos | 10 | 320 | — | `Encaje: cuenta=swing_prop; ops_mes=10; ops_rep=320; potencia_rep=0.66` |
| 36 | `ID36_INTL6_INDICES_XSMOM_WEEKLY_BETA_NEUTRAL` | `swing_prop` | 6 activos | 16 | 480 | — | `Encaje: cuenta=swing_prop; ops_mes=16; ops_rep=480; potencia_rep=0.72` |
| 37 | `ID37_COMMODITIES_SHORT_HORIZON_TSMOM_15D_5FUT` | `swing_prop` | 5 activos | 10 | 320 | — | `Encaje: cuenta=swing_prop; ops_mes=10; ops_rep=320; potencia_rep=0.68` |
| 38 | `ID38_SKEW_COLLAPSE_VANNA_REBOUND_SWING` | `swing_prop` | ES, NQ, YM, RTY | 5 | 165 | — | `Encaje: cuenta=swing_prop; ops_mes=5; ops_rep=165; potencia_rep=0.6` |
| 39 | `ID39_STOCK_BOND_CORR_REGIME_ADAPTIVE_ZN_ZB` | `swing_prop` | ZN, ZB | 7.5 | 240 | — | `Encaje: cuenta=swing_prop; ops_mes=7.5; ops_rep=240; potencia_rep=0.64` |
| 40 | `ID40_DIX_GEX_JOINT_STATE_SWING_5D` | `swing_prop` | ES, NQ, YM, RTY | 8 | 250 | — | `Encaje: cuenta=swing_prop; ops_mes=8; ops_rep=250; potencia_rep=0.65` |
| 41 | `ID41_CRIPTO_MEDIUM_TERM_REVERSAL_28D_SKIP7_XS_DB` | `cripto_prop` | Top-50 liquido causal sobre 221 perpetuos USDT PIT | 18 | 220 | — | `Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.64` |
| 42 | `ID42_CRIPTO_LOW_DOWNSIDE_BETA_BTC_XS_7D_DB` | `cripto_prop` | Top-50 liquido causal sobre 221 perpetuos USDT PIT | 18 | 220 | — | `Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.64` |
| 43 | `ID43_CRIPTO_WEEKLY_PATH_EFFICIENCY_4H_XS_DB` | `cripto_prop` | Top-50 liquido causal sobre 221 perpetuos USDT PIT | 18 | 220 | — | `Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.65` |
| 44 | `ID44_CRIPTO_FUNDING_DISPERSION_HYRO_SWITCH` | `cripto_prop` | BTCUSDT, ETHUSDT, Top-30 perpetuos USDT PIT | 8 | 120 | — | `Encaje: cuenta=cripto_prop; ops_mes=8; ops_rep=120; potencia_rep=0.58` |
| 45 | `ID45_CRIPTO_LOTTERY_MAX_4H_EFFECT_XS_14D_DB` | `cripto_prop` | Top-50 liquido causal sobre 221 perpetuos USDT PIT | 18 | 220 | — | `Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.66` |
| 46 | `ID46_CRIPTO_OFI_FROG_IN_THE_PAN_14D_XS_DB` | `cripto_prop` | Top-50 liquido causal sobre 226 perpetuos USDT PIT (ofi_1d) | 18 | 220 | — | `Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.65` |
| 47 | `ID47_GLOBAL_EQUITY_REGIONAL_ROTATION_EEM_EFA_SPY` | `capital_propio` | EEM, EFA, SPY, QQQ | 6 | 190 | — | `Encaje: cuenta=capital_propio; ops_mes=6; ops_rep=190; potencia_rep=0.62` |
| 48 | `ID48_FAST_3REGIME_MACRO_ROTATION_40D_ETF` | `capital_propio` | 6 activos | 4.3 | 150 | — | `Encaje: cuenta=capital_propio; ops_mes=4.3; ops_rep=150; potencia_rep=0.6` |
| 49 | `ID49_CREDIT_QUALITY_SPREAD_TREND_HYG_LQD` | `capital_propio` | HYG, LQD, IEF | 4.3 | 150 | — | `Encaje: cuenta=capital_propio; ops_mes=4.3; ops_rep=150; potencia_rep=0.58` |
| 50 | `ID50_LONG_VOL_SLOPE_RISK_PARITY_TILT_4ETF` | `capital_propio` | SPY, IEF, GLD, DBC | 4.3 | 150 | — | `Encaje: cuenta=capital_propio; ops_mes=4.3; ops_rep=150; potencia_rep=0.6` |

---

## Fichas completas (ID26–ID50)

### 26. `ID26_CROSS_INDEX_DISPERSION_SINGLE_LEG_RTH` — Dispersion intradia NQ vs RTY a las 10:30 NY operando solo la pata rezagada (10:30-15:55 NY)

- **Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=360; potencia_rep=0.7; bruto_sd=0.06** (`veredicto=ENCAJA`)
- **Activos:** NQ, RTY, ES, YM
- **Ventana / horizonte:** 10:30-15:55 NY (una sola pata por senal, cero doble friccion)
- **Mecanismo economico:** Cuando a las 10:30 NY se abre una brecha extrema entre crecimiento (NQ) y small-caps/ciclicos (RTY/YM), el rebalanceo institucional de fondos multi-indice (ETFs/futuros) genera arrastre direccional durante el resto de RTH. Operar solo la pata rezagada (en lugar de un par L/S) evita pagar doble friccion intradia.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-VALOR-RELATIVO-INTRADIA solo probo pares L/S de 2 patas en SI:GC, 6E:6B y ZN:ZB. F-DIA-TENDENCIA-CLASES-NUEVAS-NULAS uso amplitud solo para predecir dias de tendencia incondicionales.
- **Regla congelada:** A las 10:30 NY calcular retornos desde 09:30 normalizados por ATR20 previo: z_NQ y z_RTY. Si |z_NQ - z_RTY| >= 0.80: entrar a las 10:35 NY en el rezagado a favor del lider (convergencia por arrastre; evaluar tambien el signo contrario solo como diagnostico en DESC). Stop 1.5 ATR20, salida 15:55 NY. K68: excluir empalmes.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' (NQ 0.57 pb, RTY 1.63 pb; 0.03-0.06 sd).
- **Placebo y puerta DESC:** Placebo: permutar fechas de la brecha z_NQ - z_RTY (500x) y comparar contra seguir el propio retorno de RTY sin NQ. Puerta DESC: bruto 2022-2026 >= 2x costo, p_mensual < 0.05 y correlacion < 0.25 con IBS_US2.
- **Riesgo principal / auditoria:** Dias de rotacion sectorial sostenida (ej. tasas subiendo fuerte) donde NQ y RTY divergen toda la tarde; mitigado por stop 1.5 ATR.

### 27. `ID27_CL_NYMEX_PIT_OPEN_TREND_REASSERTION` — Reafirmacion de tendencia semanal en apertura NYMEX de Petroleo (CL, 09:05-14:30 NY)

- **Encaje: cuenta=intradia_prop; ops_mes=7.5; ops_rep=240; potencia_rep=0.62; bruto_sd=0.07** (`veredicto=ENCAJA`)
- **Activos:** CL
- **Ventana / horizonte:** 09:05-14:30 NY (horario liquido NYMEX, plano antes de 16:40)
- **Mecanismo economico:** En crudo WTI (CL), el flujo financiero nocturno Asia/Europa (18:00-08:55 NY) suele generar retrocesos contra la tendencia fisica dominante de 5 dias; al abrir el flujo comercial US en NYMEX (09:00 NY), productores/refinerias reafirman la tendencia.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** Distinto de ID03 (miercoles post-EIA) y de ID05 (compresion asiatica + ruptura Londres). CL recien hoy tiene spread real medido (1.46 ticks RTH, 4.27 pb).
- **Regla congelada:** Sobre CL back-adjusted K68 (excluir dias de empalme): tendencia semanal s5 = signo(ret_5d_previo) con |ret_5d| >= 1.0 ATR20. Si el tramo Globex (18:00-09:00 NY) retrocede en contra de s5 al menos 0.35 ATR20: entrar 09:05 NY en direccion s5, stop 1.5 ATR20, salida 14:30 NY (cierre pit NYMEX).
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\CL_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos('CL', 'base') = 3.862 ticks (4.27 pb, 0.07 sd) y 'adverso'.
- **Placebo y puerta DESC:** Placebo: misma condicion Globex sin filtro de tendencia 5d y signo aleatorio (500x). Puerta DESC: bruto 2022-2026 >= 2x costo, Sharpe mensual > 0.60 y correlacion ~0 con equity.
- **Riesgo principal / auditoria:** Choque con informe EIA los miercoles 10:30 NY; medir con y sin exclusion de miercoles en DESC.

### 28. `ID28_TREASURY_POST_1300_CONCESSION_UNWIND_ZN_ZB` — Alivio vespertino en Bonos (ZN, ZB, 13:05-15:55 NY) tras venta matutina de concesion (08:30-13:00)

- **Encaje: cuenta=intradia_prop; ops_mes=8; ops_rep=260; potencia_rep=0.6; bruto_sd=0.36** (`veredicto=ENCAJA`)
- **Activos:** ZN, ZB
- **Ventana / horizonte:** 13:05-15:55 NY
- **Mecanismo economico:** Tanto las subastas del Tesoro como los rate-locks de emisiones corporativas concentran ventas de cobertura en futuros de bonos antes de las 13:00 ET (cierre de libros institucional); al pasar las 13:00 ET, el retiro de la oferta forzada permite rebote parcial.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-SUBASTA-TESORO-24H midio ventanas de 24h solo en dias de subasta; ID04 mide continuacion tras shock 08:30. Aqui se aisla el tramo vespertino 13:05-15:55 en dias de venta matutina gradual (sin shock macro 08:30 extremo).
- **Regla congelada:** En ZN y ZB (sin empalme K68): si retorno 08:30-13:00 <= -0.50 ATR20 AND |ret(08:25-08:45)| < 0.35 ATR20 (excluir dato macro 08:30): comprar a las 13:05 NY, stop 1.0 ATR20, salida 15:55 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ZN_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ZB_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): ZN 4.75 pb (0.36 sd), ZB 9.39 pb (0.29 sd), spreads reales medidos 1.00 t.
- **Placebo y puerta DESC:** Placebo: misma regla tras suba matutina >= +0.50 ATR20 (comprobar asimetria de concesion) y permutacion de fechas. Puerta DESC: bruto 2022-2026 >= 2x costo y positivo tanto en ZN como en ZB.
- **Riesgo principal / auditoria:** Ventana de 3 horas tiene menor recorrido que dia completo; verificar en DESC que el bruto supera 2x costo en 2022-2026.

### 29. `ID29_EUR_EUROPE_SHOCK_TO_COMMODITIES_US_INTRADAY` — Transmision intradia del dolar europeo (6E 03:00-08:30) hacia metales y crudo (GC, SI, HG, CL 08:35-14:30)

- **Encaje: cuenta=intradia_prop; ops_mes=14; ops_rep=420; potencia_rep=0.72; bruto_sd=0.19** (`veredicto=ENCAJA`)
- **Activos:** GC, SI, HG, CL
- **Ventana / horizonte:** 08:35-14:30 NY
- **Mecanismo economico:** Las materias primas cotizan en USD. Un shock direccional del euro/dolar durante la sesion europea (03:00-08:30 NY) revaloriza mecanicamente la paridad de metales y energia, y los fondos macro US completan el ajuste entre 08:35 y 14:30 NY.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-ORO-INTRADIA-NO-PAGA-COSTO solo miro señales del propio GC; aqui la senal proviene de otra clase de activo (6E) sobre 4 commodities con costos reales recien medidos.
- **Regla congelada:** Medir r_6E = (c_0830 - c_0300) / ATR20_6E_previo. Si |r_6E| >= 0.65: entrar a las 08:35 NY en GC, SI, HG y CL a favor de signo(r_6E) (euro sube = dolar debil = largo commodities), stop 1.5 ATR20, salida 14:30 NY. K68: excluir empalmes.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\6E_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\GC_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\SI_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\HG_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\CL_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): GC 1.57 pb, HG 3.27 pb, SI 3.75 pb, CL 4.27 pb (0.07-0.19 sd).
- **Placebo y puerta DESC:** Placebo: permutar fechas de r_6E (500x) y comparar contra usar el propio retorno 03:00-08:30 de cada commodity. Puerta DESC: positivo en >= 3/4 commodities, bruto 2022-2026 >= 2x costo y p_mensual < 0.05.
- **Riesgo principal / auditoria:** Parte del ajuste puede ocurrir ya entre 03:00 y 08:30 en el propio metal; medir exceso tras filtrar commodities que ya movieron > 0.8 ATR.

### 30. `ID30_GLOBEX_SQUEEZE_CONDITIONAL_RTH_BREAKOUT` — Ruptura RTH (10:00-15:55 NY) en ES, NQ, RTY solo tras compresion nocturna Globex (< 0.30 ATR20)

- **Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=300; potencia_rep=0.68; bruto_sd=0.06** (`veredicto=ENCAJA`)
- **Activos:** ES, NQ, RTY
- **Ventana / horizonte:** 10:00-15:55 NY
- **Mecanismo economico:** Las rupturas matutinas incondicionales fallan cuando la noche ya agoto el presupuesto diario de volatilidad. Cuando el rango Globex (18:00-09:25) queda comprimido (< 0.30 ATR20), el flujo RTH dispone de recorrido completo para expandir.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-ORB30-RR1-Y-EUROPA-REFUTADOS operaba todos los dias con objetivo rigido 1:1. F-ASIA-NQ-NOCHE-MOVIDA probo lo opuesto (rango nocturno ALTO en ASIA-NQ). Aqui es compresion nocturna + salida al cierre 15:55.
- **Regla congelada:** Si rango_Globex(18:00-09:25) / ATR20_previo < 0.30: marcar max/min de 09:30-10:00 NY. Si entre 10:00 y 11:30 NY un cierre M5 rompe ese max/min, entrar a favor, stop en el borde opuesto (tope 1.25 ATR20), salida 15:55 NY. K68.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' (0.03-0.06 sd).
- **Placebo y puerta DESC:** Placebo: misma ruptura en dias con rango Globex > 0.60 ATR20 (confirmar que la compresion aporta el diferencial). Puerta DESC: superar al control no-comprimido, p_mensual < 0.05 y positivo en >= 2/3 indices.
- **Riesgo principal / auditoria:** En dias de espera pre-FOMC la noche tambien esta comprimida y la ruptura falsa ocurre antes de las 14:00; excluir is_fomc_day.

### 31. `ID31_MONDAY_WEEKEND_HEDGE_UNWIND_RTH_INDICES` — Desarme de coberturas de fin de semana los lunes RTH (09:35-15:55) tras viernes debil sin panico

- **Encaje: cuenta=intradia_prop; ops_mes=6; ops_rep=190; potencia_rep=0.6; bruto_sd=0.06** (`veredicto=ENCAJA`)
- **Activos:** ES, NQ, YM, RTY
- **Ventana / horizonte:** Lunes 09:35-15:55 NY
- **Mecanismo economico:** Cuando el viernes cierra debil, gestores y mesas compran proteccion contra riesgo de titulares de fin de semana. Si el lunes abre estable (sin shock geopolitico ni backwardation extrema), el desarme de coberturas apoya el precio durante RTH.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-REELS-20261116-NO probo venta el lunes por revisit de minimo del viernes; Turnaround Tuesday opera martes. Aqui es compra condicional el lunes RTH condicionada a estabilidad Globex y ratio_9d_vix < 1.05.
- **Regla congelada:** Solo lunes habiles (K68 sin empalme): viernes previo negativo (ret_viernes <= -0.40 ATR20), apertura lunes estable (ret_globex_lunes > -0.40 ATR20) y ratio_9d_vix (K61) < 1.05. Comprar 09:35 NY, stop 1.5 ATR20, salida 15:55 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`; `E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' (0.03-0.06 sd).
- **Placebo y puerta DESC:** Placebo: aplicar la misma regla martes-viernes tras dia previo <= -0.40 ATR20 (aislar efecto especifico de fin de semana). Puerta DESC: exceso positivo lunes vs otros dias y correlacion < 0.30 con IBS_US2.
- **Riesgo principal / auditoria:** Solapamiento parcial con IBS cuando viernes cierra con IBS <= 0.20; medir especificamente el subconjunto con IBS > 0.20.

### 32. `ID32_FX_LONDON_OPEN_ASIA_FADE_6E_6B` — Reversion en apertura de Londres (03:05-09:30 NY) tras extension asiatica en 6E y 6B

- **Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=320; potencia_rep=0.66; bruto_sd=0.16** (`veredicto=ENCAJA`)
- **Activos:** 6E, 6B
- **Ventana / horizonte:** 03:05-09:30 NY (dentro de sesion CME, plano antes de 16:40)
- **Mecanismo economico:** Euro y libra tienen profundidad reducida durante la sesion asiatica (18:00-03:00 NY); las extensiones sin noticias europeas generan desequilibrios transitorios que los bancos de Londres absorben y revierten entre 03:05 y 09:30 NY.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-ORB30-RR1-Y-EUROPA-REFUTADOS probo RUPTURA de la sesion europea en M15; F-DERIVA-APERTURA-EUROPEA-APAGADA fue indices US. Aqui es REVERSION en FX europeo (6E, 6B) con bruto necesario de apenas 0.11-0.16 sd.
- **Regla congelada:** En 6E y 6B (sin empalme K68): medir r_asia = (c_0300 - o_1800) / ATR20_previo. Si |r_asia| >= 0.50: entrar 03:05 NY en direccion -signo(r_asia), stop 1.25 ATR20, salida 09:30 NY (antes del cruce NY).
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\6E_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\6B_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): 6E 1.83 pb (0.11 sd), 6B 2.92 pb (0.16 sd).
- **Placebo y puerta DESC:** Placebo: signo invertido (continuacion) y ventana desplazada. Puerta DESC: positivo en 6E y 6B, bruto 2022-2026 >= 2x costo y correlacion ~0 con indices US.
- **Riesgo principal / auditoria:** Noticias de Asia/BoJ que arrastran al dolar globalmente y siguen en Londres; el stop 1.25 ATR limita la cola.

### 33. `ID33_VIX_3DAY_SPIKE_EXHAUSTION_SWING` — Agotamiento tras 3 dias consecutivos de expansion de VIX (> +20% en 3d) -> largo 4 indices 5d

- **Encaje: cuenta=swing_prop; ops_mes=4.5; ops_rep=150; potencia_rep=0.6** (`veredicto=ENCAJA`)
- **Activos:** ES, NQ, YM, RTY
- **Ventana / horizonte:** Swing 5 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** Tres sesiones seguidas de suba violenta del VIX (> +20% acumulado) indican capitulacion de volatilidad y compras de proteccion forzadas por riesgo; la reversion media del VIX en la semana siguiente impulsa rebotes en los 4 futuros de indices.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** Senal 100% basada en dinamica de 3 dias del VIX (opciones), distinta de IBS (OHLC del indice) y de ID08 (cruce bajista de ratio_9d_vix).
- **Regla congelada:** Con CBOE K61: VIX[t-1] > VIX[t-2] > VIX[t-3] AND VIX[t-1] / VIX[t-4] >= 1.20. Comprar ES, NQ, YM, RTY por 5 sesiones (sin solape por activo), stop 2.5 ATR20. K68: roll ajustado.
- **Datos locales verificados:** `E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') en futuros (Darwinex Zero Futures).
- **Placebo y puerta DESC:** Control de exposicion: comparar contra ventanas de 5d del mismo ano y medir Jaccard con IBS_US2. Puerta DESC: exceso positivo y Jaccard < 0.35 con IBS_US2.
- **Riesgo principal / auditoria:** En inicios de crash prolongado (ej. mar-2020) puede disparar temprano; evaluar con stop 2.5 ATR y filtro de no-reentrada 5d.

### 34. `ID34_BOND_SHOCK_LEAD_LAG_PRECIOUS_METALS` — Lead-lag de tasas largas (ZN impulso 5d) hacia Oro (GC) y Plata (SI) en swing 5 sesiones

- **Encaje: cuenta=swing_prop; ops_mes=6; ops_rep=200; potencia_rep=0.62** (`veredicto=ENCAJA`)
- **Activos:** GC, SI
- **Ventana / horizonte:** Swing 5 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** El costo de oportunidad del oro y la plata depende directamente de las tasas largas reales; cuando los bonos del Tesoro (ZN) sufren un quiebre fuerte de 5 dias (caida o suba de tasas), el ajuste en metales preciosos continua durante la semana siguiente.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-DONCH-GC-HOLDOUT-NO y F-FTQ-VIX-GC-HOLDOUT-NO usaron Donchian y VIX sobre GC. Aqui la senal viene del mercado de bonos (ZN) sobre GC y SI (ambos con spread real medido).
- **Regla congelada:** Sobre series back-adjusted K68: z_ZN = retorno_5d(ZN) / vol_20d_5d(ZN) (K61). Si z_ZN >= +1.50 (bonos suben / tasas caen): largo GC y SI 5 sesiones. Si z_ZN <= -1.50: corto GC y SI 5 sesiones. Stop 2.0 ATR20.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ZN_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\GC_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\SI_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): GC 1.57 pb, SI 3.75 pb.
- **Placebo y puerta DESC:** Placebo: permutar fechas de z_ZN (500x) y comparar contra momentum propio 5d de GC/SI. Puerta DESC: superar al momentum propio de metales, p_mensual < 0.05 y positivo en GC y SI.
- **Riesgo principal / auditoria:** En 2024-2026 el oro subio incluso con tasas altas por compras de bancos centrales; verificar subperiodo 2022-2026 por separado.

### 35. `ID35_FX_G10_VOL_EXPANSION_CHANNEL_SWING` — Ruptura de canal 15d filtrada por expansion de volatilidad (vol5 > 1.2*vol20) en 7 FX G10

- **Encaje: cuenta=swing_prop; ops_mes=10; ops_rep=320; potencia_rep=0.66** (`veredicto=ENCAJA`)
- **Activos:** EURUSD, GBPUSD, AUDUSD, CADUSD, CHFUSD, JPYUSD, NZDUSD
- **Ventana / horizonte:** Swing 5-10 sesiones (Darwinex Zero / The5ers)
- **Mecanismo economico:** Las divisas G10 pasan gran parte del tiempo en rangos ruidosos, pero cuando un quiebre de 15 dias coincide con expansion genuina de volatilidad (vol5 > 1.2*vol20) refleja un cambio de narrativa de banco central que persiste 1-2 semanas.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-FX-STOP-USDJPY-DESC fue ruptura STOP intradia en USDJPY; F-LIT-MACRO-CFD fue TSMOM semanal sin fin de semana; ID14 es XSMOM cross-sectional. Aqui es ruptura temporal condicionada a expansion de volatilidad en 7 pares.
- **Regla congelada:** Sobre diarios FX G10 (K61): si cierre t rompe max/min de 15d AND vol_5d > 1.20 * vol_20d -> entrar a favor en cierre/apertura siguiente, stop 2.0 ATR20, salida por tiempo a 8 sesiones o cruce SMA10. Costo: 3 pb (6 pb stress).
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\fabrica_primas_prop\EURUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\GBPUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\AUDUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\CADUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\CHFUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\JPYUSD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\NZDUSD.parquet`
- **Costo canonico:** 3 pb base / 6 pb stress por viaje redondo.
- **Placebo y puerta DESC:** Placebo: rupturas 15d SIN expansion de volatilidad (vol5 < 0.9*vol20) y permutacion de signos. Puerta DESC: Sharpe > 0.60 a 6 pb, positivo en >= 5/7 pares y baja correlacion con ID14.
- **Riesgo principal / auditoria:** Exposicion simultanea al USD si varios pares rompen a la vez; limitar exposicion neta USD a maximo 3 pares.

### 36. `ID36_INTL6_INDICES_XSMOM_WEEKLY_BETA_NEUTRAL` — Momentum transversal semanal (20d/vol, L2/S2 beta-neutral) en 6 indices internacionales Dukascopy

- **Encaje: cuenta=swing_prop; ops_mes=16; ops_rep=480; potencia_rep=0.72** (`veredicto=ENCAJA`)
- **Activos:** DEUIDXEUR, FRAIDXEUR, GBRIDXGBP, JPNIDXJPY, AUSIDXAUD, HKGIDXHKD
- **Ventana / horizonte:** Rebalanceo semanal con banda muerta (M1 Dukascopy bid/ask reales; Darwinex Zero / The5ers)
- **Mecanismo economico:** La rotacion de capital institucional entre regiones (Europa vs Japon vs Australia vs Hong Kong) persiste a escalas de 1 mes por diferenciales de politica monetaria, divisa y ciclo industrial. Al ser L2/S2 neutraliza beta global y reduce swap neto.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-TEMPORADA-INTL4 es estacionalidad long-only; F-IBS-INTL6 fue reversion 1d; ID13 es spillover tras shock ES. Aqui es L/S semanal puro entre las 6 plazas internacionales con spread real bid/ask.
- **Regla congelada:** Cada viernes (K61, fecha local < 2026-10-01): score = ret_20d(skip 2d) / vol_20d sobre los 6 indices M1 Dukascopy. Largo top-2, corto bottom-2 ponderado por 1/vol20, banda muerta (mantener si sigue en top-3 / bottom-3). Spread real ask-bid + swap neto.
- **Datos locales verificados:** `E:\dukascopy_parquet_dev\DEUIDXEUR\DEUIDXEUR_m1.parquet`; `E:\dukascopy_parquet_dev\FRAIDXEUR\FRAIDXEUR_m1.parquet`; `E:\dukascopy_parquet_dev\GBRIDXGBP\GBRIDXGBP_m1.parquet`; `E:\dukascopy_parquet_dev\JPNIDXJPY\JPNIDXJPY_m1.parquet`; `E:\dukascopy_parquet_dev\AUSIDXAUD\AUSIDXAUD_m1.parquet`; `E:\dukascopy_parquet_dev\HKGIDXHKD\HKGIDXHKD_m1.parquet`
- **Costo canonico:** Spread real bid/ask en cierre liquido local + 1 tick slippage + diferencial de swap L/S.
- **Placebo y puerta DESC:** Placebo: permutacion transversal semanal entre los 6 indices (500x). Puerta DESC: Sharpe > 0.65 tras spread real, correlacion < 0.15 con TEMPORADA_INTL4 e IBS_US2.
- **Riesgo principal / auditoria:** DEUIDXEUR y FRAIDXEUR correlacionan fuerte (~0.90), lo que puede concentrar 2 patas en Europa; probar tambien cap 1 indice por bloque Euro.

### 37. `ID37_COMMODITIES_SHORT_HORIZON_TSMOM_15D_5FUT` — Momentum tactico de corto plazo (15d, skip 1d, banda muerta) en 5 futuros fisicos (CL, NG, GC, SI, HG)

- **Encaje: cuenta=swing_prop; ops_mes=10; ops_rep=320; potencia_rep=0.68** (`veredicto=ENCAJA`)
- **Activos:** CL, NG, GC, SI, HG
- **Ventana / horizonte:** Rebalanceo semanal / swing 5-15 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** A diferencia de acciones (que revierten a 1-2 semanas), las materias primas fisicas responden a shocks de inventarios, clima y cadenas de suministro con persistencia tactica de 2-4 semanas, con costos ya medidos en los 5 futuros.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-FLUJOS-PRIMAS-MULTIDIA-DESC-NO descarto TSMOM largo (252-21 mensual). ID12 es compresion-ruptura; aqui es momentum continuo vol-escalado de 15 dias con banda muerta semanal sobre series back-adjusted K68.
- **Regla congelada:** Sobre series back-adjusted K68: cada viernes calcular z_15d = ret_15d(skip 1d) / (vol_20d * sqrt(15)) (K61). Posicion discreta por activo: +1 si z_15d >= +0.75, -1 si z_15d <= -0.75, mantener si |z_15d| >= 0.35 (banda muerta), 0 si cruza. Ponderacion inversa a vol_20d.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\CL_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NG_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\GC_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\SI_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\HG_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') en los 5 futuros (1.6-11.5 pb, todos medidos).
- **Placebo y puerta DESC:** Placebo: permutacion en bloques de 1 mes de los signos por activo (500x). Puerta DESC: Sharpe > 0.65, positivo en >= 4/5 activos y correlacion ~0 con Nucleo 3P.
- **Riesgo principal / auditoria:** Whipsaws en NG (que cuesta 11.52 pb); reportar sensibilidad con y sin NG.

### 38. `ID38_SKEW_COLLAPSE_VANNA_REBOUND_SWING` — Desarme de cobertura de cola (caida de SKEW > 10 pts en 5d desde > 135) -> largo indices 5d

- **Encaje: cuenta=swing_prop; ops_mes=5; ops_rep=165; potencia_rep=0.6** (`veredicto=ENCAJA`)
- **Activos:** ES, NQ, YM, RTY
- **Ventana / horizonte:** Swing 5 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** Cuando el indice SKEW cae bruscamente (> 10 puntos en 5 sesiones) desde niveles caros (> 135), refleja liquidacion de puts OTM y flujos positivos de vanna/charm de dealers que recompran futuros durante la semana siguiente.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** Senal 100% nueva sobre la derivada de 5 dias de SKEW (datos recien descargados en cboe_vol_surface), distinta de nivel SKEW > 140 (ID24).
- **Regla congelada:** Con CBOE K61: SKEW[t-6] >= 135 AND (SKEW[t-1] - SKEW[t-6]) <= -10.0. Comprar ES, NQ, YM, RTY por 5 sesiones (sin solape por activo), stop 2.5 ATR20. K68: roll ajustado.
- **Datos locales verificados:** `E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') en futuros.
- **Placebo y puerta DESC:** Placebo: control de exposicion de 5 sesiones del mismo ano + comparacion con suba de SKEW > +10 pts. Puerta DESC: exceso positivo sobre control de exposicion y baja correlacion con IBS_US2.
- **Riesgo principal / auditoria:** A veces SKEW cae durante un crash porque el VIX spot sube mas rapido que los puts OTM; exigir VIX[t-1] < VIX[t-6]*1.15 para separar desarme real de crash.

### 39. `ID39_STOCK_BOND_CORR_REGIME_ADAPTIVE_ZN_ZB` — Swing adaptativo en Bonos (ZN, ZB) segun signo causal de la correlacion ES-ZN (60d)

- **Encaje: cuenta=swing_prop; ops_mes=7.5; ops_rep=240; potencia_rep=0.64** (`veredicto=ENCAJA`)
- **Activos:** ZN, ZB
- **Ventana / horizonte:** Swing 5 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** La respuesta de los bonos a caidas bursatiles cambia de signo segun el regimen inflacionario: en correlacion negativa (corr60 < -0.20) opera flight-to-quality (largo bonos); en correlacion positiva (corr60 > +0.20, ej. 2022-2024) un shock bajista de equity arrastra a los bonos a la baja (corto bonos).
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-DIV-ORT-NO-REPETIR-20261213 descarto FTQ_VIX estatico (siempre largo bonos) que murio en 2022+. Aqui la direccion se adapta causalmente a la correlacion ES-ZN de los ultimos 60 dias.
- **Regla congelada:** Sobre series back-adjusted K68 (K61): calcular corr60 = corr_60d(ret_ES, ret_ZN). Cuando ret_3d(ES) <= -1.25 * vol_3d(ES): si corr60 < -0.20 -> largo ZN y ZB 5 sesiones; si corr60 > +0.20 -> corto ZN y ZB 5 sesiones; si |corr60| <= 0.20 -> plano. Stop 2.0 ATR20.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ZN_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ZB_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): ZN 4.75 pb, ZB 9.39 pb.
- **Placebo y puerta DESC:** Placebo: regla estatica siempre larga bonos (confirmar que el switch de correlacion aporta el exceso) y permutacion de fechas. Puerta DESC: positivo tanto en 2006-2021 como en 2022-2026, p_mensual < 0.05.
- **Riesgo principal / auditoria:** Transiciones bruscas de regimen de correlacion (ej. pivote inflacionario); la banda muerta |corr60| <= 0.20 reduce falsos switches.

### 40. `ID40_DIX_GEX_JOINT_STATE_SWING_5D` — Estado conjunto DIX + GEX (acumulacion + gamma positiva vs distribucion + gamma negativa) en 4 indices

- **Encaje: cuenta=swing_prop; ops_mes=8; ops_rep=250; potencia_rep=0.65** (`veredicto=ENCAJA`)
- **Activos:** ES, NQ, YM, RTY
- **Ventana / horizonte:** Swing 5 sesiones (Darwinex Zero Futures)
- **Mecanismo economico:** Unir flujo institucional oculto (DIX) con posicionamiento de gamma de dealers (GEX) separa estados de soporte estructural (DIX alto + GEX positivo = compras ocultas en entorno estabilizado) de estados de fragilidad (DIX bajo + GEX negativo = sin comprador en gamma corta).
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** Distinto de ID01 (intradia solo GEX) y de ID09 (solo DIX tras retroceso). Nunca se midio la interaccion DIX x GEX en swing 5d.
- **Regla congelada:** Percentiles rodantes causales 250d (K61): (a) si DIX >= p75 AND GEX >= p50 -> largo ES, NQ, YM, RTY 5 sesiones; (b) si DIX <= p25 AND GEX <= p25 -> corto ES, NQ, YM, RTY 5 sesiones (evaluar ambas ramas por separado en DESC). Stop 2.5 ATR20. K68.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\dix\DIX_squeezemetrics_20261212.csv`; `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') en futuros.
- **Placebo y puerta DESC:** Placebo: permutar independientemente DIX y GEX (500x) para verificar que la interaccion supera a cada variable sola. Puerta DESC: Sharpe > 0.70, positivo en la rama larga y en exceso sobre exposicion pasiva.
- **Riesgo principal / auditoria:** La rama corta en indices US lucha contra la deriva secular; exigir validacion independiente de la rama corta antes de incluirla.

### 41. `ID41_CRIPTO_MEDIUM_TERM_REVERSAL_28D_SKIP7_XS_DB` — Reversion transversal 28d-skip-7d ajustada por vol (100% dollar-neutral, banda muerta top-6/hold<=12)

- **Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.64** (`veredicto=ENCAJA`)
- **Activos:** Top-50 liquido causal sobre 221 perpetuos USDT PIT
- **Ventana / horizonte:** Rebalanceo semanal con banda muerta top-6 / hold <= 12
- **Mecanismo economico:** Las narrativas especulativas en altcoins sobrerreaccionan durante 3-4 semanas; al excluir la ultima semana (skip 7d, evitando ponerse frente a momentum fresco), ir en contra del exceso 28d-7d captura la rotacion de capital minorista.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-CRIPTO-INTERDIA-SIN-BRUTO probo racha de 3 semanas en top-20 sin skip ni dollar-neutral ni banda muerta. Signo opuesto a CRIPTO_COMBO (alta descorrelacion esperada).
- **Regla congelada:** Sobre top-50 liquido causal PIT (sin acciones tokenizadas): score = -ret(t-28..t-7) / vol_28d (K61). 100% dollar-neutral largo top-6 / corto bottom-6 con banda muerta hold <= 12. Medir con 0, 10 y 40 bps + funding real 8h.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\crypto_binance_pit_4h`; `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`
- **Costo canonico:** 0, 10 y 40 bps + funding real 8h.
- **Placebo y puerta DESC:** Placebo: permutacion transversal semanal (500x) + auditoria prefijo causal bit-a-bit. Puerta DESC: Sharpe > 0.75 a 10 bps + funding y correlacion negativa o cercana a 0 con CRIPTO_COMBO.
- **Riesgo principal / auditoria:** Tendencias fuertes de 2-3 meses en altcoins lideres; la banda muerta y el skip 7d amortiguan el riesgo de short squeeze.

### 42. `ID42_CRIPTO_LOW_DOWNSIDE_BETA_BTC_XS_7D_DB` — Factor Low Downside Beta frente a BTC (solo dias BTC < 0, 100% dollar-neutral semanal)

- **Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.64** (`veredicto=ENCAJA`)
- **Activos:** Top-50 liquido causal sobre 221 perpetuos USDT PIT
- **Ventana / horizonte:** Rebalanceo semanal con banda muerta top-6 / hold <= 12
- **Mecanismo economico:** Altcoins con baja sensibilidad a las caidas de Bitcoin (downside beta 30d bajo) reflejan soporte estructural de liquidez/tenedores fuertes, mientras altcoins de alto downside beta sufren cascadas de liquidaciones en cada correccion de BTC.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-CRIPTO-MN-14D-LVOL-DESC probo downside volatility total (no condicional a BTC). Aqui se aisla especificamente el beta asimetrico en sesiones negativas de BTC.
- **Regla congelada:** Ventana rodante causal 45d (K61): seleccionar dias con r_BTC < 0 y estimar beta_down_i = cov(r_i, r_BTC) / var(r_BTC). Largo top-6 menor beta_down, corto bottom-6 mayor beta_down, banda muerta hold <= 12, 100% dollar-neutral. Costos 0/10/40 bps + funding.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\crypto_binance_pit_4h`; `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`
- **Costo canonico:** 0, 10 y 40 bps + funding real 8h.
- **Placebo y puerta DESC:** Placebo: permutacion transversal semanal (500x) y comparacion vs beta total simetrico. Puerta DESC: Sharpe > 0.80 a 10 bps + funding y proteccion positiva en meses bajistas de BTC.
- **Riesgo principal / auditoria:** En bull runs verticales de altcoins (altseason) las de alto beta pueden superar temporalmente; medir Sharpe completo y MDD.

### 43. `ID43_CRIPTO_WEEKLY_PATH_EFFICIENCY_4H_XS_DB` — Eficiencia de trayectoria 7d sobre barras 4H (|ret_7d|/sum|ret_4h| * signo, 100% dollar-neutral)

- **Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.65** (`veredicto=ENCAJA`)
- **Activos:** Top-50 liquido causal sobre 221 perpetuos USDT PIT
- **Ventana / horizonte:** Rebalanceo semanal con banda muerta top-6 / hold <= 12
- **Mecanismo economico:** Una tendencia de 7 dias con alta eficiencia direccional (42 velas 4H avanzando limpiamente sin serrucho) distingue flujo institucional TWAP sostenido frente a movimientos ruidosos de igual retorno total causados por un unico spike.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-CRIPTO-INTRADIA-SIN-BRUTO midio eficiencia en barras 1h con tenencia 4-8h (muerta por costo taker). Aqui se lleva a horizonte 7d (42 velas 4H) con banda muerta y costos 0/10/40 bps.
- **Regla congelada:** Sobre velas 4H (K61): efficiency_7d = (close_t - close_{t-42}) / sum_{j=1..42} |close_{t-j+1} - close_{t-j}|. 100% dollar-neutral largo top-6 / corto bottom-6 con banda muerta hold <= 12 sobre top-50 PIT. Costos 0/10/40 bps + funding real.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\crypto_binance_pit_4h`; `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`
- **Costo canonico:** 0, 10 y 40 bps + funding real 8h.
- **Placebo y puerta DESC:** Placebo: permutacion transversal semanal (500x) y comparacion contra retorno bruto 7d (controlar si la eficiencia aporta sobre momentum simple). Puerta DESC: superar a retorno 7d puro en Sharpe o MDD a 10 bps.
- **Riesgo principal / auditoria:** Correlacion moderada con XSMOM; solo promover si mejora Ret/MDD o descorrelaciona respecto a CRIPTO_COMBO.

### 44. `ID44_CRIPTO_FUNDING_DISPERSION_HYRO_SWITCH` — Selector de regimen por dispersion transversal de funding (XS vs direccional BTC/ETH en HyroTrader)

- **Encaje: cuenta=cripto_prop; ops_mes=8; ops_rep=120; potencia_rep=0.58** (`veredicto=ENCAJA`)
- **Activos:** BTCUSDT, ETHUSDT, Top-30 perpetuos USDT PIT
- **Ventana / horizonte:** Rebalanceo semanal (HyroTrader Bybit API, tope 2x nocional)
- **Mecanismo economico:** Cuando la dispersion transversal de funding (std_xs de funding_7d) es alta (> p70), el mercado esta segmentado y las estrategias cross-sectional capturan alfa limpio; cuando la dispersion colapsa (< p30), el mercado se mueve por beta macro BTC/ETH.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** Usa la dispersion transversal (segundo momento del panel funding_1d_panel_pre20261001.parquet) como variable de estado, nunca probada en EdgeLab, orientada a resolver velocidad de cobro en HyroTrader.
- **Regla congelada:** Cada lunes (K61): disp_f = std_xs(funding_7d en top-30 PIT) respecto a su percentil rodante 180d. Si disp_f >= p60 -> asignar 100% del cupo 2x a pata cross-sectional (ID19/ID20); si disp_f < p40 y tendencia BTC_20d > 0 -> asignar 1.0x direccional a BTC+ETH (y 0x si BTC_20d <= 0). Evaluar en simulador `edgelab cuenta` (HyroTrader).
- **Datos locales verificados:** `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`; `E:\EdgeLab-rev1206\data\crypto_binance_pit_4h`
- **Costo canonico:** 10 bps (Bybit HyroTrader) y 40 bps stress + funding real 8h.
- **Placebo y puerta DESC:** Placebo: mezcla estatica 50/50 fija sin variable de dispersion (500x permutacion de disp_f). Puerta DESC: mejorar P(cobro <= 12m) en HyroTrader sobre la mezcla estatica y alcanzar >= 50%.
- **Riesgo principal / auditoria:** Menor numero de cambios de regimen en 5 anos de cripto; exigir mejora consistente en 2021-2023 y 2024-2026.

### 45. `ID45_CRIPTO_LOTTERY_MAX_4H_EFFECT_XS_14D_DB` — Efecto loteria MAX en velas 4H (corto en pumps extremos 14d, largo en estables, 100% dollar-neutral)

- **Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.66** (`veredicto=ENCAJA`)
- **Activos:** Top-50 liquido causal sobre 221 perpetuos USDT PIT
- **Ventana / horizonte:** Rebalanceo semanal con banda muerta top-6 / hold <= 12
- **Mecanismo economico:** Bali, Cakici & Whitelaw (JFE 2011): los activos con saltos extremos tipo loteria (MAX) atraen demanda minorista desinformada que sobrepaga el activo y sufre bajo rendimiento posterior. En cripto perpetuos los pumps verticales de 4H son frecuentes y medibles.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-CRIPTO-MN-ORTOGONAL-DESC-NO probo skewness negativa (tercer momento simetrico); aqui se usa especificamente la media de las 3 mayores velas 4H positivas de los ultimos 14 dias (MAX3_4H), ortogonal a CRIPTO_COMBO.
- **Regla congelada:** Sobre velas 4H de los ultimos 14 dias (84 velas, K61): MAX3 = promedio de los 3 mayores retornos 4H positivos / vol_14d. 100% dollar-neutral: corto top-6 mayor MAX3 (loteria), largo bottom-6 menor MAX3, banda muerta hold <= 12. Costos 0/10/40 bps + funding real.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\crypto_binance_pit_4h`; `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`
- **Costo canonico:** 0, 10 y 40 bps + funding real 8h (nota: la pata corta en monedas con pump suele COBRAR funding positivo).
- **Placebo y puerta DESC:** Placebo: permutacion transversal semanal (500x) + auditoria prefijo causal. Puerta DESC: Sharpe > 0.85 a 10 bps + funding y correlacion < 0.25 con CRIPTO_COMBO.
- **Riesgo principal / auditoria:** Short squeeze si una moneda loteria encadena un segundo pump la semana siguiente; mitigado por tope 1/6 de peso por moneda.

### 46. `ID46_CRIPTO_OFI_FROG_IN_THE_PAN_14D_XS_DB` — Consistencia diaria de OFI 14d (Frog-in-the-Pan sobre flujo de ordenes, 100% dollar-neutral)

- **Encaje: cuenta=cripto_prop; ops_mes=18; ops_rep=220; potencia_rep=0.65** (`veredicto=ENCAJA`)
- **Activos:** Top-50 liquido causal sobre 226 perpetuos USDT PIT (ofi_1d)
- **Ventana / horizonte:** Rebalanceo semanal con banda muerta top-6 / hold <= 12
- **Mecanismo economico:** Da, Gurun & Warachka (RFS 2014, Frog-in-the-Pan): la informacion/flujo que llega de forma continua en muchos dias seguidos genera subreaccion del mercado y persistencia posterior, a diferencia de un solo dia con volumen extremo.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** XS_TAKER_FLOW_7D_DB suma magnitud bruta de taker_qvol; ID20 filtra OFI por funding. Aqui se usa un estimador robusto no-parametrico (fraccion de dias con OFI > 0 en 14d), inmune a outliers de un solo dia.
- **Regla congelada:** Desde crypto_binance_pit_ofi_1d (K61): score_fip = mean(1[OFI_d > 0] en ultimos 14 dias) - mean(1[OFI_d < 0] en ultimos 14 dias). 100% dollar-neutral largo top-6 / corto bottom-6, banda muerta hold <= 12. Medir con 0, 10 y 40 bps + funding real 8h.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\crypto_binance_pit_ofi_1d`; `E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet`
- **Costo canonico:** 0, 10 y 40 bps + funding real 8h.
- **Placebo y puerta DESC:** Placebo: permutacion transversal semanal (500x) + comparacion directa de correlacion/Sharpe contra XS_TAKER_FLOW_7D_DB. Puerta DESC: Sharpe > 0.85 a 10 bps y menor volatilidad/cola que taker flow bruto.
- **Riesgo principal / auditoria:** Empates discretos en conteo de 14 dias; desempatar causalmente por mediana de OFI normalizado de 14d.

### 47. `ID47_GLOBAL_EQUITY_REGIONAL_ROTATION_EEM_EFA_SPY` — Rotacion regional semanal EEM / EFA / SPY (momentum relativo 20d/vol, neutral en beta)

- **Encaje: cuenta=capital_propio; ops_mes=6; ops_rep=190; potencia_rep=0.62** (`veredicto=ENCAJA`)
- **Activos:** EEM, EFA, SPY, QQQ
- **Ventana / horizonte:** Rebalanceo semanal con banda muerta (IBKR ETFs / Darwinex Zero)
- **Mecanismo economico:** Los flujos institucionales globales entre EE.UU. (SPY/QQQ), desarrollados ex-US (EFA) y emergentes (EEM) estan atados al ciclo del dolar y de materias primas, exhibiendo persistencia de 3-6 semanas y beta ~0 al operarse como spread relativo.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-CARRIL2-ETF-NO-TRANSFIERE-DESDE-2009 probo reglas de reversion de Carril 2; ID23 es rotacion sectorial US 11 ETFs. Aqui es rotacion puramente macro-geografica (US vs Desarrollados vs Emergentes).
- **Regla congelada:** Cada viernes cierre (K61): ordenar (SPY, QQQ, EFA, EEM) por ret_20d(skip 2d) / vol_20d. Largo el #1, corto el #4 (vol-adjusted 100% dollar-neutral) con banda muerta (mantener si sigue en #1/#2 o #3/#4). Costos 2/5 bps + borrow 50 bps/ano en pata corta.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\fabrica_primas_prop\EEM.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\EFA.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\SPY.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\QQQ.parquet`
- **Costo canonico:** 2 bps base / 5 bps stress + 50 bps/ano borrow en corto (K66 neutro al ser L/S).
- **Placebo y puerta DESC:** Placebo: permutacion semanal de etiquetas entre los 4 ETFs (500x). Puerta DESC: Sharpe > 0.60 a 5 bps y correlacion <= 0.10 con IBS_11ETF y TEMPORADA_INTL4.
- **Riesgo principal / auditoria:** Dominio estructural de QQQ durante 2012-2024 puede hacer que la regla este frecuentemente larga QQQ/corta EEM; medir exceso contra ese spread estatico.

### 48. `ID48_FAST_3REGIME_MACRO_ROTATION_40D_ETF` — Rotacion macro rapida (40d) entre 3 regimenes: Crecimiento (SPY), Inflacion (DBC/GLD) y Deflacion (TLT/IEF)

- **Encaje: cuenta=capital_propio; ops_mes=4.3; ops_rep=150; potencia_rep=0.6** (`veredicto=ENCAJA`)
- **Activos:** SPY, DBC, GLD, TLT, IEF, SHY
- **Ventana / horizonte:** Rebalanceo semanal (IBKR ETFs + SGOV / Darwinex Zero)
- **Mecanismo economico:** En cada trimestre macro domina uno de 3 regimenes (crecimiento, inflacion/commodities o deflacion/bonos). Un selector rapido de 40 dias ajustado por volatilidad con refugio en caja (SHY/DTB3) si todos son negativos evita crisis prolongadas.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-FLUJOS-PRIMAS-MULTIDIA-DESC-NO descarto TSMOM lento 252-21 mensual en futuros; F-PRIMAS-CANASTA usa dual momentum largo (12m). Aqui es horizonte rapido 40d semanal sobre los 3 pilares macro en exceso estricto K66.
- **Regla congelada:** Cada viernes (K61): calcular score_40d = (ret_40d - rf_40d) / vol_40d para SPY, DBC, GLD, TLT, IEF. Asignar 50%/50% (vol-scaled) a los top-2 con score_40d > 0; la fraccion restante queda en caja (DTB3/SHY). Banda muerta: solo rotar si el nuevo candidato supera en >= 0.25 al actual. Medir en exceso estricto K66 + 2/5 bps.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\fabrica_primas_prop\SPY.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\DBC.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\GLD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\TLT.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\IEF.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\SHY.parquet`
- **Costo canonico:** 2 bps base / 5 bps stress + exceso estricto K66 sobre DTB3.
- **Placebo y puerta DESC:** Control: cartera estatica 60/40 y paridad de riesgo fija sobre los mismos 5 ETFs. Puerta DESC: superar en Sharpe y Ret/MDD a ambos controles (incluyendo 2022) y baja correlacion con IBS_US2.
- **Riesgo principal / auditoria:** Whipsaws en mercados laterales sin tendencia macro; mitigado por banda muerta de 0.25 y refugio en caja.

### 49. `ID49_CREDIT_QUALITY_SPREAD_TREND_HYG_LQD` — Tendencia semanal del spread de calidad crediticia (HYG vs LQD vol-neutral, 20d con banda muerta)

- **Encaje: cuenta=capital_propio; ops_mes=4.3; ops_rep=150; potencia_rep=0.58** (`veredicto=ENCAJA`)
- **Activos:** HYG, LQD, IEF
- **Ventana / horizonte:** Rebalanceo semanal (IBKR ETFs / Darwinex Zero)
- **Mecanismo economico:** Los flujos de suscripcion/rescate de fondos de credito corporativo generan ciclos lentos y muy autocorrelacionados en el diferencial High Yield (HYG) vs Investment Grade (LQD). Operar la tendencia del spread elimina el riesgo de tasas puras.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** ID22 usa HYG/IEF como senal para operar SPY/QQQ; F-COBERTURA-COLA-IBS-DESC-NO probo IBS sobre HYG/LQD. Aqui se opera directamente la tendencia 20d del spread neutral de credito HYG vs LQD.
- **Regla congelada:** Construir spread vol-neutral s_t = r_HYG / vol20_HYG - r_LQD / vol20_LQD (K61). Cada viernes: posicion = signo(media_20d(s_t)) si |z_20d(s_t)| >= 0.50 (banda muerta, mantener hasta cruce 0). Medir con 2/5 bps + borrow 50 bps/ano en pata corta.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\fabrica_primas_prop\HYG.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\LQD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\IEF.parquet`
- **Costo canonico:** 2 bps base / 5 bps stress + 50 bps/ano borrow en corto (K66 neutro al ser L/S).
- **Placebo y puerta DESC:** Placebo: spread estatico largo HYG / corto LQD + permutacion en bloques de 1 mes (500x). Puerta DESC: superar al spread estatico en Sharpe y MDD, con correlacion baja con IBS y cripto.
- **Riesgo principal / auditoria:** HYG paga mayor cupon que LQD (carry natural a favor del largo HYG); verificar que los parquets incluyan retorno total ajustado por dividendos.

### 50. `ID50_LONG_VOL_SLOPE_RISK_PARITY_TILT_4ETF` — Inclinacion tactica de paridad de riesgo (SPY, IEF, GLD, DBC) guiada por slope_3m_6m y VVIX

- **Encaje: cuenta=capital_propio; ops_mes=4.3; ops_rep=150; potencia_rep=0.6** (`veredicto=ENCAJA`)
- **Activos:** SPY, IEF, GLD, DBC
- **Ventana / horizonte:** Rebalanceo semanal (IBKR ETFs + SGOV / Darwinex Zero)
- **Mecanismo economico:** La pendiente larga de volatilidad (VIX3M vs VIX6M, slope_3m_6m) junto con VVIX detecta estres sistemico persistente sin el ruido diario del VIX spot. Inclinar una paridad de riesgo hacia defensivos (IEF/GLD) en estres y prociclicos (SPY/DBC) en calma mejora Ret/MDD sin salir a 0% del mercado.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lote 1:** F-COBERTURA-COLA-IBS-DESC-NO probo recortar IBS por VIX simple > 1.15*SMA20. Aqui se inclina una cartera multi-clase (4 ETFs) usando la nueva curva larga CBOE (VIX3M/VIX6M + VVIX).
- **Regla congelada:** Cada viernes (K61): calcular pesos base risk-parity (1/vol20) de (SPY, IEF, GLD, DBC). Si slope_3m_6m < 0 OR VVIX > p80_250d -> multiplicar pesos de (IEF, GLD) por 1.5x y (SPY, DBC) por 0.5x (renormalizar a 100%). En caso contrario mantener pesos base. Medir exceso estricto K66 sobre DTB3 + 2/5 bps.
- **Datos locales verificados:** `E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\SPY.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\IEF.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\GLD.parquet`; `E:\EdgeLab-rev1206\data\fabrica_primas_prop\DBC.parquet`
- **Costo canonico:** 2 bps base / 5 bps stress + exceso estricto K66 sobre DTB3.
- **Placebo y puerta DESC:** Control: paridad de riesgo estatica sin inclinacion sobre los mismos 4 ETFs (exigir delta Sharpe > 0 y menor MDD). Puerta DESC: mejora de Ret/MDD y Sharpe en exceso sobre paridad estatica con p < 0.05 por bloques.
- **Riesgo principal / auditoria:** En shocks puramente de tasas (2022) IEF cae junto a SPY; GLD actua como amortiguador en la pata defensiva.
