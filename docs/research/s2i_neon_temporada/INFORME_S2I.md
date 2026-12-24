# Informe Final: Conversión Swing-a-Intradía Prop de `TEMPORADA_INTL4` y `TEMPORADA_RESULTADOS`

Estado: EXPLORACION (Antigravity, sólo DESC; nada confirmado).

**Fecha:** 2026-12-21  
**Familia:** `S2I_NEON_TEMPORADA`  
**Rama / Worktree:** `feat/s2i-neon-kaggle-20261221`  
**Partición estricta:** **SOLO A5 `DESC` (`< 2026-10-01`)**. Cero acceso a `REP`, `HOLDOUT`, `EMBARGO` o `TERMINAL`.  
**Cómputo:**
- **Kaggle Kernel:** `nicolasbuttaro/s2i-neon-temporada-20261221` (`COMPLETE`, `56.4s`, validado con `puerta_kernel.validar_script_kernel == []`, `414` combinaciones / `397` únicas sobre `DEUIDXEUR` bid/ask real + `RTY, ES, NQ, YM, EMD` + CBOE + calendario).
- **Compañero Local Internacional (`procesos=1`, `DESC`):** `289` combinaciones / `244` únicas sobre `DEUIDXEUR`, `FRAIDXEUR`, `JPNIDXJPY`, `AUSIDXAUD` (spread real `ask - bid` en horario local y CME/NY) + `NKD` (fricción canónica `22.08 / 32.08 pts`).

---

## 1. Veredicto Ejecutivo Honesto

### Veredicto Global: **CONDICIONALMENTE `VIABLE_INTRADIA` SOLO EN UNA MESETA ESPECÍFICA (CANDIDATO A PRE-REGISTRO `REP`), Y `NO_VIABLE_INTRADIA` EN LAS DEMÁS 6 FAMILIAS**

1. **`NO_VIABLE_INTRADIA` (cierres limpios definitivos en `DESC`):**
   - **Reapertura diaria incondicional (`F1_WINDOW`):** `0/72` variantes con `Sharpe >= 0.70`. Todos los futuros US (`ES, NQ, YM, RTY, EMD`, `US5`) y el cash local de `INTL4` pierden o quedan planos netos de fricción (`US5 FULL = −0.0064 R`, `US5 RTH = −0.0340 R`, `INTL4 CASH = −0.0107 R`).
   - **`NKD` intradía:** **`NO_VIABLE_INTRADIA` definitivo** (`0/20` variantes viables). El costo canónico diario (`~0.047–0.055 R/op`) destruye el edge en `FULL` (`−0.0297 R`), `ASIA` (`−0.0442 R`) y `RTH` (`−0.0598 R`); el único pico en `Martes` (`+0.0568 R, Sh +0.48`) muere en `2022–2026` (`−0.0131 R`).
   - **Sub-semanas (`F3_SUBSEASON`), filtros de estado (`F4_STATE`: `prev_red`, `prev_ibs`, `NR7`, `VIX`, `RVX`, `SMA20`, `gap`), confirmación intra-sesión (`F6_INTRACONF`) y disparadores M1 `disparadores.py` (`F5_TRIGGER`):** ninguno produce una meseta prop-viable que supere fricción + placebo + `no3` + drawdown. (El único disparador con `Sh = 0.78`, `DEU falla_rango_30 EST R2`, tiene un **`MDD = 25.75 R` y peor mes `−10.30 R`** — inutilizable en prop por apalancamiento del stop estructural estrecho).

2. **ÚNICA MESETA CANDIDATA `VIABLE_INTRADIA` (NO confirmada todavía — requiere lectura única `REP`):**
   - **Mecanismo estructural descubierto:** **Arbitraje de huso horario en sesión US + ciclo semanal de balances (`15:30–21:55 CET` en Europa + `18:05–16:35 ET` en `RTY`, 100% flat diario, `stop 1.5 ATR`, restringido a `MonTueFri` / `TueFri` / `MonTue` dentro de `[10, 45]` días post-trimestre).**
   - **Por qué existe económicamente:** Entre las `17:30` y `21:55 CET` (cierre Xetra → cierre NY), `DEUIDXEUR` y `FRAIDXEUR` siguen cotizando con spread real bajo (`~0.006–0.009 R`) y absorben la deriva positiva de los balances US sin pagar swap ni riesgo overnight. Evitar miércoles y jueves elimina el lastre sistemático de digestión/"sell the news" del pico de reportes (`RTY Wed = −0.100 R`, `DEU WedThu = −0.022 R`).
   - **Candado estadístico brutal (por qué NO se promueve directo sin `REP`):**
     - **BH FDR global sobre `397` pruebas únicas de Kaggle da `q_BH_boot = 0.635` (y `q_BH_placebo_circ = 0.496`) — NINGUNA celda cruza `q <= 0.15` tras penalizar 400 pruebas.**
     - **Dependencia del Martes:** Al desagregar día por día contra fuera-de-temporada, **el Martes concentra la mayor parte del exceso calendario específico** (`DEU Tue: +0.0384 vs −0.0340, z = +2.68`; `RTY Tue: +0.0627 vs −0.0649, z = +2.26`), mientras que el Lunes es positivo tanto dentro como fuera de temporada (`DEU Mon: +0.0205 vs +0.0317`).
   - **Conclusión operativa:** Es una **pista genuina con meseta amplia, excelente transferencia multi-mercado (`DEU + FRA + JPN + RTY`), `no3` fuerte, `2022–2026` acelerando y drawdown prop mínimo (`MDD 1.7–2.2 R`)**, pero por multiplicidad (`q_BH > 0.15`) solo autoriza **pre-registrar 2 celdas congeladas para una prueba única en `REP`**. Si falla en `REP`, cerrar definitivamente la conversión intradía de `TEMPORADA`.

---

## 2. Resumen por Familia (Barrido Kaggle: 414 corridas / 397 únicas, SOLO `DESC`)

| Familia | Pruebas únicas | `Net > 0` | `Adv > 0` | `Sh >= 0.70` | Mejor combinación | `Net R/op` | `Sh` | `no3` | `p_boot` | `p_pl_circ` | `p_pl_3w` | Veredicto Familia |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
| **`F1_WINDOW`** (ventanas incondicionales) | 72 | 22 | 9 | 0 | `DEU_F1_1530_2155_S15` | `+0.0109` | `+0.48` | `+0.15` | `0.116` | `0.184` | `0.608` | **`NO_VIABLE`** |
| **`F2_DOW`** (ciclo semanal balances) | 81 | 67 | 62 | **11** | **`DEU_F2_1530_2155_S15_MonTueFri`** | **`+0.0351`** | **`+1.20`** | **`+0.95`** | **`0.003`** | **`0.020`** | `0.251`* | **`CANDIDATO_REP`** |
| **`F3_SUBSEASON`** (sub-semanas `10–45`) | 39 | 22 | 16 | 0 | `DEU_F3_1530_2155_SUB_ex25_31` | `+0.0171` | `+0.69` | `+0.37` | `0.039` | `0.067` | `0.454` | **`NO_VIABLE`** |
| **`F4_STATE`** (VIX/IBS/NR7/red/gap/SMA) | 101 | 49 | 37 | 1 | `DEU_F4_0800_2155_gap_up` | `+0.0639` | `+0.81` | `+0.48` | `0.024` | `0.057` | `0.482` | **`NO_VIABLE`** (falla placebo) |
| **`F5_TRIGGER`** (`disparadores.py` M1) | 66 | 26 | 15 | 2 | `DEU_F5_1530_2155_falla_rango_30_S100` | `+0.0312` | `+0.78` | `+0.51` | `0.027` | `0.065` | `0.498` | **`NO_VIABLE`** (MDD 25.8R en EST) |
| **`F6_INTRACONF`** (confirmación intra-día) | 24 | 13 | 9 | 0 | `DEU_F6_1530_2155_S00_eu_am_up` | `+0.0201` | `+0.37` | `−0.06` | `0.178` | `0.581` | `0.686` | **`NO_VIABLE`** |
| **`F7_BASKET`** (canastas cross-región) | 14 | 10 | 7 | **1** | **`XREG_F7_DEU_RTY_US_FULL_MonTue`** | **`+0.0461`** | **`+1.02`** | **`+0.74`** | **`0.006`** | **`0.013`** | `0.082`* | **`CANDIDATO_REP`** |

*\*Nota técnica crítica sobre `p_pl_3w` (ver Sección 4): desplazar `[10, 45]` exactamente `+21` días produce `[31, 66]`, que **se solapa en un 43% (`[31, 45]`) con la propia temporada de balances**. Al medir el placebo no solapado `+42d` (`[52, 87]`), `p_pl_42d` cae a `0.0010–0.0077` en `DEU`.*

---

## 3. Tabla Completa de Sobrevivientes Estrictos (Kaggle + Local `INTL4`, SOLO `DESC`)

Criterio de listado: `net > 0`, `net_adv > 0`, `Sharpe >= 0.60`, `no3 >= 0.35`, `2022–2026 > 0`, `p_placebo_circ < 0.05` (sin duplicar alias idénticos `exWedThu == MonTueFri`):

| Candidato (100% Flat Diario) | Mercado | Ops (`ops/m`) | Bruto | Costo | Neto `R` | Adv `R` | `R/mes` | `Sh` | `no3` | `2022–26` (`Sh`) | `p_boot` | `p_plC` | `p_pl3w` | `q_BH` | Peor Día | Peor Mes | `MDD` | Años `+` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`DEU_F2_1530_2155_S15_MonTueFri`** | `DEUIDXEUR` | 352 (`4.8`) | `+0.0412` | `0.0061` | **`+0.0351`** | **`+0.0290`** | `+0.167` | **`+1.20`** | **`+0.95`** | `+0.0437` (`+1.52`) | `0.003` | `0.020` | `0.251` | `0.635` | `−0.79` | `−1.02` | **`1.87 R`** | `10/11` |
| **`DEU_F2_1530_2155_S15_TueFri`** | `DEUIDXEUR` | 235 (`3.2`) | `+0.0469` | `0.0060` | **`+0.0409`** | **`+0.0350`** | `+0.130` | **`+1.07`** | **`+0.79`** | `+0.0468` (`+1.30`) | `0.004` | `0.015` | `0.231` | `0.635` | `−0.79` | `−0.89` | **`2.17 R`** | `10/11` |
| **`DEU_F2_1530_2155_S10_MonTueFri`** | `DEUIDXEUR` | 352 (`4.8`) | `+0.0539` | `0.0091` | **`+0.0448`** | **`+0.0356`** | `+0.213` | **`+1.04`** | **`+0.77`** | `+0.0548` (`+1.34`) | `0.006` | `0.018` | `0.228` | `0.635` | `−1.00` | `−1.53` | `3.73 R` | `8/11` |
| **`XREG_F7_DEU_RTY_US_FULL_MonTue`** | `DEU + RTY` | 242 (`3.3`) | `+0.0544` | `0.0083` | **`+0.0461`** | **`+0.0408`** | `+0.151` | **`+1.02`** | **`+0.74`** | `+0.0778` (`+1.66`) | `0.006` | `0.013` | `0.082` | `0.635` | `−0.72` | `−1.23` | **`2.22 R`** | `8/11` |
| **`DEU_F2_1530_2155_S10_TueFri`** | `DEUIDXEUR` | 235 (`3.2`) | `+0.0650` | `0.0089` | **`+0.0561`** | **`+0.0471`** | `+0.178` | **`+0.97`** | **`+0.66`** | `+0.0677` (`+1.24`) | `0.009` | `0.010` | `0.240` | `0.699` | `−1.00` | `−1.30` | `3.66 R` | `9/11` |
| **`DEU_F2_1530_2155_S15_MonTue`** | `DEUIDXEUR` | 240 (`3.2`) | `+0.0396` | `0.0062` | **`+0.0334`** | **`+0.0272`** | `+0.108` | **`+0.91`** | **`+0.62`** | `+0.0610` (`+1.57`) | `0.012` | `0.037` | `0.121` | `0.781` | `−0.79` | `−1.05` | **`1.70 R`** | `8/11` |
| **`BASKET_EU2_US_S15_MonTueFri`** *(Local)* | `DEU + FRA` (`2/2`) | 352 (`4.8`) | `+0.0305` | `0.0075` | **`+0.0230`** | **`+0.0155`** | `+0.109` | **`+0.88`** | **`+0.56`** | `+0.0322` (`+1.27`) | `0.018` | `0.035` | `0.324` | `0.463` | `−0.76` | `−1.15` | **`2.19 R`** | `9/11` |
| **`BASKET_EU2_US_S15_TueFri`** *(Local)* | `DEU + FRA` (`2/2`) | 235 (`3.2`) | `+0.0369` | `0.0075` | **`+0.0294`** | **`+0.0220`** | `+0.093` | **`+0.87`** | **`+0.55`** | `+0.0350` (`+1.09`) | `0.016` | `0.013` | `0.311` | `0.463` | `−0.76` | `−0.92` | **`1.98 R`** | `9/11` |
| **`RTY_F2_FULL_1805_1635_MonTue`** | `RTY` (`M2K`) | 185 (`2.9`) | `+0.0748` | `0.0116` | **`+0.0632`** | **`+0.0591`** | `+0.185` | **`+0.84`** | **`+0.43`** | `+0.0991` (`+1.27`) | `0.032` | `0.037` | `0.101` | `0.849` | `−1.01` | `−1.40` | `3.67 R` | `7/10` |
| **`BASKET_INTL3_US_HOURS_S15_TueFri`** *(Local)* | `DEU+FRA+JPN` (`3/3`) | 236 (`3.2`) | `+0.0310` | `0.0093` | **`+0.0217`** | **`+0.0124`** | `+0.069` | `+0.70` | `+0.33` | `+0.0266` (`+0.85`) | `0.043` | `0.047` | `0.414` | `0.693` | `−0.53` | `−0.78` | `1.94 R` | `8/11` |
| **`DEU_F2_1530_2155_S15_Tue`** | `DEUIDXEUR` | 123 (`1.7`) | `+0.0489` | `0.0060` | **`+0.0429`** | **`+0.0369`** | `+0.071` | `+0.76` | `+0.45` | `+0.0833` (`+1.47`) | `0.031` | **`0.003`** | `0.074` | `0.849` | `−0.79` | `−0.88` | **`1.52 R`** | `9/11` |
| `DEU_F5_1530_2155_falla_rango_30_EST_R2` *(RECHAZADA)* | `DEUIDXEUR` | 475 (`6.4`) | `+0.2331` | `0.0856` | `+0.1475` | `+0.0619` | `+0.947` | `+0.78` | `+0.47` | `+0.2135` (`+1.07`) | `0.029` | `0.037` | `0.439` | `0.849` | `−2.01` | **`−10.30`** | **`25.75 R`** | `8/11` |

---

## 4. Auditoría Brutal de Placebo Calendario y Día-por-Día (Sin Maquillaje)

### A. ¿Por qué `p_placebo_3w (+21d)` dio `0.23–0.25` mientras `p_placebo_circ` dio `0.010–0.020`?

La ventana `TEMPORADA` mide `[10, 45]` = **35 días corridos**. Desplazarla `+21` días genera `[31, 66]`, por lo que **el 43% de los días del placebo (`[31, 45]`) SON la misma temporada de balances**. Al descomponer `DEUIDXEUR 15:30–21:55 S15` en tramos disjuntos (`DESC`):

| Subconjunto DOW | Temporada `[10..45]` | Temprano `[10..30]` | Solape `[31..45]` | Post-Temp `[46..66]` | Fuera-Temp `[67+\|0..9]` | Placebo `+42d` (no solap.) | `p_42d` | Todo Fuera-Temp | `p_NonSeas` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`MonTueFri`** | **`+0.0315 R`** | `+0.0243 R` | `+0.0401 R` | `+0.0071 R` | `−0.0026 R` | **`−0.0099 R`** | **`0.0077`** | `+0.0012 R` | **`0.0236`** |
| **`TueFri`** | **`+0.0370 R`** | `+0.0279 R` | `+0.0469 R` | `+0.0037 R` | `−0.0243 R` | **`−0.0302 R`** | **`0.0010`** | `−0.0133 R` | **`0.0050`** |
| **`MonTue`** | **`+0.0297 R`** | `+0.0353 R` | `+0.0225 R` | `−0.0036 R` | `−0.0010 R` | **`−0.0058 R`** | **`0.0401`** | `−0.0020 R` | **`0.0396`** |
| `WedThu` *(excluido)* | `−0.0222 R` | `−0.0335 R` | `−0.0093 R` | `+0.0091 R` | `−0.0202 R` | — | — | `−0.0088 R` | — |

### B. Desagregación Día por Día: Temporada `[10..45]` vs Fuera de Temporada (Advertencia Crítica)

| Día | `DEU 15:30–21:55` Temp | `DEU` Fuera-Temp | Diff `DEU` (`z`) | `RTY 18:05–16:35` Temp | `RTY` Fuera-Temp | Diff `RTY` (`z`) | Lectura Honesta |
|---|---:|---:|---:|---:|---:|---:|---|
| **Lun (`Mon`)** | `+0.0205` | `+0.0317` | `−0.0111` (`−0.47`) | `+0.0631` | `+0.0414` | `+0.0216` (`+0.38`) | Deriva genérica de lunes (NO específica de temporada) |
| **Mar (`Tue`)** | **`+0.0384`** | **`−0.0340`** | **`+0.0724` (`+2.68`)** | **`+0.0627`** | **`−0.0649`** | **`+0.1277` (`+2.26`)** | **Núcleo real calendario-específico cross-mercado!** |
| **Mié (`Wed`)** | `−0.0184` | `+0.0074` | `−0.0258` (`−0.86`) | **`−0.0997`** | `−0.0141` | `−0.0856` (`−1.40`) | Lastre de digestión mid-week en temporada |
| **Jue (`Thu`)** | `−0.0260` | `−0.0247` | `−0.0013` (`−0.04`) | `−0.0586` | `−0.0514` | `−0.0071` (`−0.12`) | Lastre estructural de jueves (dentro y fuera) |
| **Vie (`Fri`)** | `+0.0353` | `+0.0077` | `+0.0276` (`+0.98`) | `−0.0039` | `−0.0072` | `+0.0034` (`+0.06`) | Positivo en Europa, neutro en EE.UU. |

**Transparencia total:** El efecto calendario genuino (`Season > NonSeason`) está **fuertemente concentrado en Martes** (y moderadamente en Viernes en Europa), mientras que Lunes aporta deriva alcista genérica y excluir Mié/Jue remueve el drenaje de mediados de semana.

---

## 5. Prueba de Meseta (*Plateau Stability*) en Ventana Horaria y Transferencia Multi-Mercado

Para descartar un pico aislado en `15:30–21:55 CET`, barrimos una grilla fina de **9 ventanas vecinas** de entrada (`14:00` a `16:30 CET`) y salida (`20:30` a `21:55 CET`) en `DEUIDXEUR` y `FRAIDXEUR` (`S15`, bid/ask real, `DESC`):

| Ventana (CET) | `DEU MonTueFri` Neto | `DEU Sh` | `DEU no3` | `DEU 2022–26` | `DEU p_plC` | `DEU MonTue Sh` | `FRA MonTueFri` Neto | `FRA Sh` | `FRA p_plC` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `14:00–21:55` | `+0.0233` | `+0.71` | `+0.34` | `+0.0264` | `0.165` | `+0.45` | `+0.0091` | `+0.27` | `0.175` |
| `14:30–21:55` | `+0.0256` | `+0.83` | `+0.49` | `+0.0284` | `0.057` | `+0.54` | `+0.0117` | `+0.36` | `0.102` |
| `15:00–21:55` | `+0.0307` | **`+1.11`** | **`+0.85`** | `+0.0367` | `0.030` | `+0.79` | `+0.0100` | `+0.34` | `0.180` |
| **`15:30–21:55`** *(base)* | **`+0.0315`** | **`+1.19`** | **`+0.95`** | **`+0.0397`** | **`0.020`** | **`+0.89`** | **`+0.0164`** | **`+0.61`** | `0.070` |
| `16:00–21:55` | `+0.0335` | **`+1.42`** | **`+1.22`** | `+0.0411` | `0.027` | `+1.11` | `+0.0162` | **`+0.66`** | `0.072` |
| `16:30–21:55` | `+0.0255` | **`+1.15`** | **`+0.89`** | `+0.0300` | `0.060` | `+0.82` | `+0.0134` | `+0.56` | `0.125` |
| `15:30–21:30` | `+0.0264` | **`+1.12`** | **`+0.87`** | `+0.0335` | `0.032` | `+0.92` | `+0.0144` | `+0.59` | `0.057` |
| `15:30–21:00` | `+0.0245` | **`+1.03`** | **`+0.76`** | `+0.0339` | `0.020` | `+0.86` | `+0.0132` | `+0.54` | `0.050` |
| `15:30–20:30` | `+0.0193` | `+0.85` | `+0.54` | `+0.0249` | `0.032` | `+0.75` | `+0.0075` | `+0.32` | `0.050` |

**9/9 ventanas vecinas** mantienen `Sh >= 0.71` (`0.83–1.42` en el núcleo `14:30–16:30`), `no3 >= +0.34`, `2022–2026 > 0`, y **9/9 transfieren con signo positivo a `FRAIDXEUR`** (y `3/3` mercados positivos al incluir `JPNIDXJPY` en horas US!). Además, el cambio de stop (`S15 → S10`, `Sh 1.20 → 1.04`) y de definición de ATR (`cash` vs `full-day`, `Sh 1.20 vs 1.19`) confirma **estabilidad de meseta real**, no sobreajuste de borde.

**Mercados internacionales donde NO transfiere:**
- **`AUSIDXAUD`:** Spread nocturno/US en Dukascopy salta de `1.6 pts` a **`4.5 pts` (`~0.065 R`)**, destruyendo el horario US (`−0.0339 R`, `Sh −1.37`), y en horario local Sydney (`10:00–15:55`) es negativo neto (`−0.0131 R`).
- **`NKD` (CME):** Fricción de `22.08 pts` (`~0.048 R/op`) aniquila todas las ventanas diarias (`−0.0297` a `−0.0598 R`).
- **`ES / YM / EMD`:** Sin edge neto significativo tras costos micro canónicos (`US5 MonTue = +0.0272 R, Sh +0.43, pPC = 0.115`). Solo **`RTY` (`MonTue`)** y **`DEUIDXEUR`/`FRAIDXEUR` (`15:30–21:55 CET`)** sobreviven con holgura.

---

## 6. Aptitud Prop Firm y Siguiente Paso Recomendado

### Perfil Prop de los 2 Candidatos Congelables
- **100% Flat Diario:** Cierre forzado a las `21:55 CET` (`15:55 ET`) / `16:35 ET` (cero carry overnight, cero gap de fin de semana, cero swap CFD, compatible con FTMO intraday / Topstep / LucidFlex).
- **Riesgo ultra-controlado:**
  - `DEU/FRA EU2 US 15:30–21:55 S15 TueFri` o `MonTueFri`: peor día `−0.76 a −0.79 R`, peor mes `−0.89 a −1.15 R`, **`MDD = 1.87–2.19 R`**, frecuencia `3.2–4.8 ops/mes`.
  - `XREG DEU (15:30–21:55 CET) + RTY (18:05–16:35 ET) S15 MonTue`: peor día `−0.72 R`, peor mes `−1.23 R`, **`MDD = 2.22 R`**, frecuencia `3.3 ops/mes`.

### Recomendación Exacta (Disciplina EdgeLab)
1. **NO operar en vivo todavía** (`q_BH = 0.46–0.64` sobre 400+ pruebas en `DESC` impide declarar confirmación).
2. **Congelar SOLO 2 fichas primarias** (sin tocar parámetros) para una única lectura pre-registrada en **`REP`** (A5):
   - **Primaria 1 (`TEMP_INTRA_EU2_TUEFRI`):** `DEUIDXEUR` + `FRAIDXEUR`, largo `15:30–21:55 CET`, `stop 1.5 ATR`, `Tue + Fri` dentro de `[10, 45]` (elegimos `TueFri` sobre `MonTueFri` porque `TueFri` tiene el contraste calendario-específico más limpio: `p_pl_42d = 0.0010`, `p_plC = 0.013` en `EU2`, eliminando el ruido del lunes genérico).
   - **Primaria 2 (`TEMP_INTRA_DEU_RTY_MONTUE`):** `DEUIDXEUR` (`15:30–21:55 CET`) + `RTY` (`18:05–16:35 ET`), `stop 1.5 ATR`, `Mon + Tue` dentro de `[10, 45]` (`Sh = 1.02`, `no3 = 0.74`, `2022+ Sh = 1.66`, `p_plC = 0.013`).
3. **Cerrar definitivamente (`NO_REPETIR`)** el resto del árbol: `NKD` intradía, `AUS` intradía, `US5` incondicional, sub-semanas `F3`, filtros `F4` (VIX/IBS/NR7/gap), disparadores M1 `F5` y confirmación intra-sesión `F6`. Si las 2 primarias fallan en `REP`, mantener `TEMPORADA_INTL4` exclusivamente en su formato swing semanal confirmado (`HO Sh 1.75`).

---

## 7. Manifiesto de Artefactos Generados (Solo en `docs/research/s2i_neon_temporada/`)

- [RAZONAMIENTO.md](file:///E:/EdgeLab-wt-s2i-neon-kaggle-20261221/docs/research/s2i_neon_temporada/RAZONAMIENTO.md) — Diagnóstico de anatomía overnight vs intradía y diseño de 8 familias.
- [s2i_neon_temporada_main.py](file:///E:/EdgeLab-wt-s2i-neon-kaggle-20261221/docs/research/s2i_neon_temporada/kaggle_kernel/s2i_neon_temporada_main.py) — Script Kaggle validado por `puerta_kernel` (`[]`).
- [RESULTADOS_KAGGLE.json](file:///E:/EdgeLab-wt-s2i-neon-kaggle-20261221/docs/research/s2i_neon_temporada/RESULTADOS_KAGGLE.json) — Salida completa de `414` corridas en Kaggle (`DESC` únicamente).
- [RESULTADOS_LOCAL_INTL.json](file:///E:/EdgeLab-wt-s2i-neon-kaggle-20261221/docs/research/s2i_neon_temporada/RESULTADOS_LOCAL_INTL.json) — Salida completa del compañero local (`289` corridas en `DEU/FRA/JPN/AUS/NKD`, `DESC` únicamente).
- [local_intl_companion.py](file:///E:/EdgeLab-wt-s2i-neon-kaggle-20261221/docs/research/s2i_neon_temporada/local_intl_companion.py), [analyze_results.py](file:///E:/EdgeLab-wt-s2i-neon-kaggle-20261221/docs/research/s2i_neon_temporada/analyze_results.py), [plateau_and_placebo_audit.py](file:///E:/EdgeLab-wt-s2i-neon-kaggle-20261221/docs/research/s2i_neon_temporada/plateau_and_placebo_audit.py) — Scripts reproducibles de auditoría local (`DESC`).
- [INFORME_S2I.md](file:///E:/EdgeLab-wt-s2i-neon-kaggle-20261221/docs/research/s2i_neon_temporada/INFORME_S2I.md) — Este informe final.
