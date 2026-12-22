# Razonamiento Cuantitativo: Conversión Swing → Intradía Prop (`S2I`) de Ventajas No-Equity (`DESC` únicamente)

Fecha: `2026-12-21` · Rama: `feat/s2i-neon-kaggle-20261221` · Familia: `S2I_NEON_NO_EQUITY`  
**Puerta Anti-Fuga:** Estrictamente `A5 DESC` (`< 2026-10-01`). Cero lecturas de `REP`, `HOLDOUT` o `TERMINAL >= 2026-10-01`. Cero referencia a `edgelab-holdout-sellado`.

---

## 1. El Cuello de Botella #1 de EdgeLab: Diversificación Ortogonal No-Equity Intradía (`flat < 16:40 ET`)

EdgeLab ya consolidó patas intradía prop en índices US (`IBS10`, `PRE_FOMC`, `FOMC_MINUTES`, `FED_CHAIR_TESTIMONY`, `SPY_SKEW25`/`PCR30`, más el libro `NQ/ES` `T/R/Z/V/RQ5/Franklin`). Sin embargo, **casi todo el motor intradía prop depende de renta variable US** (`ES/NQ/YM/RTY`).  
En cambio, las ventajas no-equity que sobreviven con mayor evidencia en el libro de EdgeLab viven en **swing / multi-día**:
1. **`PRIMAS_CANASTA` (`PROBABLE P=0,98`):** impulsada en Tanda 1 por `FAM_CALENDARIO_FLUJOS` (`DR Sh 1,043`, `corr_cola_5% = -0,05`) y en Tanda 2 por **`FAM_ESTAC_METALES_ENERGIA`** (`GC/SI/GLD` en ago/dic/ene, `CL` en feb–may; `DESC Sh 0,772`, `REP 1,276`, `DR Sh 0,892`, `p_placebo 0,039`, `corr = +0,075`).
2. **`FAM_BONOS_METALES_MOM_ACTIVO` (`FABRICA_FRECUENTE_PROP_V4`):** rotación activa de momentum de exceso (`0,5·r21 + 0,5·r63 > rf`) sobre bonos/metales/commodities (`DESC Sh 0,536`, `REP Sh 1,890`, `DR Sh 0,798`, `corr = +0,058`, `cola 5% = +0,031`).
3. **`TESOROS_FIN_MES_LARGO` (`POSIBLE P=0,80`):** compra de bonos del Tesoro en los últimos 2–3 días hábiles del mes por extensión de duración de índices (`TLT +21,8 pb/d`, `IEF +15,2 pb/d` en 2002–2004 limpio; `T-2` concentra `+0,143 R` brutos en `ZN/ZB`).
4. **`ID11` Barómetro Macro Cobre/Oro (`HG/GC`):** señal externa macro de reflación vs deflación que en swing `5d` mostró **consistencia `4/4` en activos no-equity** (`ZN +0,053`, `ZB +0,069`, `6E +0,067`, `6B +0,071`, `4,09 ops/mes`).
5. **Estado de Tasas Cortas / Volatilidad CBOE (`DTB3`, `VIX9D/VIX`, `GVZ`):** variables de estado externas ya disponibles en `cboe_volatility_daily.parquet` que capturan el ciclo de política monetaria (`DTB3` subiendo vs bajando) y la aversión al riesgo en renta variable.

**Objetivo:** descubrir si alguna conversión estructurada de estas ventajas swing a **operaciones intradía prop (`flat < 16:40 ET`, sin riesgo overnight)** sobre los **9 futuros CME no-equity (`ZN, ZB, GC, SI, HG, CL, NG, 6E, 6B`)** sobrevive fricción real horaria + fricción relativa de era actual + placebo + BH FDR + `2022–2026`, manteniendo **`|corr| ~ 0` contra `ES`**.

---

## 2. Mapa de `NO_REPETIR` (Qué NO Repetimos)

Antes de diseñar un solo experimento, bloqueamos explícitamente todo lo ya refutado en `FACTORES.jsonl`:
- **Reversiones / breakouts M1 sin sesgo swing:** `FAM_INTRA_ON_FADE_RRNEG` (`Sh -2,25`), `FAM_INTRA_LONDON_FIX_FX` (`Sh -1,14`), `FAM_INTRA_NOISE_BAND_NO_EQ` (`Sh -2,08`), `F-IMPULSO-0830-BONOS-NO`, `F-LONDRES-REVIERTE-ASIA-FX-NO`, `F-RELEVO-LONDRES-COMMODITIES-NO`, `F-NG-EIA-CONTINUACION`, `F-VALOR-RELATIVO-INTRADIA`, `F-GAP-DOMINGO` (ID15), `F-RUPTURA-24H-NY` (ID12).
- **Reapertura diaria de flujos lentos / sin ventaja bruta intradía:**
  - `Oro Overnight` (`GC/SI` `18:05/18:30–08:20`: bruto `+0,001 R`, neto `-0,053 R`, `Sh -1,16`).
  - `Goldman Roll` días 5–9 (`CL/NG/GC/SI/HG`: `0/5` activos).
  - `ID10` (`VVIX > 115 + slope_3m_6m < 0`) en sesión diaria (`-0,251 R` en bonos; además `VVIX/VIX3M/VIX6M` no están en el dataset `m1nt8`).
  - `ID33` Prima de volatilidad `GVZ` en `GC` (`+0,005 R`, plana).
  - `COT` diario (`F-COT-CLASES-SESION-NO`) y `FAM_FX_G10_TREND_ACTIVO` puro (`Sh -0,47`).
- **Órdenes límite con respaldo a mercado (`ID60`):** `docs/research/limite_con_respaldo_20261221/EXPLORACION.md` demostró selección adversa severa en `ZN/ZB` (`-0,093 R` límite vs `+0,024 R` mercado fijo; los días no llenados ganan `+0,870 R`). **Prohibido usar límites pasivos de retroceso en `TESOROS_FIN_MES`.**
- **Recortar en micro-tramos horarios arbitrarios (`F-TRAMOS-SWING-NO-CREAN-VENTAJA`):** partir una deriva diaria en bloques de 2–4 horas hace que cada bloque pague 100% de la fricción RT recibiendo solo una fracción del bruto.

---

## 3. Física de Costos y Volatilidad: Por Qué Falló el S2I Ingenuo y Cómo Resolverlo

De `config/costos/costos_canonicos.json` (spreads reales medidos NT8 el `2026-12-17`) y `docs/research/costo_1805_multiactivo_20261221/MEDICION.md` (spreads reales por franja horaria):

| Activo | Tick | $/tick | Spread RTH | Spread 18:30 | Spread 18:05 | Com máx RT | Fric RT RTH (`base`: sp+com+2t) | Fric / `1,0 ATR20` típica | Diagnóstico |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`ZN`** | `0,015625` | `$15,625` | `1,00 t` | `1,01 t` | `1,02 t` | `$2,62` | `3,17 t` (`0,0495 pts`) | **`0,07–0,14 ATR`** | **Trampa de costo en baja vol (2015–19 ATR=0,35 → 14% ATR!)**; barato a las `18:30` en vol alta (`2022–26`) |
| **`ZB`** | `0,03125` | `$31,25` | `1,00 t` | `1,01 t` | `1,02 t` | `$2,76` | `3,09 t` (`0,0965 pts`) | **`0,06–0,11 ATR`** | Mismo régimen que `ZN`; spread plano `1,01 t` a las `18:30` |
| **`GC`** | `0,10` | `$10,00` | `3,43 t` | `4,51 t`* | `7,75 t`* | `$6,20` | `6,05 t` (`0,605 pts`) | **`0,015–0,045 ATR`** | **NUNCA entrar a las `18:05`** (`MGC` salta `2,26×` → `6,82t`, baja a `1,31×` a las `18:30` y `1,05×` en Londres `03:00`!) |
| **`SI`** | `0,005` | `$25,00` | `2,37 t` | `3,10 t`* | `5,00 t`* | `$4,60` | `4,55 t` (`0,0228 pts`) | **`0,020–0,050 ATR`** | Barato en `ATR`; vigilar fricción relativa de era actual |
| **`HG`** | `0,0005` | `$12,50` | `1,97 t` | `2,56 t`* | `4,00 t`* | `$4,60` | `4,34 t` (`0,00217 pts`) | **`0,020–0,045 ATR`** | Muy barato frente al rango diario (`~0,08–0,14 pts`) |
| **`CL`** | `0,01` | `$10,00` | `1,46 t` | `1,90 t`* | `3,00 t`* | `$4,02` | `3,86 t` (`0,0386 pts`) | **`0,015–0,028 ATR`** | **El futuro no-equity más eficiente en fricción/ATR** |
| **`NG`** | `0,001` | `$10,00` | `1,07 t` | `1,40 t`* | `2,20 t`* | `$4,00` | `3,47 t` (`0,00347 pts`) | **`0,015–0,035 ATR`** | Spread real `1,07 t` (la mitad del viejo estimado); riesgo de colas |
| **`6E`** | `0,00005` | `$6,25` | `1,34 t` | `1,15 t` | `1,41 t` | `$5,12` | `4,16 t` (`0,000208`) | **`0,022–0,038 ATR`** | **Barato a las `18:30` (`1,15 t`, incluso menor que RTH `1,34 t`!)** |
| **`6B`** | `0,0001` | `$6,25` | `1,06 t` | `1,13 t` | `1,34 t` | `$5,12` | `3,88 t` (`0,000388`) | **`0,028–0,045 ATR`** | Barato a las `18:30` (`1,13 t`) y Londres (`1,10 t`) |

*\*Para `GC` aplicamos el multiplicador horario medido de `MGC` (`18:30 = 1,31× RTH`, `03:00–08:20 = 1,05× RTH`, `08:20–16:00 = 1,00× RTH`) y el mismo factor conservador (`1,30×` a las `18:30`) para `SI/HG/CL/NG`.*

### Cinco Palancas Mecánicas para Superar la Fricción en S2I No-Equity

1. **Entrar a las `18:30 ET` (jamás `18:05 ET`) o en el núcleo Londres/NY (`03:00–14:30`, `08:00–14:30`, `08:20–15:55`):**
   - Evita el pico de spread de reapertura `18:05` (`-30%` a `-50%` de spread en metales/energía).
   - Permite contrastar explícitamente **¿dónde nace el bruto no-equity?** En equities (`IBS`) el bruto se reparte en las 22 h (`18:30–15:55`). En commodities/metales (`GC` overnight ya dio `+0,001 R`!), el descubrimiento de precio ocurre en el **solapamiento Londres–COMEX/NYMEX (`08:00–14:30` / `08:20–15:55` / `03:00–15:55`)**. Medir ambas ventanas de forma simétrica resuelve la pregunta empíricamente.
2. **Condicionamiento por Volatilidad / Expansión (`VOL_EXP` / `COST_GATE`):**
   - En `ZN/ZB` (y en menor grado `6E/6B/GC`), la fricción en ticks es constante mientras el `ATR` varía `3×–4×` entre regímenes.
   - Si solo operamos cuando `ATR20` está en expansión (`ATR5/ATR20 >= 1,0` o `ATR20/precio >= p50_250d`) o cuando la fricción causal cumple **`fric_rt / ATR20 <= 0,06`** (regla puramente target-free conocida al cierre `D-1`!), eliminamos los años muertos donde el spread se come todo el edge.
3. **Ambas Direcciones (`LONG + SHORT`, más ablación `LONG-ONLY` y `SHORT-ONLY`):**
   - En renta variable el drift secular es alcista. En bonos (`2022–2023`), energía (`2014–2016`, `2020`, `2023–2025`), cobre y FX, **las tendencias bajistas son tan fuertes y persistentes como las alcistas** — y además dan correlación negativa/cero con `ES` en crisis inflacionarias.
   - Reportaremos siempre `Long R`, `Short R`, `% Long` y la versión simétrica `L+S` vs `L-only` vs `S-only`.
4. **Disparadores Intradía (`disparadores.py`) SOLO en la Dirección del Sesgo Swing + Reentrada Ciega (`REENT`):**
   - `F-LENTE-TENDENCIA-ROMPE-REVERSION` mostró que los breakouts destruyen *reversión* (`IBS`), pero **nunca se midió sobre sesgos swing de *tendencia/momentum/estacionalidad/macro* no-equity**.
   - Contrastaremos 5 modos de ejecución estrictamente causales (todos con stop ancho `1,0` o `1,5 ATR20` para mantener `fric/R` bajo, salvo `SIN_STOP` como benchmark de control):
     1. **`FIJA_S15`:** entrada fija al inicio de la ventana, stop `1,5 ATR20`, salida al fin de ventana (`<= 15:55 ET`).
     2. **`FIJA_S10`:** igual con stop `1,0 ATR20`.
     3. **`REENT_S10`:** stop `1,0 ATR20` con **reentrada ciega inmediata (`0m`, hasta 2 disparos)** tras stop (control validado en `F-IBS-REENTRADA-CIEGA-EXPLICA-RESCATE` para reconstruir exposición sin saltarse límites).
     4. **`RUPTURA_OR30`:** cierre de vela M1 rompiendo el extremo del rango de los primeros 30 min de la ventana, **exclusivamente en la dirección del sesgo swing**, stop `1,0 ATR20` (confirmación intradía de que el impulso está activo hoy!).
     5. **`GIRO_PB` / `VWAP_RECLAMO`:** retroceso de `0,25 ATR` (o debajo de VWAP 20m) seguido de **reclamo/giro en la dirección del sesgo swing**, stop `1,0 ATR20`, hasta 2 disparos (sin selección adversa de orden límite pasiva porque solo dispara tras confirmación de giro!).
5. **Fricción Relativa de Era Actual (`net_curr_era`):**
   - En futuros cuyos precios nominales crecieron mucho (ej. `GC` de `$1.200` en `2015` a `$3.000+` en `2025–2026`), una fricción fija en ticks (`$60,50`) representa más bps en `2015` que en `2025`, mientras que si el spread/slippage en ticks escala con el precio o el `ATR` moderno cambia, debemos medir **tres costos por cada operación**:
     - `base`: costo canónico RTH (`spread_rth + com_max + 2t`),
     - `hourly`: costo con **spread real horario** de la hora de entrada (`18:30`, `03:00`, `08:00/08:20`),
     - `curr_era`: costo **escalado a la fricción relativa (`fric_pts / precio`) del régimen `2024–2026 DESC`** (para detectar si un edge histórico "ganaba" solo porque hoy o ayer los ticks eran artificialmente baratos respecto del `ATR`).

---

## 4. Diseño del Barrido Masivo Estructurado en Kaggle (`DESC` únicamente)

Construiremos un kernel Numba/vectorizado de alta velocidad (`nicolasbuttaro/s2i-neon-no-equity-20261221`) que carga los 9 futuros CME no-equity (`ZN, ZB, GC, SI, HG, CL, NG, 6E, 6B`) + `ES` (solo para calcular correlación diaria/mensual contra renta variable) + `cboe_volatility_daily.parquet` + `us_market_events_calendar_2006_2026.parquet`.

### Garantías Metodológicas del Kernel
- **Partición A5 `DESC` estricta:** `a5_bloque` copiado literalmente de `edgelab/holdout.py` + `HOLDOUT_PRIMERA_SESION = 20261001` + corte físico `< 2026-10-01`.
  - **Cuidado crítico con indicadores diarios (`r21`, `r63`, `HG/GC`, `ATR20`) en A5:** los indicadores causales multi-día (`shift(1)`) deben calcularse usando **solo sesiones `DESC` disponibles (o respetando huecos de meses `REP`/`HOLDOUT` sin leer NUNCA barras `REP`/`HOLDOUT`/`TERMINAL`)**. En particular, **NUNCA leemos ni tocamos ninguna barra de `REP`, `HOLDOUT` o `TERMINAL`** — descartamos toda barra con `a5_bloque(fecha) != "DESC"` inmediatamente tras cargar cada parquet, y los retornos/medias multi-día (`5d/10d/21d/63d`) se calculan sobre la serie `DESC` back-adjusted K68 (y verificamos explícitamente que el salto entre bloques no-contiguos no introduzca roll falso: en K68 solo se detectan rolls en pausas `< 96 h`, exactamente igual que `catalogo_condiciones.py`!).
  - Para máxima limpieza anti-fuga de roll en indicadores multi-día: ajustamos precios diarios `DESC` por saltos K68 (solo pausas `< 96 h` dentro de ventana de calendario del símbolo) Y **excluimos de operar** toda sesión marcada `empalme`, su siguiente, y cualquier sesión no-contigua (`gap > 5 días`), salvo las señales de calendario puro.
- **Flat estricto `< 16:40 ET`:** todas las ventanas cierran `<= 15:55 ET` (o `14:30 ET` en COMEX/NYMEX).

### Familias y Grilla Estructurada (~360–450 combinaciones reales, 100% trazables)

| # | Familia (`familia`) | Señal Swing Base (strictly causal `D-1`) | Canastas de Activos | Direcciones | Ventanas | Ejecución (`disparadores` + `REENT`) | Filtros de Régimen / Costo |
|---|---|---|---|---|---|---|---|
| **F1** | `MOM_ACTIVO` | `FAM_BONOS_METALES_MOM_ACTIVO`: `0,5·r21 + 0,5·r63` (en exceso de `DTB3` o puro), + variantes `r10_r21` (rápido), `r21_r63_r126` (lento), `mom_z` (deadband `\|score\| > 0,5·vol`), `XS_TOP2_BOT2` (cross-sectional rank) | `ALL9`, `BONOS_MET (ZN,ZB,GC,SI,HG)`, `MET_ENE (GC,SI,HG,CL,NG)`, `COMMOD5`, `BONOS2 (ZN,ZB)`, `FX2 (6E,6B)` | `LS` (Largo+Corto), `L` (Solo Largo), `S` (Solo Corto) | `FULL (18:30–15:55)`, `LON_NY (03:00–14:30)`, `NY_CORE (08:00–14:30)`, `US_SES (08:20–15:55)` | `FIJA_S15`, `FIJA_S10`, `REENT_S10`, `RUPTURA_OR30`, `GIRO_PB`, `VWAP_RECL` | `ALL`, `VOL_EXP (ATR5>ATR20)`, `VOL_HIGH (ATR20/P >= p50)`, `COST_OK (fric/ATR20 <= 0,06)` |
| **F2** | `ESTAC_COMMOD` | `FAM_ESTAC_METALES_ENERGIA`: `GC/SI/HG` en `ago/dic/ene` (+ control `HG` feb–abr), `CL` en `feb–may`, `NG` `sep–nov` (inyección→invierno) / `abr–jun`; + **Estacionalidad + Filtro Tendencia `r21/63 > 0`**; + **Estacionalidad Bidireccional** (corto en meses estacionalmente débiles: `CL sep–nov`, `GC mar/sep`, `NG ene–feb`) | `ESTAC_V2 (GC,SI,CL)`, `ESTAC_5 (GC,SI,HG,CL,NG)`, `MET3`, `ENE2` | `L`, `LS` | `FULL`, `LON_NY`, `NY_CORE`, `US_SES` | `FIJA_S15`, `FIJA_S10`, `REENT_S10`, `RUPTURA_OR30`, `GIRO_PB`, `VWAP_RECL` | `ALL`, `TREND_ALIGN`, `VOL_EXP` |
| **F3** | `ID11_HGGC` | Barómetro `log(HG/GC)` causal `D-1`: `z20`, `z10`, `r20`, `r63`; umbral `\|z\| > 0,5` y `> 1,0` (y sin deadband `sign(z)`) → `HG/GC` sube: corto bonos (`ZN,ZB`), largo pro-cíclicos (`6E,6B,CL,HG`); `HG/GC` baja: largo bonos (`ZN,ZB`), corto `6E,6B` | `ID11_4 (ZN,ZB,6E,6B)`, `BONOS2 (ZN,ZB)`, `FX2 (6E,6B)`, `MACRO6 (ZN,ZB,6E,6B,CL,HG)` | `LS`, `L_BONOS_ONLY`, `S_BONOS_ONLY` | `FULL`, `LON_NY`, `NY_CORE`, `US_SES` | `FIJA_S15`, `FIJA_S10`, `REENT_S10`, `RUPTURA_OR30`, `GIRO_PB` | `ALL`, `VOL_HIGH`, `COST_OK` |
| **F4** | `TESOROS_EOM` | `TESOROS_FIN_MES`: últimos `2d` (`T-2,T-1`), últimos `3d` (`T-3..T-1`), solo `T-2`; + spillover a `GC` y `6E/6B`; + **reversión/dip previo al fin de mes** (`r5 < 0` o `r10 < 0` en bonos) + **contra-flujo inicio de mes** (`D+1..D+2` corto) | `BONOS2 (ZN,ZB)`, `BONOS_GC (ZN,ZB,GC)`, `FX2 (6E,6B)` | `L`, `LS` | `FULL (18:30–15:55)`, `LON_NY (03:00–14:30)`, `NY_CORE (08:20–15:00)` | `FIJA_S15`, `FIJA_S10`, `REENT_S10`, `RUPTURA_OR30`, `GIRO_PB`, `VWAP_RECL` | `ALL`, `COST_OK (<=0,06)`, `VOL_HIGH`, `DIP_5D (r5<0)` |
| **F5** | `MACRO_TASAS_VOL` | Estado externo `DTB3` (tendencia 20d/63d de tasas cortas Fed) + `VIX/VIX9D` (estrés equity `VIX9D/VIX > 1,0` o `VIX > SMA20` → refugio `ZN,ZB,GC` largo / `CL,HG` corto; calma `VIX9D/VIX < 0,95` → carry/cíclico) + `GVZ` régimen en metales (`GC,SI`) | `BONOS_GC (ZN,ZB,GC)`, `ALL9`, `BONOS2`, `MET_ENE`, `FX2` | `LS`, `L`, `S` | `FULL`, `LON_NY`, `NY_CORE` | `FIJA_S15`, `FIJA_S10`, `REENT_S10`, `RUPTURA_OR30`, `GIRO_PB` | `ALL`, `VOL_EXP`, `COST_OK` |
| **F6** | `COMBO_SINERGIA` | Intersecciones económicas de alta convicción (sin minería): `MOM_ACTIVO + ESTAC`, `MOM_ACTIVO + ID11`, `MOM_ACTIVO + DTB3_TREND`, `MOM_ACTIVO + VOL_EXP` (con los mejores mecanismos por familia) | `ALL9`, `BONOS_MET`, `MET_ENE`, `ID11_4` | `LS`, `L` | `FULL`, `LON_NY`, `NY_CORE` | `FIJA_S15`, `REENT_S10`, `RUPTURA_OR30`, `GIRO_PB` | `ALL`, `COST_OK` |

---

## 5. Filtro Estadístico y Prop Brutal (Fase 3)

Para **TODAS** las combinaciones evaluadas (`N_trials` completo, sin ocultar ni una sola prueba!) calcularemos dentro del kernel:
1. **`Net R/op`** bajo los **3 modelos de costo**: `base` (canónico RTH), **`hourly`** (spread real por hora de entrada), y **`curr_era`** (fricción relativa de `2024–2026`).
2. **`R/mes`** y **Sharpe mensual anualizado** (1 R por día repartido entre activos de la canasta, misma convención que `medir_canasta` en `edgelab/sdk/fichas.py`!).
3. **`Sharpe ex-top-3` (`sh_no3`)**: Sharpe tras eliminar los 3 mejores meses (mata espejismos de COVID/2022/2025!).
4. **`2022–2026` (`r_2022`, `sh_2022`)**: consistencia en el régimen moderno post-inflación/tasas altas.
5. **Desglose `Longs vs Shorts`**: `n_long`, `r_long`, `n_short`, `r_short`, `frac_long`.
6. **Placebo de calendario/dirección (`p_placebo`, 400 permutaciones circulares por bloque)** igual que `medir_canasta`: rota la matriz de señal + lado conservando clustering y correlación cross-asset, y mide si el bruto real bate al azar.
7. **BH FDR (`q_bh`) sobre TODOS los `N_trials`** (usando `p_mes` bootstrap de bloques mensuales, 1.000 réplicas).
8. **Ortogonalidad real vs US Equities:** `corr_es_daily` y `corr_es_monthly` contra los retornos diarios/mensuales de `ES` (y **`corr_es_tail5`** en el peor 5% de días de `ES`!).
9. **Riesgo Prop:** peor día (`worst_day_R`), peor mes (`worst_month_R`), `MDD` en R, `% meses positivos`, `activos positivos (k/N)`, y **estabilidad de meseta** (evaluada agrupando variantes vecinas por familia/parámetro).

**Criterios duros para declarar una pista viva (`CANDIDATA_VIABLE_DESC`):**
- `Net R/op > 0` en los **3 modelos de costo** (`base`, `hourly`, `curr_era`),
- `Sharpe (hourly) >= 0,50` Y **`sh_no3 >= 0,30`**,
- **`r_2022 > 0`** (no muerta desde 2022),
- **`p_placebo <= 0,05`**,
- **`q_bh <= 0,10`** (o señalado explícitamente si solo pasa nominal y falla FDR!),
- **`|corr_es_monthly| <= 0,25`** y **`|corr_es_tail5| <= 0,25`**,
- **Meseta estable:** vecinos en ventana/stop/umbral mantienen signo positivo (no es una isla solitaria).

Si **0 combinaciones** pasan todos los filtros, lo reportaremos con total honestidad intelectual — un resultado negativo limpio sobre 400+ variantes estructuradas es tan valioso como uno positivo porque ahorra meses de trabajo y evita quemar `REP`/`HOLDOUT`.
