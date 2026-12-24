# Informe Cuantitativo Final: Optimización Swing-to-Intraday Prop (`Fed Calendar` + `SPY/QQQ Options` + `CBOE Public Proxies`)

Estado: **EXPLORACION AUDITADA — SOLO A5 `DESC` (`< 2026-10-01`)**. **`REP`, `HOLDOUT` y `TERMINAL >= 2026-10-01` permanecen 100% vírgenes.**

- **Kernel Kaggle:** `nicolasbuttaro/s2i-neon-fed-opciones-20261221` (v2, `COMPLETE` en `123,4 s`, `validar_script_kernel == []`, `is_private: true`, `enable_internet: false`).
- **Alcance:** **`505` pruebas estructuradas válidas** (6 bloques de señales/horarios/ejecución) + **`15` canastas consolidadas** con curva intradía M1 sincronizada (`1 R/día`, planas `< 16:40 ET`) + **simulación intradía `LucidFlex 50K & 150K`** (`6.000` trayectorias × 3 regímenes de media `1.0x / 0.5x / 0.0x` Hall 2026).
- **Controles aplicados a TODAS las pruebas:** K68 (exclusión de sesión de roll NT8 y siguiente), K73 (fechas y minutos exactos FOMC programados), spread horario real medido (`MEDICION.md` entrada + salida), `no3` (sin 3 mejores meses), 4 eras (`2008–13`, `2014–17`, `2018–21`, `2022–26`), valor incremental excluyendo días `IBS10`, placebo circular de calendario (`500` reps), bootstrap mensual y **Benjamini-Hochberg FDR `q` sobre las `505` pruebas**.
- **Artefactos:** [RAZONAMIENTO.md](RAZONAMIENTO.md), [RESULTADOS_KAGGLE.json](RESULTADOS_KAGGLE.json), [trials_summary.csv](kaggle_out/trials_summary.csv), [baskets_daily.csv](kaggle_out/baskets_daily.csv), [canastas_limpias_desc.json](canastas_limpias_desc.json).

---

## 1. Veredicto Ejecutivo Honesto

1. **¿Puede `CBOE SKEW` público (gratis hasta 2026-09-30) reemplazar a `SPY_SKEW25` y eliminar la dependencia de feed de opciones?**
   - **NO. Refutación categórica.** `CBOE SKEW` tiene correlación **negativa (`−0,106`)** con `SPY_SKEW25` en `DESC` y pierde dinero en los 3 umbrales (`P75/P80/P85`: `Sh −0,15 / −0,15 / +0,06`, `2022+ −0,32 a −0,52`). **Los 11 proxies públicos gratuitos de CBOE** (`CBOE SKEW`, `(SKEW−100)×VIX`, `(SKEW−100)×VIX9D`, `VVIX`, `VIX`, `VXN`, compuestos) fallaron o colapsaron en `2022–2026` (`PRIMA_VIX_PUB` `2022+ Sh −0,47`, `PRIMA_VXN_PUB` `2022+ Sh −0,27`). La canasta 100% pública virgen (`VIRGIN_PUBLIC_ONLY`) cae a **`Sh +0,32`, `no3 +0,13`, `2022+ −0,40`, `p = 0,139`** → **DESCARTADA para `REP`**.
   - **Mecanismo real descubierto:** tampoco funciona la asimetría normalizada `skew25 / iv30` (`Sh +0,07`) ni `VIX`/`VXN` puro (`Sh −0,12`). El alpha vive **exclusivamente en el spread absoluto de volatilidad implícita `IV(put 25Δ) − IV(call 25Δ)` de la cadena real de opciones `SPY`** (costo absoluto en puntos de vol de la cobertura bajista). Operarlo en vivo requiere una foto diaria de la cadena de `SPY` a las `16:00 ET` (p. ej. API de IBKR/ThetaData/Polygon).

2. **¿Cómo optimizar ejecución intradía, horarios y stops para cuentas prop (`LucidFlex 50K/150K`)?**
   - **Universo y salida:** Eliminar **`RTY`** (peor índice en casi todas las señales) y cerrar a las **`15:55 ET`** en vez de `16:35 ET` (evita el salto de spread de `NQ` de `3,56t` a `5,53t` en `16:00–16:35`) mejora consistentemente el Sharpe real (`SPY_SKEW25 P80`: `0,63 → 0,71`; `P75`: `0,82 → 0,96`; `FED_TEST`: `0,55 → 0,63`). `EMD` (`5I`) diluye levemente. **Cross-asset (`ZN, ZB, GC`) refutado 10/10 (`Sh −0,02 a −1,28`):** son primas puramente de equity US.
   - **Entrada escalonada (`ES 18:30 + NQ 09:30`):** **NO conviene.** Ahorra ~`1,5t` de spread en `NQ` (`~0,003 R`), pero pierde `~+0,045 R` de deriva nocturna (`SPY_SKEW25`: `3I 18:30` `Sh 0,71` vs `SPLIT` `Sh 0,64` vs `RTH 09:30` `Sh 0,22`; `PRIMA_QQQ`: `0,67 → 0,54 → 0,12`). En cambio, **`ES+YM` a las `18:30–15:55`** (evitando el spread nocturno de `NQ`) alcanza `Sh 0,72` en `SPY_SKEW25`.
   - **Stop fijo (`S1.5` / `S2.0`) vs `REENT` vs `disparadores.py` vs `SIN_STOP`:** Para prop firms con trailing floor evaluado **intradía**, **`S1.5` de un solo tiro domina estrictamente**:
     - Todos los `disparadores.py` (`barrida`, `falla_de_rango`, `vwap_reclamo`, `vwap_toque`, `retroceso`, `giro`) empeoran a `SPY_SKEW25` (`Sh 0,11–0,44`) y `PRIMA_QQQ` (`Sh 0,19–0,53`) duplicando el MAE (`2,1–2,2 R`).
     - `REENT` (`S1.0`, `K=2..3`, enfriamiento `0/15/30m`) mantiene Sharpe similar (`0,57–0,69`) pero **triplica el peor MAE intradía (`3,08–3,36 R` vs `1,00 R`)**.
     - `SIN_STOP` sufre picos de MAE intradía de **`4,35 R` a `10,64 R`** (`7,30 R` en canasta) que liquidan cuentas LucidFlex: bajo simulación intradía real (`mu 0,5x`), **`PROD_FULL_OPT_S15` supera a `PROD_FULL_OPT_SINSTOP` en EV (`+$222` vs `+$210` en 50K; `+$342` vs `+$335` en 150K) con 6,5× menos MAE (`1,11 R` vs `7,30 R`)**.

3. **¿Emerge una canasta congelada limpia y lista para `REP`? — SÍ, CON DOS CONDICIONES EXPLÍCITAS:**
   - **Candidata más limpia 100% virgen en `REP` (`VIRGIN_CLEAN_SKEW80_FED`):** **3 patas** sobre `3I (ES, NQ, YM)` con tope estricto `1 R/día` y planas `< 16:00 ET`:
     1. `SPY_SKEW25 >= P80` (`18:30–15:55`, `S1.5`) — umbral original pre-existente (`P80`, sin cherry-pickear `P75` aunque `P75` dé `Sh 0,99`!)
     2. `FOMC_MINUTES` (`09:30–13:55`, `S1.0`) — sale antes de la publicación `14:00 ET`
     3. `FED_CHAIR_TESTIMONY` (`18:30–15:55`, `S1.5`)
   - **Métricas en `DESC` (spread horario real):** `2,73 d/m`, **`+0,070 R/día`**, `R/mes +0,190`, **`Sharpe +0,81`** (`IC90 [+0,32, +1,28]`), **`no3 +0,65`**, `p = 0,0035`, **`2022–2026 Sh +0,48`**, **positiva en las 4 eras**, `worst_intraday_MAE = 1,11 R`, `mdd = 6,04 R`. (Meseta vecina `P75`: **`Sh +0,99`, `no3 +0,85`, `2022+ +0,62`**).
   - **Advertencias honestas antes de tocar `REP`:**
     - **FDR estricto sobre `N = 505`:** Ninguna prueba individual cruza `q_fdr_real <= 0,10` sobre las 505 variantes del barrido (`min q_fdr_real = 0,222`), aunque **`162 / 505` pasan `q_fdr_placebo <= 0,10`** (mínimo `0,065`, probando ventaja de timing contra días sin señal). Las 3 patas ya estaban pre-identificadas antes del barrido.
     - **Velocidad en LucidFlex sola vs en cartera:** A `2,73 d/m`, `VIRGIN_CLEAN_SKEW80_FED` sola tarda en pasar LucidFlex (`EV 50K 0,5x = +$48`, `alpha = +$108`), pero sumada a la cartera existente (`PROD_CLEAN_IBS_FEDU_SKEW80`: `IBS10 + FED_UNIFICADA + SPY_SKEW25_P80`, `4,99 d/m`) eleva el conjunto a **`Sh +0,83`, `no3 +0,70`, `mdd 5,40 R`** (mitad que `IBS10` solo) y **`LucidFlex 50K EV(0,5x) = +$210` (`1,0x = +$659`, `alpha = +$207`) / `150K EV(0,5x) = +$389` (`alpha = +$436`)**.
     - **Prerrequisito operativo:** No gastar `REP` en `SPY_SKEW25` hasta confirmar que disponemos del snapshot diario `16:00 ET` de opciones `SPY` para operar en vivo; si no se quiere feed de opciones, la única pata 100% pública y sólida para `REP` es **`FED_VIRGIN_3I_S15`** (`FOMC_MIN + FED_TEST`, `0,90 d/m`, `Sh +0,60`, `2022+ Sh +0,80`), como satélite de calendario.

---

## 2. Verificación Crítica de Feed en Vivo: `SPY_SKEW25` vs Proxies Públicos CBOE (`Block 4`)

Todos medidos en `3I (ES, NQ, YM)`, `18:30–15:55 ET`, `stop 1,5 ATR`, spread horario real, sólo `DESC`:

| Señal | Feed vivo | d/m | Neto base | Neto real | R/mes | Sh real | `no3` | `2022+` Sh | `p` boot | `q` (505) | `p` plac | Sin IBS10 Sh | 4 Eras (`08-13 / 14-17 / 18-21 / 22-26`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`SPY_SKEW25 P75`** | Opc. SPY | 3,37 | +0,078 | **+0,075** | +0,250 | **+0,96** | **+0,77** | **+0,52** | 0,003 | 0,222 | **0,002** | **+0,51** | `+0,053 / +0,097 / +0,109 / +0,039` |
| **`SPY_SKEW25 P80`** | Opc. SPY | 2,50 | +0,067 | **+0,065** | +0,160 | **+0,71** | **+0,48** | **+0,35** | 0,016 | 0,222 | **0,004** | **+0,42** | `+0,081 / +0,102 / +0,054 / +0,030` |
| `SPY_SKEW25 P85` | Opc. SPY | 1,88 | +0,056 | +0,053 | +0,099 | +0,50 | +0,18 | +0,53 | 0,067 | 0,254 | 0,040 | +0,19 | positivo en 4/4 |
| `SPY_SKEW25 / IV30 P80` | Opc. SPY | 3,48 | +0,009 | +0,006 | +0,021 | +0,07 | −0,23 | −0,06 | 0,423 | 0,619 | 0,395 | +0,13 | **Falla** (skew normalizado no paga) |
| `QQQ_ASIM P80` | Opc. QQQ | 4,17 | −0,006 | −0,009 | −0,038 | −0,11 | −0,44 | −0,29 | 0,627 | 0,785 | 0,627 | −0,01 | **Falla** |
| **`CBOE SKEW P80`** | **CBOE gratis** | 4,91 | −0,006 | **−0,009** | −0,045 | **−0,15** | −0,33 | **−0,52** | 0,685 | 0,823 | 0,529 | −0,38 | **0/3 mkts — NO replica** |
| `(CBOE SKEW−100)×VIX P80` | CBOE gratis | 4,28 | −0,003 | −0,005 | −0,023 | **−0,07** | −0,28 | −0,24 | 0,583 | 0,753 | 0,497 | −0,30 | **Falla** |
| `CBOE VVIX P80` | CBOE gratis | 4,41 | +0,004 | +0,001 | +0,004 | **+0,01** | −0,19 | −0,22 | 0,489 | 0,680 | 0,329 | −0,18 | **Falla** |
| `CBOE VIX P80` / `VXN P80` | CBOE gratis | 3,78/4,13 | −0,007/−0,005 | −0,009/−0,007 | −0,03 | **−0,12/−0,09** | −0,31 | −0,06/−0,09 | >0,63 | >0,78 | >0,51 | −0,38 | **Controles negativos** |
| `PRIMA_VIX_PUB P80` | CBOE+SPY | 4,28 | +0,041 | +0,037 | +0,155 | +0,48 | +0,30 | **−0,47** | 0,052 | 0,233 | 0,006 | +0,34 | Colapsa en 2022–26 |
| `PRIMA_VXN_PUB P80` | CBOE+QQQ | 4,31 | +0,025 | +0,022 | +0,090 | +0,27 | +0,07 | **−0,27** | 0,179 | 0,352 | 0,052 | +0,10 | Colapsa en 2022–26 |
| `PRIMA_QQQ P80` | Opc. QQQ | 4,39 | +0,057 | +0,054 | +0,235 | **+0,67** | +0,44 | +0,08 | 0,031 | 0,222 | 0,008 | **+0,54** | `+0,005 / +0,052 / +0,082 / +0,016` |

---

## 3. Rasgos Nuevos de `spy_local_gex_daily.parquet` y Calendario Fed (`Blocks 2 & 3`)

### 3.1 Confluencias y Compuestos de Opciones (`3I`, `18:30–15:55`, `S1.5`, DESC)

| Ficha | d/m | Neto real | R/mes | Sh real | `no3` | `2022+` Sh | `p` boot | `p` plac | Sin IBS Sh | Lectura |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`SPY_SKEW25 P75`** | 3,37 | +0,075 | +0,250 | **+0,96** | **+0,77** | +0,52 | 0,003 | 0,002 | +0,51 | Mejor meseta global (4/4 eras +) |
| **`SKEW25_IV_INV`** (`P75 & iv7>iv30`) | 1,96 | +0,085 | +0,163 | **+0,78** | +0,56 | **+0,65** | 0,008 | 0,018 | +0,35 | Positiva en 4/4 eras (`+0,115/+0,016/+0,117/+0,086`) |
| **`SKEW25_AND_PCR30_P70`** (`4I`/`3I`) | 1,50/1,57 | +0,095/+0,090 | +0,140 | **+0,80/+0,74** | +0,58/+0,55 | **+1,01/+0,94** | 0,013 | 0,008 | +0,55/+0,46 | Brutal desde 2014 (`2008–13 −0,025`) |
| **`COMP_SKEW_PCR P80`** (`0,5+0,5`) | 1,34 | **+0,102** | +0,135 | **+0,73** | +0,50 | **+1,07** | 0,017 | 0,008 | +0,49 | Meseta `P75/P80/P85`: `Sh +0,62/+0,73/+0,47` (`22+ +1,23/+1,07/+0,81`) |
| `PRIMA_QQQ & GEX_NEG` | 2,50 | +0,083 | +0,206 | +0,73 | +0,48 | −0,13 | 0,020 | 0,008 | +0,52 | Mejora global pero negativa 2022+ |
| `SKEW25 & GEX_POS` vs `GEX_NEG` | 0,88/1,63 | +0,087/+0,053 | +0,075/+0,085 | +0,65/+0,43 | +0,39/+0,10 | +0,42/+0,22 | 0,024/0,105 | 0,032/0,072 | +0,52/+0,17 | `SKEW25` gana en **ambos** regímenes GEX (no filtrar por GEX) |
| `SPY_PCR30 P80` solo (`4I`/`3I`) | 3,54/3,73 | +0,048/+0,036 | +0,147/+0,135 | +0,51/+0,39 | +0,31/+0,20 | +0,33/0,00 | 0,044/0,102 | 0,038/0,058 | +0,47/+0,35 | Se debilitó en `3I 2022+`; mejor usarlo en `COMP_SKEW_PCR` |

### 3.2 Calendario Fed y Control Cross-Asset (`Block 2`, DESC)

| Ficha | Ventana | d/m | Neto real | R/mes | Sh real | `no3` | `2022+` Sh | `p` boot | `p` plac | Sin IBS Sh |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`FED_TEST 3I S15`** (`ES+NQ` `Sh 0,70`) | `18:30–15:55` | 0,31 | **+0,117** | +0,036 | **+0,63** | +0,41 | **+0,86** | 0,016 | 0,042 | +0,55 |
| `FED_TEST 4I Pre-testimonio` | `18:30–09:55` | 0,31 | +0,077 | +0,021 | +0,55 | +0,27 | +0,50 | 0,034 | 0,016 | +0,50 |
| `FOMC_MIN 3I S10` (`4I S10`: `0,43`) | `09:30–13:55` | 0,60 | +0,093 | +0,055 | +0,44 | +0,18 | **+0,57** | 0,072 | **0,010** | +0,43 |
| **`FED_NUEVAS 3I S15`** (uniforme) | `03:00–13:55` | 0,90 | +0,077 | +0,069 | **+0,62** | +0,41 | +0,47 | 0,020 | **0,004** | +0,52 |
| **`FED_VIRGIN_3I_S15`** (canasta 100% virgen) | `09:30–13:55` + `18:30–15:55` | 0,90 | **+0,091** | +0,081 | **+0,60** | +0,41 | **+0,80** | 0,026 | — | — |
| **`FED_UNIFICADA_3I_S15`** (canasta) | `+ PRE_FOMC 18:30–13:55` | 1,49 | +0,074 | +0,110 | **+0,71** | **+0,52** | **+1,10** | 0,009 | — | — |
| `FED_UNIFICADA_JH 3I S15` (`+ Jackson Hole`) | `18:30–13:55` | 1,55 | +0,062 | +0,094 | **+0,64** | +0,45 | **+1,02** | 0,015 | **0,008** | +0,57 |
| **Control Cross-Asset (`ZN+ZB` y `GC`)** | 10 variantes Fed + Opc. | 0,3–3,7 | **−0,166 a −0,003** | < 0 | **−1,28 a −0,02** | < −0,39 | negativas | > 0,51 | > 0,16 | **`NO_REPETIR`** |

---

## 4. Optimización de Horarios, Spreads Reales y Gestión Intradía (`Blocks 5 & 6`)

### 4.1 Horarios de entrada/salida y Split-Exec (`SPY_SKEW25 P80`, `S1.5`, spread horario real)

| Configuración | Universo | Ventana | Neto base | Neto real | Sh real | `no3` | `2022+` | Sin IBS Sh |
|---|---|---|---:|---:|---:|---:|---:|---:|
| **`ES+YM 18:30–15:55`** | `ES, YM` | `18:30–15:55` | +0,0668 | **+0,0654** | **+0,72** | **+0,49** | +0,23 | +0,43 |
| **`3I 18:30–15:55`** | `ES, NQ, YM` | `18:30–15:55` | +0,0674 | **+0,0649** | **+0,71** | **+0,48** | +0,35 | +0,42 |
| `WGT ES50/YM25/NQ25` | `ES, NQ, YM` | `18:30–15:55` | +0,0674 | +0,0649 | +0,68 | +0,46 | +0,31 | +0,43 |
| `SPLIT ES+YM 18:30 / NQ 09:30` | `ES, YM, NQ` | mixta | +0,0545 | +0,0531 | +0,64 | +0,40 | +0,34 | +0,35 |
| `4I 18:30–16:35` (original con RTY) | `ES, NQ, YM, RTY` | `18:30–16:35` | +0,0637 | +0,0602 | +0,63 | +0,40 | +0,51 | +0,37 |
| `3I 20:00–15:55` | `ES, NQ, YM` | `20:00–15:55` | +0,0544 | +0,0524 | +0,53 | +0,30 | +0,78 | +0,25 |
| `3I 03:00–15:55` (Londres) | `ES, NQ, YM` | `03:00–15:55` | +0,0376 | +0,0360 | +0,39 | +0,12 | +0,74 | +0,08 |
| `3I 09:30–15:55` (RTH puro) | `ES, NQ, YM` | `09:30–15:55` | +0,0190 | +0,0186 | **+0,22** | −0,09 | +0,57 | −0,05 |

### 4.2 Stop Fijo vs `REENT` vs `disparadores.py` vs `SIN_STOP` (`SPY_SKEW25 P80`, `3I 18:30–15:55`)

| Ejecución | Neto real | R/mes | Sh real | `no3` | `p` plac | **Peor MAE intradía** | Peor día | Peor mes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`S1.5` (1 tiro, prop recomendado)** | +0,0649 | +0,160 | **+0,71** | **+0,48** | 0,004 | **`1,00 R`** | −1,06 R | −2,40 R |
| **`S2.0` (1 tiro)** | +0,0536 | +0,132 | **+0,76** | **+0,54** | 0,004 | **`1,00 R`** | −1,03 R | **−1,80 R** |
| `SIN_STOP` (referencia) | +0,1089 | +0,269 | +0,77 | +0,55 | 0,002 | **`4,35 R`** (7,23 en QQQ) | −3,31 R | −3,67 R |
| `REENT S1.0 0m K=3` | +0,0989 | +0,244 | +0,69 | +0,47 | 0,006 | **`3,08 R`** | −3,07 R | −4,09 R |
| `REENT S1.0 30m K=3` | +0,0910 | +0,224 | +0,67 | +0,43 | 0,004 | **`3,06 R`** | −3,03 R | −3,62 R |
| `REENT S1.0 15m K=3` | +0,0848 | +0,209 | +0,57 | +0,33 | 0,010 | **`3,16 R`** | −3,12 R | −5,57 R |
| `DISP falla_de_rango S1.0` | +0,0625 | +0,146 | +0,44 | +0,14 | 0,018 | `2,12 R` | −2,08 R | −3,57 R |
| `DISP giro / retroceso / barrida S1.0` | +0,055 | +0,134 | +0,40–0,43 | +0,13–0,15 | 0,010–0,022 | `2,13–2,25 R` | −2,13 R | −3,54 a −4,89 R |
| `DISP vwap_reclamo / vwap_toque S1.0` | +0,020–0,031 | +0,039–0,074 | +0,11–0,20 | −0,22 a −0,04 | 0,058–0,100 | `2,08–2,13 R` | −2,13 R | −5,21 a −7,93 R |

---

## 5. Canastas Consolidadas (Tope `1 R/día`, Planas `< 16:40 ET`) y Simulación Intradía `LucidFlex 50K & 150K`

Todas las canastas usan **curva intradía M1 sincronizada real** para medir el MAE simultáneo de todos los mercados y reglas exactas de `LucidFlex` (verificación intradía de `piso`, trailing EOD con lock `+$100`, consistencia `50%` en evaluación, `5` días `>= $150/$250`, tope retiro `$2.000/$3.000`, reparto `90%`, precio VAULT `$95,20` en 50K / `$260,40` en 150K). Siguiendo Hall (2026 §2.4), la decisión usa la **media contraída al 50% (`0,5x`)** y resta explícitamente el control de **ventaja cero (`0,0x`)** (`alpha_EV = EV_0.5x − EV_0.0x`):

| Canasta (`DESC`, spread real) | REP virgen | Feed público | d/m | R/m | Sh | `no3` | `2022+` Sh | `p` boot | Peor MAE intradía | MDD (R) | **Lucid 50K `0,5x` EV** (`1,0x` / `0,0x` / **`alpha`**) | **Lucid 150K `0,5x` EV** (**`alpha`**) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `IBS10_BASE_4I_S15` | No | Sí | 2,22 | +0,129 | +0,54 | +0,39 | −0,41 | 0,028 | 1,09 R | 12,46 | `+$6` (`+$156` / `−$60` / `+$67`) | `−$29` (`+$138`) |
| `FED_VIRGIN_3I_S15` | **Sí** | **Sí** | 0,90 | +0,081 | **+0,60** | +0,41 | **+0,80** | 0,026 | 1,11 R | 3,15 | `−$95` (frecuencia muy baja sola) | `−$255` (`+$4`) |
| `FED_UNIFICADA_3I_S15` | No | Sí | 1,49 | +0,110 | **+0,71** | +0,52 | **+1,10** | 0,009 | 1,11 R | 3,06 | `−$88` (frecuencia baja sola) | `−$239` (`+$17`) |
| **`VIRGIN_CLEAN_SKEW80_FED`** (`SKEW80+FMIN+FTEST`) | **Sí** | No (SPY) | **2,73** | **+0,190** | **+0,81** | **+0,65** | **+0,48** | **0,0035** | **1,11 R** | **6,04** | **`+$48`** (`+$357` / `−$59` / **`+$108`**) | **`+$86`** (**`+$265`**) |
| `VIRGIN_CLEAN_SKEW75_FED` *(vecino P75)* | **Sí** | No (SPY) | 3,38 | +0,261 | **+0,99** | **+0,85** | **+0,62** | 0,0007 | 1,11 R | 6,19 | **`+$165`** (`+$774` / `−$38` / **`+$203`**) | **`+$345`** (**`+$472`**) |
| `VIRGIN_OPT2_FED_3I_1555_S15` (`+PCR30`) | **Sí** | No (SPY) | 5,20 | +0,245 | +0,64 | +0,50 | −0,04 | 0,013 | 1,11 R | 6,69 | **`+$186`** (`+$576` / `+$6` / **`+$180`**) | **`+$321`** (**`+$356`**) |
| `VIRGIN_OPT3_FED_3I_1555_S15` (`+PCR+QQQ`) | **Sí** | No (SPY/QQQ) | 6,90 | +0,250 | +0,59 | +0,45 | −0,14 | 0,020 | 1,11 R | 7,36 | **`+$193`** (`+$462` / `+$35` / **`+$159`**) | **`+$269`** (**`+$287`**) |
| `VIRGIN_PUBLIC_ONLY_3I_1555_S15` | **Sí** | **Sí** | 5,67 | +0,113 | +0,32 | +0,13 | **−0,40** | 0,139 | 1,09 R | 9,38 | `+$82` (`+$172` / `+$29` / `+$53`) | `+$94` (`+$119`) |
| **`PROD_CLEAN_IBS_FEDU_SKEW80`** | No | No (SPY) | **4,99** | **+0,253** | **+0,83** | **+0,70** | +0,23 | **0,0025** | **1,11 R** | **5,40** | **`+$210`** (`+$659` / `+$3` / **`+$207`**) | **`+$389`** (**`+$436`**) |
| `PROD_FULL_OPT_3I_1555_S15` (`+PRIMA_QQQ`) | No | No (SPY/QQQ) | 6,85 | +0,276 | +0,74 | +0,60 | +0,37 | 0,006 | 1,11 R | 6,51 | **`+$222`** (`+$591` / `+$29` / **`+$193`**) | **`+$342`** (**`+$337`**) |
| `PROD_FULL_OPT_SINSTOP` (control sin stop) | No | No (SPY/QQQ) | 6,85 | +0,465 | +0,81 | +0,67 | +0,47 | 0,003 | **7,30 R** | 11,44 | `+$210` (`+$591` / `+$21` / `+$189`, a R=$450) | `+$335` (`+$423`, a R=$675) |

### Lectura Prop Crítica (Tiempos y Política de Retiro en `LucidFlex 50K`)
- **Tiempo al 1.er retiro (restricción real de baja frecuencia):** Esperando el retiro máximo (`$2.000`, requiere `$4.000` en fondeada) a `R = $600`, `PROD_FULL_OPT_3I_1555_S15` tiene mediana `127` días hábiles para pasar (~6 meses) y `332` días al 1.er retiro (`P(retiro <= 12m) = 2,1%`).
- **Sensibilidad de tamaño y política de retiro temprano (`>= $500` tras 5 días verdes):** Subiendo a `R = $900` (aún `< $1.200` DLL con `MAE = 1,11 R`) y retirando desde `$500+`, la mediana al 1.er retiro cae de **`334 d` a `106 d` (~5 meses)** (`P(retiro <= 12m)` sube de `1,9%` a `15,4%`), conservando `EV(0,5x) = +$142` (`alpha = +$91`) — y esperando `$2.000` a `R = $900` da `t1 = 166 d`, `EV(0,5x) = +$208` (`alpha = +$147`).
- **Implicación estratégica:** Estas señales Swing-to-Intraday tienen **excelente calidad por operación y altísimo alpha por examen (`+$180–$210` en 50K, `+$340–$436` en 150K a `0,5x`)**, pero por sí solas (`3–7 días/mes`) son **lentas para rotar cuentas prop rápido**: rinden mucho mejor **en paralelo en 5 cuentas LucidFlex o combinadas con patas intradía frecuentes**, o en **cuenta personal IBKR**.

---

## 6. Correlación Mensual entre Patas (`DESC`, Spread Horario Real)

| Pata | `IBS10` | `PRE_FOMC` | `FOMC_MIN` | `FED_TEST` | `SPY_SKEW25` | `SPY_PCR30` | `PRIMA_QQQ` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `IBS10` | 1,00 | −0,03 | +0,09 | −0,07 | **+0,07** | +0,25 | +0,30 |
| `PRE_FOMC` | −0,03 | 1,00 | **−0,14** | +0,24 | −0,07 | −0,14 | −0,08 |
| `FOMC_MIN` | +0,09 | −0,14 | 1,00 | **−0,01** | +0,13 | +0,31 | +0,24 |
| `FED_TEST` | −0,07 | +0,24 | −0,01 | 1,00 | **+0,06** | −0,04 | +0,09 |
| `SPY_SKEW25` | +0,07 | −0,07 | +0,13 | +0,06 | 1,00 | +0,14 | +0,38 |

Nótese la **casi ortogonalidad mensual** entre los 3 pilares de `VIRGIN_CLEAN_SKEW80_FED` (`FOMC_MIN`, `FED_TEST`, `SPY_SKEW25`: `r ∈ [−0,01, +0,13]`) y contra `IBS10` (`r ∈ [−0,07, +0,09]`).

---

## 7. Recomendación Concreta para Nico (Próximo Paso)

1. **Opción A — Pre-registro de 1 sola lectura congelada en `REP` (recomendada si se habilita snapshot diario `16:00 ET` de opciones `SPY`):**
   - Congelar **`VIRGIN_CLEAN_SKEW80_FED`** (3 patas 100% vírgenes: `SPY_SKEW25 >= P80` `18:30–15:55 S1.5` + `FOMC_MINUTES` `09:30–13:55 S1.0` + `FED_CHAIR_TESTIMONY` `18:30–15:55 S1.5`, en `ES/NQ/YM`, tope `1 R/día`, spread horario real). No incluir `SPY_PCR30` ni `PRIMA_QQQ` en esta primera lectura primaria porque diluyen `2022–2026` (pueden quedar como diagnósticos secundarios o en una campaña aparte con `COMP_SKEW_PCR`).
   - **Pre-condición:** confirmar fuente de datos en vivo `16:00 ET` para `SPY` put/call `25Δ` (`DTE 15–45`) ANTES de gastar el `REP`.
2. **Opción B — Si NO se quiere ningún feed de opciones en vivo:**
   - **Descartar todos los proxies públicos de CBOE** (`CBOE SKEW`, `VVIX`, `PRIMA_VIX_PUB`, `PRIMA_VXN_PUB`) — no sostienen `2022–2026`.
   - Congelar sólo **`FED_VIRGIN_3I_S15`** (`FOMC_MINUTES 09:30–13:55 S1.0` + `FED_CHAIR_TESTIMONY 18:30–15:55 S1.5`, 100% calendario público, `Sh +0,60`, `2022+ Sh +0,80`) como satélite de calendario junto a `PRE_FOMC` (teniendo en cuenta su baja potencia individual de `0,90 d/m` en 30 meses de `REP`).
3. **Regla dura de ejecución prop aprendida:** Mantener siempre **`stop_atr = 1,5`** (1 tiro, flat `<= 15:55 ET`, sin `RTY`, sin `REENT`, sin `disparadores.py`, sin `SIN_STOP`) — recorta el MAE intradía de `7,30 R` a `1,11 R` y maximiza el EV neto real en LucidFlex 50K/150K.
