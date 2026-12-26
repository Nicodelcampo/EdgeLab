# Ingeniería Anti-Copy-Trading para FundedSync (`T`, `R`, `N`, `W`) — Backtest `DESC` (2026-12-25)

Estado: RESULTADO EXPLORATORIO (estrictamente `DESC` en partición `HOLDOUT-A5`, `< 2026-10-01`).
Script reproducible: [fundedsync_anticopy_tr.py](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/tools/fundedsync_anticopy_tr.py)
Datos crudos JSON: [RESULTADO.json](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/fundedsync_anticopy_tr_20261225/RESULTADO.json)

## 1. Gobernanza, reloj y costos canónicos

- **Partición estricta**: `HOLDOUT-A5` **`DESC` únicamente** (`2020-01-02` a `2026-07-31`, **`968` sesiones**, **`46` meses** `DESC`). Jamás se leyeron `REP`, `HOLDOUT`, `EMBARGO`, `TERMINAL >= 2026-10-01`, ni `docs/research/HOLDOUT_VENTANAS.jsonl`.
- **Datos y reloj (`RELOJ_M1_NT8_INICIO_2026-12-25.md`)**: `data/m1nt8/{NQ,ES}_M1_nonadj_utc.parquet`, leídos estrictamente `< 2026-10-01`. Las marcas de tiempo en parquet representan la **apertura del minuto** (`bar_open_utc`), por lo que el cierre de la vela `t` se conoce en `t + 60s` (`close_ns = open_ns + 60s`). Sin look-ahead (`K48`).
- **Conversión DST exacta**: aritmética vectorizada US DST (`America/New_York` y `America/Chicago`, post-2007) verificada contra `zoneinfo.ZoneInfo` en fechas regulares y cambios de horario de marzo/noviembre.
- **Warmup causal**: `NQ` desde `2009-10-01` (`5,675,214` velas ETH) para alimentar la acumulación de etiquetas KNN de `T` desde 2010; `ES` desde `2019-06-01` (`2,571,521` velas ETH) para ejecución cruzada `NQ -> ES/MES`.
- **Paridad verificada del baseline `T`**: `T_ORIG = 862` operaciones `DESC` (`3,366` señales totales `2010–2026-09`, idéntico a `docs/research/fundedsync_post_il_20261122/RESULTADO.md`). El replay interno a `delay=0` reproduce `862` ops (`+125.06 R` vs `+125.75 R` del runner nativo, diferencia `0.5%` por redondeo de ticks/límites intrabar).
- **Unidad `R` causal**:
  - `T`: riesgo del stop inicial `|entry_price - initial_stop_price|` (antes de cualquier breakeven/step-lock).
  - `R`: `0.50 * ATR20_daily` previo completado (`stop_pts` en variantes `stop_mod`).
  - `N`: `0.50 * ATR20_daily` previo completado (`stop_pts` en variantes `stop_mod`).
  - `W`: `0.25 * ATR20_daily` previo completado (`stop_pts` en variantes `stop_mod`).
- **Costos canónicos (`edgelab.costos`, puntos ida y vuelta)**:
  - `NQ`: base **`1.5455`** (`6.182` ticks) | adverso **`2.0455`** (`8.182` ticks)
  - `MNQ`: base **`1.9775`** (`7.910` ticks) | adverso **`2.4775`** (`9.910` ticks)
  - `ES`: base **`0.8877`** (`3.551` ticks) | adverso **`1.3877`** (`5.551` ticks)
  - `MES`: base **`1.1550`** (`4.620` ticks) | adverso **`1.6550`** (`6.620` ticks)
  - **Conservadurismo en límites**: las entradas pasivas `limit` pagan fricción taker completa (`base`/`adverso`) para no sobreestimar el edge por ejecución pasiva.

## 2. Resumen ejecutivo (¿cumple `>= 80%` retención y `< 15%` sincronización?)

| Módulo | Mejor variante anti-copy | Criterio | Retención `1x` | `e±60s` | `x±60s` | `exactPx` | Jaccard | Corr diaria | Veredicto honesto |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **`R`** | **`R_ac_ph_p2_1547`** (`10m +2m` shift + salida `15:47 ET`) | **Doble objetivo `<15%` + `>=80%`** | **80.4%** | **0.7%** | **0.0%** | **1.4%** | `0.592` | `0.668` | **CUMPLE TODO.** Retiene `80.4%` (`t=3.40`, `Sh=1.71`), reduce `MaxDD` (`-6.04 -> -4.47 R`). |
| **`T`** | **`T_ac_lim025fb_tgt40_1547`** (limit `-0.25*ORB` t20 fb + tgt `4R` + salida `15:47 ET`) | `<15%` ambos lados | **51.3%** | **14.6%** | **9.3%** | **0.2%** | `0.703` | `0.749` | **PARETO.** Ninguna variante `T` logra a la vez `>=80%` retención y `<15%` sync en ambos lados. |
| **`N`** | **`N_ac_d2_1547`** (delay `+2m` + salida `15:47 ET`) | 1 lado `<15%` + `>=80%` | **108.2%** | **0.0%** | `56.9%` | **3.2%** | `0.949` | `0.966` | **Entrada 0% sync.** Salida `x±60s` sigue alta por `FAILED`/`VOLLOSS`; con barras `6m/7m` baja a `15–18%`. |
| **`W`** | **`W_lim_atr010_t20_fb`** (limit `-0.10*ATR` t20 fb) | 1 lado `<15%` + `>=80%` | **203.3%**\* | **7.9%** | `100.0%` | **1.7%** | `0.892` | `0.886` | \*`W_ORIG` es débil (`t=0.81`, `adv=+0.92 R`). El salto `203%` viene de recortar churn (`102 -> 34 ops/mes`). |

**Lectura central:**
- **`R` (`AtrPhase`)** es el módulo ideal para ofuscación anti-copy: cambiar la fase de las velas `10m` en `+2m` y adelantar el cierre a `15:47 ET` elimina la firma de entrada (`0.7%`) y salida (`0.0%`), rompe la coincidencia exacta de precio (`1.4%`), baja la correlación diaria a `0.668` y **retiene `80.4%` del P&L neto con menor drawdown (`-4.47 R` vs `-6.04 R`)**.
- **`T` (`FtmOrb`)** concentra gran parte de su ventaja en el impulso inmediato tras el cierre de la señal (`100% -> 80.4%` a `+1m`, `72.1%` a `+2m`, `56.5%` a `+3m`). Desplazar la ventana ORB (`09:31–09:46`, `09:33–09:48`, `09:30–09:48`) daña el edge aún más (`63.4%`, `16.4%`, `2.1%`). La frontera de Pareto real de `T` ofrece **tres puntos operativos distintos** (ver §3.1).
- **Canasta núcleo `T+R` anti-copy (`BASKET_AC_TR`)**: retiene **`60.2%`** (`+2.375 R/mes`, `t=3.94`, `78.3%` meses+, `MaxDD -11.02 R` vs `-12.95 R` original) con **`e±60s = 13.6%`**, **`x±60s = 7.9%`**, **`exactPx = 1.2%`**.
- **Canasta híbrida `T_hybrid_50NQ_50ES_ac + R_ac_ph_p2_1547`**: alcanza **`e±60s = 0.3%`**, **`x±60s = 14.4%`**, **`exactPx = 0.5%`**, y el **menor MaxDD de todas las canastas (`-10.15 R`)** con **`+2.159 R/mes` (`t=3.57`, retención `54.7%`)**.

---

## 3. Scorecard completo por módulo (`DESC`, `46` meses, `NQ`/`MNQ` y `ES`/`MES`)

### 3.1 Módulo `T` (`FtmOrb`) — Original vs Mejor Anti-Copy y Frontera de Pareto

| Variante | N ops | Ops/mes | Sum R `1x` | Neto R/op | R/mes | `t` m | % m+ | Sharpe | MaxDD R | Ret % | Sum R `adv` | MNQ `1x` | MNQ `adv` | `e±60s` | `x±60s` | `exactPx` | Jaccard | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`T_ORIG`** | 862.0 | 18.74 | +125.75 | +0.1459 | +2.734 | 4.07 | 63.0% | 1.87 | -11.34 | 100.0% | +120.05 | +120.82 | +115.12 | 100.0% | 100.0% | 100.0% | 1.000 | 1.000 |
| `T_exit_tgt40_1547` *(máx ret, exit mod)* | 862.0 | 18.74 | +119.96 | +0.1392 | +2.608 | 3.50 | 60.9% | 1.60 | -14.30 | **95.4%** | +114.26 | +115.03 | +109.33 | 100.0% | 46.5% | 100.0% | 0.858 | 0.899 |
| `T_exit_1547` *(exit clock)* | 862.0 | 18.74 | +118.75 | +0.1378 | +2.581 | 3.69 | 60.9% | 1.76 | -12.91 | **94.4%** | +113.05 | +113.82 | +108.12 | 100.0% | 62.5% | 100.0% | 0.965 | 0.988 |
| `T_tr2_d0_d5` *(2 tramos 50/50)* | 862.0 | 18.74 | +104.16 | +0.1208 | +2.264 | 3.55 | 65.2% | 1.62 | -13.89 | **82.8%** | +98.46 | +99.23 | +93.53 | 50.0% | 72.7% | 50.0% | 0.910 | 0.963 |
| `T_delay_1m` *(solo exec +1m)* | 862.0 | 18.74 | +101.14 | +0.1173 | +2.199 | 3.65 | 69.6% | 1.49 | -17.71 | **80.4%** | +95.44 | +96.21 | +90.51 | 100.0% | 62.9% | 1.4% | 0.900 | 0.923 |
| **`T_delay_2m`** *(0% e±60s, mejor edge)* | 862.0 | 18.74 | +90.65 | +0.1052 | +1.971 | 3.15 | 69.6% | 1.36 | -15.21 | **72.1%** | +84.95 | +85.73 | +80.02 | **0.0%** | 55.0% | **0.7%** | 0.857 | 0.906 |
| `T_orb_0932_0947` *(ORB desplazado)* | 828.0 | 18.00 | +83.91 | +0.1013 | +1.824 | 2.44 | 65.2% | 1.24 | -21.46 | 66.7% | +78.12 | +78.91 | +73.12 | 2.8% | 30.3% | 0.5% | 0.572 | 0.512 |
| `T_ac_d2_1547` *(+2m + 15:47)* | 862.0 | 18.74 | +81.55 | +0.0946 | +1.773 | 2.85 | 71.7% | 1.22 | -16.12 | 64.9% | +75.85 | +76.63 | +70.92 | **0.0%** | 25.9% | **0.7%** | 0.837 | 0.897 |
| **`T_ac_lim025fb_tgt40_1547`** *(BEST `<15%`)* | 861.0 | 18.72 | +64.52 | +0.0749 | +1.403 | 2.58 | 65.2% | 0.90 | -18.90 | 51.3% | +58.82 | +59.60 | +53.90 | **14.6%** | **9.3%** | **0.2%** | 0.703 | 0.749 |
| `T_xexec_ES` *(NQ sig -> ES exec)* | 862.0 | 18.74 | +53.97 | +0.0626 | +1.173 | 2.23 | 60.9% | 0.90 | -19.03 | 42.9% | +32.51 | +42.50\* | +21.03\* | 100.0% | 29.8% | **0.0%** | 0.717 | 0.778 |
| `T_hybrid_50NQ_50ES_ac` *(50/50 NQ+ES)* | 862.0 | 18.74 | +54.55 | +0.0633 | +1.186 | 2.30 | 69.6% | 0.91 | -14.92 | 43.4% | +40.96 | +46.35\* | +32.76\* | **0.0%** | 16.8% | **0.3%** | 0.716 | 0.879 |
| `T_xexec_ES_d2_1547` *(NQ->ES +2m +15:47)* | 862.0 | 18.74 | +27.55 | +0.0320 | +0.599 | 1.20 | 50.0% | 0.46 | -18.28 | 21.9% | +6.07 | +16.07\* | **-5.41\*** | **0.0%** | **7.8%** | **0.0%** | 0.691 | 0.758 |

\*Para `T_xexec_ES*`, la columna micro refleja `MES` (no `MNQ`). Para `T_hybrid_50NQ_50ES_ac`, 50% `MNQ` + 50% `MES`.

**Hallazgos clave en `T`:**
- **Separar señal de ejecución importa**: retrasar solo la **ejecución** `+1m` sobre la señal canónica `09:30–09:45` retiene **`80.4%`** (frente a `~50%` reportado al desplazar las barras del indicador en `fundedsync_bar_phase_shift_20261123`). A `+2m` retiene **`72.1%`** con `e±60s = 0.0%`.
- **Órdenes límite pullback (`limit_nofb`) destruyen `T`** por selección adversa: llenan solo en rupturas fallidas (`T_lim_orb025_t20 = 21.7%`, `T_lim_orb035_t30 = 13.1%`, `T_lim_orb050_t45 = 4.3%`). Con market fallback (`_fb`) la retención sube (`40–67%`), confirmando que el momentum de ruptura se pierde si se exige retroceso sin fallback.
- **Ventanas ORB alternativas**: `09:32–09:47` (`66.7%`, `corr=0.512`) y `09:30–09:42` (`55.7%`, `corr=0.552`) desacoplan notablemente la curva diaria (`~0.51–0.55`), mientras `09:33–09:48` (`16.4%`) y `09:30–09:48` (`2.1%`) colapsan.
- **Confirmación de `3m`/`4m`**: filtra la mitad de las operaciones y cae a `21.5%–31.8%` de retención.
- **Cross-execution `NQ -> ES/MES`**: solo retiene `42.9%` (`ES 1x`) y `21.9%` con `+2m + 15:47 ET`; bajo costo `MES adverso` se vuelve negativa (`-5.41 R`). La señal de `T` es más fuerte en Nasdaq que en S&P 500.

### 3.2 Módulo `R` (`AtrPhase`) — Original vs Mejor Anti-Copy y Pareto

| Variante | N ops | Ops/mes | Sum R `1x` | Neto R/op | R/mes | `t` m | % m+ | Sharpe | MaxDD R | Ret % | Sum R `adv` | MNQ `1x` | MNQ `adv` | `e±60s` | `x±60s` | `exactPx` | Jaccard | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`R_ORIG`** | 130.0 | 2.83 | +55.66 | +0.4282 | +1.210 | 4.38 | 78.3% | 2.23 | -6.04 | 100.0% | +55.19 | +55.25 | +54.78 | 100.0% | 100.0% | 100.0% | 1.000 | 1.000 |
| `R_stop_035atr` *(stop duro 0.35 ATR)* | 130.0 | 2.83 | +55.50 | +0.4270 | +1.207 | 4.07 | 76.1% | 1.84 | -4.70 | **99.7%** | +54.83 | +54.92 | +54.25 | 100.0% | 73.1% | 100.0% | 0.827 | 0.755 |
| `R_bar10_ph_p1` *(10m +1m)* | 144.0 | 3.13 | +52.99 | +0.3680 | +1.152 | 3.78 | 69.6% | 1.95 | -7.80 | **95.2%** | +52.46 | +52.53 | +52.00 | 48.6% | 79.2% | 0.7% | 0.719 | 0.811 |
| `R_bar07` *(velas 7m)* | 147.0 | 3.20 | +47.61 | +0.3239 | +1.035 | 3.34 | 63.0% | 1.75 | -7.82 | **85.5%** | +47.06 | +47.13 | +46.59 | **5.4%** | 65.3% | **2.0%** | 0.573 | 0.767 |
| `R_bar12` *(velas 12m)* | 131.0 | 2.85 | +46.64 | +0.3561 | +1.014 | 4.51 | 78.3% | 2.01 | **-3.29** | **83.8%** | +46.18 | +46.24 | +45.77 | 19.1% | 74.0% | 19.8% | 0.604 | 0.714 |
| `R_bar10_ph_p2` *(10m +2m)* | 146.0 | 3.17 | +45.34 | +0.3106 | +0.986 | 3.67 | 67.4% | 1.74 | -3.89 | **81.5%** | +44.80 | +44.88 | +44.34 | **0.7%** | 69.9% | **1.4%** | 0.609 | 0.698 |
| **`R_ac_ph_p2_1547`** *(BEST doble obj)* | 146.0 | 3.17 | +44.74 | +0.3065 | +0.973 | 3.40 | 63.0% | 1.71 | **-4.47** | **80.4%** | +44.20 | +44.28 | +43.74 | **0.7%** | **0.0%** | **1.4%** | 0.592 | 0.668 |
| `R_ac_b12_1547` *(12m + 15:47)* | 131.0 | 2.85 | +43.82 | +0.3345 | +0.953 | 4.10 | 73.9% | 1.90 | **-3.72** | 78.7% | +43.35 | +43.42 | +42.95 | 19.1% | **0.8%** | 19.8% | 0.586 | 0.691 |
| `R_ac_b11_1552` *(11m + 15:52)* | 138.0 | 3.00 | +40.39 | +0.2927 | +0.878 | 2.99 | 60.9% | 1.66 | -5.24 | 72.6% | +39.89 | +39.96 | +39.47 | **8.7%** | **0.0%** | **4.3%** | 0.589 | 0.627 |

**Hallazgos clave en `R`:**
- Coherente con `mecanismos_trz_20261212`: como el edge de `R` reside en el **lado del día** (`SENAL_DIA` + `DIRECCION` + filtro VWAP), **no depende del minuto exacto**.
- **`R_ac_ph_p2_1547`** es la implementación anti-copy más limpia del estudio: **`80.4%` retención**, **`0.7%` entrada ±60s**, **`0.0%` salida ±60s**, **`1.4%` precio exacto**, `MaxDD` reducido de `-6.04` a `-4.47 R`, prácticamente inmune al costo adverso (`+44.20 R`) y micro `MNQ` (`+44.28 R`).
- Alternativa ultra-robusta de `t` mensual: `R_ac_b12_1547` (`t=4.10`, `Sh=1.90`, `MaxDD=-3.72 R`, `78.7%` retención, `x±60s=0.8%`), aunque con `19.1%` de coincidencia de entrada (múltiplo común de 10m y 12m cada 60m). **Por eso `10m` con fase `+2m` (`R_ac_ph_p2_1547`) o `11m` coprimo (`R_ac_b11_1552`) evitan el solapamiento periódico en horas en punto.**

### 3.3 Módulo `N` (`NDayLong`) — Original vs Mejor Anti-Copy y Pareto

| Variante | N ops | Ops/mes | Sum R `1x` | Neto R/op | R/mes | `t` m | % m+ | Sharpe | MaxDD R | Ret % | Sum R `adv` | MNQ `1x` | `e±60s` | `x±60s` | `exactPx` | Jaccard | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`N_ORIG`** | 371.0 | 8.07 | +17.75 | +0.0478 | +0.386 | 2.88 | 60.9% | 0.88 | -3.70 | 100.0% | +16.26 | +16.47 | 100.0% | 100.0% | 100.0% | 1.000 | 1.000 |
| `N_delay_5m` | 371.0 | 8.07 | +20.13 | +0.0542 | +0.438 | 3.06 | 67.4% | 1.04 | -2.96 | **113.4%** | +18.64 | +18.84 | **0.0%** | 100.0% | **2.2%** | 0.966 | 0.974 |
| **`N_ac_d2_1547`** *(BEST sel.)* | 371.0 | 8.07 | +19.20 | +0.0518 | +0.417 | 2.80 | 65.2% | 0.98 | -3.30 | **108.2%** | +17.71 | +17.91 | **0.0%** | 56.9% | **3.2%** | 0.949 | 0.966 |
| `N_ac_d3_lim010fb_1547` | 334.0 | 7.26 | +17.64 | +0.0528 | +0.383 | 2.77 | 58.7% | 0.99 | -3.79 | **99.4%** | +16.28 | +16.46 | **0.0%** | 53.6% | **0.9%** | 0.840 | 0.907 |
| `N_ac_b6_1547` *(barras 6m + 15:47)* | 405.0 | 8.80 | +16.82 | +0.0415 | +0.366 | 2.22 | 60.9% | 0.86 | -4.26 | **94.8%** | +15.21 | +15.43 | 50.6% | **15.3%** | 15.8% | 0.917 | 0.949 |
| `N_ac_b7_1552` *(barras 7m + 15:52)* | 389.0 | 8.46 | +15.05 | +0.0387 | +0.327 | 2.11 | 56.5% | 0.81 | -3.37 | **84.8%** | +13.50 | +13.71 | 26.7% | **17.7%** | 11.1% | 0.915 | 0.916 |

Nota honesta: `N` tolera perfectamente demoras y barras no estándar (`85%–113%` retención), logrando `e±60s = 0.0%` con `+2m/+3m/+5m`. Sin embargo, **`N_ac_d2_1547` aún coincide `56.9%` en salidas** porque sus salidas `FAILED` / `VOLLOSS` se evalúan al mismo cierre de 1m. Para bajar también `x±60s` a `< 15–18%` hay que cambiar la grilla de confirmación de salida a barras `6m`/`7m` (coprimo) o sustituir `FAILED` por un stop ATR independiente.

### 3.4 Módulo `W` (`VwapCross`) — Original vs Mejor Anti-Copy

| Variante | N ops | Ops/mes | Sum R `1x` | Neto R/op | R/mes | `t` m | % m+ | Sharpe | MaxDD R | Ret % | Sum R `adv` | MNQ `1x` | `e±60s` | `x±60s` | `exactPx` | Jaccard | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`W_ORIG`** | 4692.0 | 102.00 | +34.88 | +0.0074 | +0.758 | 0.81 | 56.5% | 0.38 | -31.62 | 100.0% | **+0.92** | +5.54 | 100.0% | 100.0% | 100.0% | 1.000 | 1.000 |
| **`W_lim_atr010_t20_fb`** *(BEST sel.)* | 1577.0 | 34.28 | +70.90 | +0.0450 | +1.541 | 1.69 | 58.7% | 0.86 | -25.42 | **203.3%** | +59.38 | +60.94 | **7.9%** | 100.0% | **1.7%** | 0.892 | 0.886 |
| `W_delay_2m` | 2950.0 | 64.13 | +40.78 | +0.0138 | +0.886 | 0.97 | 54.3% | 0.45 | -36.52 | 116.9% | +19.11 | +22.06 | **0.0%** | 100.0% | **4.6%** | 0.978 | 0.967 |
| `W_ac_d2_1547` | 2950.0 | 64.13 | +36.37 | +0.0123 | +0.791 | 0.89 | 52.2% | 0.41 | -37.59 | 104.3% | +14.70 | +17.65 | **0.0%** | 91.6% | **4.6%** | 0.970 | 0.958 |
| `W_ac_b7_1552` *(barras 7m + 15:52)* | 2854.0 | 62.04 | +29.77 | +0.0104 | +0.647 | 0.91 | 54.3% | 0.35 | -22.98 | 85.3% | +9.08 | +11.89 | 23.7% | **17.9%** | 17.0% | **0.240** | **0.582** |

Nota honesta sobre `W_ORIG` y `W_struct_noreent_slope_b6_1547`:
- **`W_ORIG` tiene edge marginal (`t = 0.81`, `adverso = +0.92 R`)** porque genera `102 ops/mes` de churn intradiario contra el VWAP. Por eso el diagnóstico muestra **`Spearman(operaciones, R) = -0.833`**: **reducir entradas mejora el neto simplemente por menor fricción**.
- La variante estructural probada `W_struct_noreent_slope_b6_1547` (`allow_reentries=False`, `use_vwap_slope_filter=True`, `6m`) generó **`0` operaciones** (con `slope_lb = 20 // 6 = 3`, el filtro de pendiente rechaza el primer cruce matinal y al desactivar reentradas nunca vuelve a disparar). Se deja registrado explícitamente y no se oculta.

---

## 4. Canastas combinadas (`T+R+N+W` y núcleo `T+R`, `DESC`, `46` meses)

| Canasta | N ops | Ops/mes | Sum R `1x` | R/mes | `t` m | % m+ | Sharpe | MaxDD R | Ret % | Sum R `adv` | Micro `1x` | Micro `adv` | `e±60s` | `x±60s` | `exactPx` | Jaccard | Corr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`BASKET_ORIG_TRNW`** | 6055.0 | 131.63 | +234.03 | +5.088 | 4.25 | 71.7% | 1.73 | -20.62 | 100.0% | +192.42 | +198.08 | +156.47 | 100.0% | 100.0% | 100.0% | 1.000 | 1.000 |
| **`BASKET_AC_TRNW`** *(best 4 mods)* | 2955.0 | 64.24 | +199.36 | +4.334 | 3.96 | 67.4% | 1.52 | -21.33 | **85.2%** | +180.12 | +182.73 | +163.49 | **10.0%** | 63.8% | **2.3%** | 0.880 | 0.861 |
| `BASKET_AC_TRNW_Wstruct` *(sin W)* | 1378.0 | 29.96 | +128.46 | +2.793 | 4.21 | 73.9% | 1.46 | **-11.48** | 54.9% | +120.74 | +121.79 | +114.07 | **10.7%** | 22.3% | **2.7%** | **0.345** | **0.619** |
| **`BASKET_ORIG_TR`** *(núcleo)* | 992.0 | 21.57 | +181.41 | +3.944 | 5.01 | 73.9% | 2.35 | -12.95 | 100.0% | +175.23 | +176.07 | +169.90 | 100.0% | 100.0% | 100.0% | 1.000 | 1.000 |
| **`BASKET_AC_TR`** *(núcleo AC)* | 1007.0 | 21.89 | +109.26 | +2.375 | 3.94 | **78.3%** | 1.35 | **-11.02** | 60.2% | +103.03 | +103.88 | +97.64 | **13.6%** | **7.9%** | **1.2%** | 0.727 | 0.788 |
| `BASKET_AC_TR_HYBRID` *(50%NQ+50%ES)* | 1008.0 | 21.91 | +99.29 | +2.159 | 3.57 | 71.7% | 1.38 | **-10.15** | 54.7% | +85.17 | +90.62 | +76.50 | **0.3%** | **14.4%** | **0.5%** | 0.730 | 0.869 |
| `BASKET_AC_TR_ES` *(T en ES + R)* | 1008.0 | 21.91 | +72.29 | +1.572 | 2.63 | 65.2% | 1.01 | -11.23 | 39.8% | +50.28 | +60.35 | +38.33 | **0.3%** | **6.6%** | **0.2%** | 0.713 | 0.780 |

Nota clave sobre `BASKET_AC_TRNW`: **en costo `MNQ adverso` supera a la canasta original (`+163.49 R` vs `+156.47 R`)** porque reduce el churn de `W` de `102` a `34` ops/mes.

---

## 5. Diagnósticos K55 / K56 (verbatim desde `RESULTADO.json`)

- **Módulo `T` (`T_ac_lim025fb_tgt40_1547`)**:
  - `Diagnóstico de grilla: 43 variantes; operaciones por celda 361/862/1724 (mín/mediana/máx); 0 celdas casi vacías (< 129 op.); número efectivo de variantes 2.74; perillas inertes: ninguna; Spearman(operaciones, R) 0.061.`
  - `Episodios: media +0.075 (n 861); sin los 3 peores meses +0.100; sin los 3 mejores +0.050; peores {'2025-02': -6.33, '2021-01': -5.43, '2021-11': -4.4}; mejores {'2022-03': 7.07, '2020-09': 8.47, '2022-07': 8.92}.`
  - `Frecuencia: 18.72 ops/mes, +1.403 R/mes (+0.075 R/op), t mensual 2.58, 65 % de meses positivos, 46 meses`
- **Módulo `R` (`R_ac_ph_p2_1547`)**:
  - `Diagnóstico de grilla: 33 variantes; operaciones por celda 21/131/147 (mín/mediana/máx); 1 celdas casi vacías (< 30 op.); número efectivo de variantes 2.1; perillas inertes: ninguna; Spearman(operaciones, R) -0.379.`
  - `Episodios: media +0.306 (n 146); sin los 3 peores meses +0.393; sin los 3 mejores +0.222; peores {'2025-04': -3.5, '2023-12': -2.55, '2023-07': -1.9}; mejores {'2023-05': 4.23, '2023-08': 4.49, '2021-01': 6.46}.`
  - `Frecuencia: 3.17 ops/mes, +0.973 R/mes (+0.306 R/op), t mensual 3.40, 63 % de meses positivos, 46 meses`
- **Módulo `N` (`N_ac_d2_1547`)**:
  - `Diagnóstico de grilla: 21 variantes; operaciones por celda 62/371/405 (mín/mediana/máx); 0 celdas casi vacías (< 56 op.); número efectivo de variantes 1.37; perillas inertes: ninguna; Spearman(operaciones, R) -0.26.`
  - `Episodios: media +0.052 (n 371); sin los 3 peores meses +0.069; sin los 3 mejores +0.033; peores {'2024-05': -1.49, '2020-01': -1.43, '2021-09': -1.06}; mejores {'2024-01': 2.43, '2024-12': 2.45, '2023-05': 3.06}.`
  - `Frecuencia: 8.07 ops/mes, +0.417 R/mes (+0.052 R/op), t mensual 2.80, 65 % de meses positivos, 46 meses`
- **Módulo `W` (`W_lim_atr010_t20_fb`)**:
  - `Diagnóstico de grilla: 17 variantes; operaciones por celda 1577/3065/4692 (mín/mediana/máx); 0 celdas casi vacías (< 460 op.); número efectivo de variantes 1.64; perillas inertes: ninguna; Spearman(operaciones, R) -0.833.`
  - `Episodios: media +0.045 (n 1577); sin los 3 peores meses +0.069; sin los 3 mejores +0.017; peores {'2022-05': -13.65, '2022-06': -9.51, '2020-09': -7.52}; mejores {'2025-04': 12.11, '2023-03': 16.67, '2020-03': 16.86}.`
  - `Frecuencia: 34.28 ops/mes, +1.541 R/mes (+0.045 R/op), t mensual 1.69, 59 % de meses positivos, 46 meses`
- **Canasta núcleo `BASKET_AC_TR` (`T_ac_lim025fb_tgt40_1547 + R_ac_ph_p2_1547`)**:
  - `Episodios: media +0.109 (n 1007); sin los 3 peores meses +0.134; sin los 3 mejores +0.082; peores {'2021-11': -5.81, '2023-07': -5.52, '2020-10': -5.06}; mejores {'2020-09': 10.34, '2022-07': 10.46, '2023-08': 11.06}.`
  - `Frecuencia: 21.89 ops/mes, +2.375 R/mes (+0.109 R/op), t mensual 3.94, 78 % de meses positivos, 46 meses`
- **Canasta `BASKET_AC_TRNW`**:
  - `Episodios: media +0.067 (n 2955); sin los 3 peores meses +0.081; sin los 3 mejores +0.051; peores {'2022-05': -9.01, '2025-02': -7.27, '2021-09': -7.19}; mejores {'2023-03': 19.45, '2020-03': 20.07, '2022-07': 20.63}.`
  - `Frecuencia: 64.24 ops/mes, +4.334 R/mes (+0.067 R/op), t mensual 3.96, 67 % de meses positivos, 46 meses`

---

## 6. Especificación técnica C# para NinjaTrader 8 (blueprint — sin código del vendedor)

Esta sección describe únicamente los **cambios arquitectónicos** a aplicar en una estrategia propia de NT8 (no modifica `nt8/strategies/instaladas_nt8/EdgeLabTRZ.cs` ni copia código fuente del proveedor):

1. **Separación señal vs ejecución (capa `OrderExecutionAdapter`)**:
   - Mantener el reloj y cálculo de indicadores de señal en un stream interno canónico (`BarsInProgress = 1` en `1m`), y desacoplar el envío real de órdenes mediante una máquina de estados de orden pendiente con:
     - `int EntryDelayMinutes` (`0..15`): encola la orden de mercado tras `N` cierres de vela `1m` posteriores a la señal (misma sesión).
     - `double LimitOffsetOrbFrac` / `double LimitOffsetAtrFrac` + `int LimitTimeoutMinutes` + `bool FallbackToMarketOnTimeout`: coloca una orden límite pasiva `refPrice - side * offset`, cancela al expirar `LimitTimeoutMinutes` y envía `Market` solo si `FallbackToMarketOnTimeout == true` (crucial para `T`: jamás usar `limit` sin fallback).
     - `bool UseTwoTrancheEntry` + `int Tranche2DelayMinutes` (o `Tranche2LimitOffset`): divide `qty` en 2 tramos independientes con tags únicos (`TR1`, `TR2`) y stops/targets acoplados al fill real de cada tramo.
2. **Agregador HTF causal con fase configurable (para `R`, `N`, `W`)**:
   - En lugar de depender de una serie secundaria fija `10m` del chart, agregar en línea desde `1m` usando `bucket = floor((sessionMinuteFrom1700CT - BarPhaseShiftMinutes) / BarPeriodMinutes)`.
   - Exponer `[NinjaScriptProperty] int R_BarMinutes = 10`, `int R_BarPhaseMinutes = 2` (o `11` min coprimo, `phase = 0`).
   - Disparar actualización de `EMA(21)`, Wilder `ATR(14)`, oscilador suavizado y filtro VWAP **únicamente** en el cierre real de cada bucket (sin look-ahead).
3. **Perturbación de salida y gestión (para `T`, `R`, `N`)**:
   - Reemplazar las horas fijas `15:30 ET` / `16:00 ET` por `[NinjaScriptProperty] int HardExitMinuteET = 947` (`15:47 ET`; o rango configurable por cuenta prop, p. ej. `943..953`).
   - Exponer `bool DisableConditional1530Exit = true` y `double TargetRMultiplierOverride = 4.0` (para `T` anti-copy `<15%`).
   - Para `R` / `N`: mantener salida de emergencia/reversión sobre la grilla desfasada (p. ej. `6m`/`7m` en `N` si se busca `x±60s < 18%`).
4. **Riesgo normalizado (`R`-sizing) y modo híbrido `NQ + ES`**:
   - Calcular `riskPts = |fillPrice - initialStopPrice|` **antes** de activar cualquier breakeven/step-lock y persistirlo en una variable de posición (`_initialRiskPts`) para no dividir por cero en logs o trailing.
   - Opcional (baja sincronización extrema): suscribir `ES`/`MES` como serie de ejecución secundaria (`AddDataSeries("MES ...", 1m)`) manteniendo la señal en `NQ`; escalar stop/target usando el `ORB15` propio de `ES` (advertencia: bajo costo `MES adverso` + `+2m`, reservar para cartera híbrida `50/50`, no reemplazo 100%).
5. **Telemetría de auditoría anti-copy en vivo**:
   - Registrar en CSV por operación: `account_id`, `module`, `signal_close_utc`, `submit_utc`, `fill_utc`, `fill_px`, `exit_utc`, `exit_px`, `initial_risk_pts`, `variant_seed` — y verificar fuera de línea que `e±60s` y `x±60s` contra el perfil base permanezcan `< 15%`.

## 7. Recomendación operativa

1. **Despliegue inmediato de bajo riesgo**: **`R_ac_ph_p2_1547`** (`10m` fase `+2m`, cierre `15:47 ET`). Cumple ambos objetivos cuantitativos (`80.4%` retención, `0.7%`/`0.0%` sync) y baja `MaxDD`.
2. **Módulo `T` según tolerancia al detector**:
   - Si se exige **`< 15%` en entrada Y salida**: **`T_ac_lim025fb_tgt40_1547`** (`51.3%` retención, `t=2.58`, `14.6%`/`9.3%` sync, `0.2%` exactPx).
   - Si el detector prioriza entrada (`e±60s = 0%`) y se quiere preservar más edge: **`T_delay_2m`** (`72.1%` retención, `t=3.15`) o **`T_ac_d2_1547`** (`64.9%`, `x±60s=25.9%`).
3. **Módulo `N`**: **`N_ac_d2_1547`** (`108.2%` retención, `e±60s=0.0%`); si además se requiere bajar `x±60s < 18%`, usar **`N_ac_b7_1552`** (`84.8%` retención).
4. **Módulo `W`**: **no desplegar `W_ORIG`** como motor standalone (`t=0.81`, `adverso=+0.92 R`). Si se mantiene, reemplazarlo por `W_lim_atr010_t20_fb` (`34 ops/mes`, `t=1.69`, `adv=+59.38 R`), aunque su ganancia viene sobre todo de reducir over-trading y su `x±60s` sigue en `100%` (requiere además adelantar salida a `15:47` o barras coprimas `7m`).
5. **Siguiente validación**: congelar **`R_ac_ph_p2_1547` + `T_ac_lim025fb_tgt40_1547` (y `T_delay_2m`)** en forward limpio (`PAPER`/simulador NT8) antes de abrir `REP` o `HOLDOUT`.
