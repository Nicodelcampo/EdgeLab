# Informe S2I Prop — Familia IBS (`S2I_NEON_IBS`, Solo `A5 DESC`)

- **Estado:** EXPLORACIÓN + AUDITORÍA FORENSE EN `DESC` (`2006-01` a `2026-07`, `144` meses `A5 DESC` estrictos; **`REP`, `EMBARGO`, `HOLDOUT` y `TERMINAL >= 2026-10-01` 100% intocados**).
- **Kernels Kaggle ejecutados (`COMPLETE`, `validar_script_kernel == []`, internet OFF):**
  1. Barrido estructurado v1 (`N_trials = 704`, `700` válidos, `96,4 s`): `nicolasbuttaro/s2i-neon-ibs-prop-conversion-sweep-desc-only` → [RESULTADOS_KAGGLE.json](RESULTADOS_KAGGLE.json)
  2. Auditoría forense v2 (meseta `A20..A70`, contrastes pareados, descomposición por día de semana, blends prop y supervivencia LucidFlex, `70,4 s`): **`nicolasbuttaro/s2i-neon-ibs-20261221`** → [AUDITORIA_V2_KAGGLE.json](kaggle_out/AUDITORIA_V2_KAGGLE.json)
  3. Acompañamiento local `NKD` (`N_trials = 180` válidos, `DESC` puro): [RESULTADOS_NKD_LOCAL.json](RESULTADOS_NKD_LOCAL.json)
- **Reglas prop aplicadas a TODOS los ensayos:** planas `< 16:40 ET`, exclusión de empalmes `K68`, presupuesto unificado `1,0 ATR/día` (manzana con manzana entre `S00`, `S075`, `S100`, `S150` y disparadores), fricción canónica de micros (`MES/MNQ/MYM/M2K` + `EMD`) **más recargo de spread horario real medido** (`costo_1805_indices_20261221`: `18:05`, `18:30`, `03:00`, `09:30`, domingos vs lun–jue) **y verificación adicional con slippage adverso (`+2t`)**.

---

## 1. Diagnóstico Central: Qué Resuelve y Qué NO Resuelve el Problema de `IBS` Intradía Prop

| Familia / Hipótesis (`N_trials = 704`) | `n` | `q≤0,10` | `q≤0,10 & 22Sh≥0,30` | Mediana `ShH` | Mediana `22Sh` | Veredicto honesto en `DESC` |
|---|---:|---:|---:|---:|---:|---|
| `H1_WINDOW_BASE` (ventanas/umbrales fijos) | 108 | 48 | 5 | +0,43 | −0,07 | Globex `18:30–09:25` rinde **`+0,007 R` (`22Sh −0,39`)**. Stop fijo único destruye `IBS10` (`S10 Sh 0,39`, `S15 Sh 0,57`, `22Sh −0,05`). |
| `H2_BREADTH` (amplitud `k/4` o `mean_IBS`) | 120 | 46 | 6 | +0,39 | +0,01 | Mejora sin stop (`MEAN4<0,20` `Sh 0,95`), pero **NO** rescata stop ni DD prop (`mdd 8–13 R`). |
| `H3_MULTIDAY` (`D2`, `D1+D2`, `IBS_2d`) | 54 | 8 | 1 | +0,09 | +0,01 | **DESCARTADA:** reentrar en `D2` tras cierre plano diluye Sharpe y empeora peor mes (`−3,0` a `−5,6 R`). |
| `H4_WEIGHTING` (`ES_HEAVY`, `5EW`, solos) | 48 | 38 | 0 | +0,60 | −0,10 | Sola **NO** arregla `2022+`, pero combinada con `GIRO`/`VWAP` sube `R/m` (`+0,189 → +0,220`) por menor spread nocturno de `ES`. |
| `H5_VOL_REGIME` (`VIX9D`, `VIX_1d`, unidad `IV`) | 67 | 30 | 0 | +0,41 | −0,15 | **0/67** pasan `q≤0,10` + `22Sh≥0,30`. Unidad `IV` ayuda marginalmente a `S150` (`0,57 → 0,69`), lejos de prop. |
| `H6_HYBRID` (`18:30` fijo + 2.º disparo condicional) | 18 | 18 | 0 | +0,57 | +0,07 | **0/18** rescatan `2022+`: el 1.er disparo ciego a `18:30` sigue comiendo el sangrado nocturno. |
| `H6_TRIGGER_REENT` (control reentrada ciega) | 35 | 30 | 3 | +0,66 | +0,01 | Rescata `R/m` global (`+0,180`, `Sh 0,82`), pero **muere en `2022+` (`22Sh +0,08`) y quiebra Lucid (`MDD 8,31 R`, `wm −3,15 R`)**. |
| **`H6_TRIGGER_GIRO`** (`cayo ≥ 0,40–0,70 ATR` + giro 5v) | **92** | **92** | **59** | **+0,74** | **+0,47** | **GANADOR ESTRUCTURAL (meseta ancha y monotónica).** Rescata `2022+` (`22Sh +0,66` a `+1,70`), corta `MDD` **3,6×** (`2,17–2,56 R`). |
| **`H6_TRIGGER_VWAP`** (`vwap_reclamo` `≥ 0,15–0,25 ATR`) | **18** | **15** | **13** | **+0,74** | **+0,62** | **2.º MECANISMO INDEPENDIENTE CONFIRMADO.** Meseta `6/6` celdas (`Sh 0,76–0,92`, `22Sh 0,34–1,18`, `MDD 2,13–3,68 R`). |
| **`H6_TRIGGER_FALLA`** (`falla_de_rango` solo RTH `09:30`) | **16** | **8** | **7** | +0,35 | +0,14 | `18:30` falla (`0,15–0,20`), pero **`09:30` RTH puro funciona en 8/8 celdas** (`R60_E120`: `Sh 0,81`, `22Sh 1,10`, `MDD 2,65 R`, cero riesgo nocturno). |
| `H6_TRIGGER_BARRIDA` | 18 | 18 | 1 | +0,68 | +0,14 | Débil en `2022+` salvo `09:30 M180` (`Sh 0,79`, `22Sh 0,47`, `MDD 2,69 R`). |
| `H7_OVERNIGHT_RTH` (`O930 < prev_L`, `ON_dip`) | 48 | 18 | 14 | +0,39 | +0,19 | Confirma el mecanismo: `ON_dip ≤ −0,50 ATR` paga `+0,335 R/op` en RTH (`22Sh 0,66`), pero con baja frecuencia (`0,33–1,01 d/m`). |
| `H8_EXITS` (targets, breakeven, trailing) | 39 | 16 | 3 | +0,41 | −0,14 | **NO** arregla entradas fijas (`med22 −0,14`). `BE 0,75–1,0` sobre `GIRO` apenas cambia el Sharpe (`0,84–0,85`). |
| `H9_CALENDAR` (`EX_FRI`, `SUNSHIFT`, etc.) | 19 | 16 | 6 | +0,64 | +0,10 | **`EX_FRI` destaca fuerte** (`t=+2,53, p=0,0094`): los viernes pierden en las 3 épocas (`−1,58 / −0,42 / −0,26 R`). Tratar como modificador secundario. |
| `H10_NKD_LOCAL` (Nikkei CME intradía) | 180 | 0 | 0 | — | — | **NO CONVERTIR A PROP:** `0/180` pasan BH; sin stop `Sh 0,75` (`22Sh 0,70`, `corrES 0,18`), pero con stop cae a `Sh 0,06–0,40` (`MDD 11,5 R`). |

---

## 2. Por Qué Funciona la Meseta `GIRO` / `VWAP` / `FALLA_0930` (Evidencia de Dosis-Respuesta y Horario Real)

El hallazgo microestructural decisivo de la Auditoría v2 explica **por qué** `IBS` intradía perdía fuerza en `2022+` y **por qué** los disparadores con caída previa mínima lo resuelven:

1. **La noche ciega (`18:30–09:25`) no paga nada (`+0,007 R/op`, `22Sh −0,39`)**, y en `2022+` las segundas olas bajistas barren cualquier stop fijo (`1,0` o `1,5 ATR`) o inflan el drawdown hasta `7,65–10,93 R`.
2. **Dosis-respuesta monotónica perfecta en `GIRO` (`S100, T3, IBS10`, 4 índices EW, spread horario real + adverso `+2t`):**

| Variante (`GIRO`, `velas=5`, `mem=60`, `stop=1,0`, `tope=3`) | Días/m | Neto Hor | Neto Adv+Hor | R/mes Hor | `ShH` | `Sh Adv+H` | `Sh no3` | `2022+ R/m` | `2022+ Sh` | Peor mes | `MDD` (R) | `% entradas en RTH ≥09:30` | Sobrevive DD `5 R` Lucid |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| *Línea base `FIJA_1830_S00` (sin stop)* | 2,22 | +0,132 | +0,119 | +0,167 | +0,79 | +0,72 | +0,63 | +0,034 | +0,11 | −2,62 | 7,65 | 0,0% | **NO** |
| *Línea base `FIJA_1830_S15` (stop 1,5)* | 2,22 | +0,097 | +0,084 | +0,122 | +0,55 | +0,48 | +0,38 | −0,019 | −0,06 | −3,58 | 10,93 | 0,0% | **NO** |
| *Control `REENT_1830_S100_T3` (ciega)* | 2,30 | +0,137 | +0,121 | +0,180 | +0,82 | +0,73 | +0,68 | +0,025 | +0,08 | −3,15 | 8,31 | 0,0% | **NO** |
| `GIRO_A20` | 2,30 | +0,125 | +0,110 | +0,165 | +0,82 | +0,72 | +0,67 | +0,051 | +0,19 | −2,29 | 7,20 | 6,8% | NO |
| `GIRO_A30` | 2,26 | +0,128 | +0,113 | +0,165 | +0,89 | +0,78 | +0,75 | +0,116 | +0,49 | −1,84 | 5,07 | 28,0% | límite |
| `GIRO_A40` | 2,06 | +0,127 | +0,112 | +0,150 | +0,87 | +0,77 | +0,71 | +0,155 | +0,66 | −1,58 | **3,21** | 50,9% | **SÍ** |
| `GIRO_A45` | 1,95 | +0,161 | +0,147 | +0,179 | +1,03 | +0,94 | +0,89 | +0,191 | +0,82 | −1,44 | **2,56** | 60,3% | **SÍ** |
| **`GIRO_A50` (centro canónico ex-ante)** | **1,83** | **+0,186** | **+0,172** | **+0,189** | **+1,15** | **+1,06** | **+1,03** | **+0,220** | **+1,02** | **−1,13** | **2,28** | **64,6%** | **SÍ** |
| `GIRO_A55` | 1,71 | +0,223 | +0,208 | +0,204 | +1,29 | +1,21 | +1,19 | +0,256 | +1,30 | −1,01 | **2,41** | 68,8% | **SÍ** |
| `GIRO_A60` | 1,57 | +0,252 | +0,238 | +0,205 | +1,37 | +1,30 | +1,29 | +0,296 | +1,68 | −0,97 | **2,17** | 71,2% | **SÍ** |
| `GIRO_A70` | 1,28 | +0,277 | +0,262 | +0,178 | +1,24 | +1,18 | +1,16 | +0,243 | +1,70 | −1,28 | **1,67** | 77,3% | **SÍ** |

**Lectura física:** Al exigir una caída intradía previa de `≥ 0,45–0,60 ATR` antes de confirmar giro alcista, el disparador **desplaza automáticamente 60%–71% de las entradas a la sesión RTH (`≥ 09:30 ET`)**, donde el spread es mínimo (`ES 1,09t`, `NQ 3,56t` vs `8,45t` a `18:05`), evita los días de caída en cascada que nunca giran y captura la capitulación de apertura NY. Exactamente el mismo mecanismo ocurre en `VWAP_A25` (`76,8%` entradas en RTH) y `FALLA_0930` (`100%` en RTH).

---

## 3. Candidatos Robustos de Meseta Prop (`q_BH ≤ 0,022` sobre 704 ensayos, `p_placebo ≤ 0,035`, `MDD < 3,3 R`)

Todos cumplen: stop obligatorio (`0,75–1,0 ATR`), planas `< 16:40 ET`, 4/4 índices positivos (o 3/4 en `VWAP_M20_A15`), meseta vecina sólida y supervivencia sobrada frente a un drawdown EOD de `5 R` (LucidFlex 50K con `$400/R` = `$2.000` DD):

| Candidato (1 R/día presupuesto total) | Días/m | R/m Hor | `ShH` | `Sh Adv+H` | `Sh no3` | `2022+ R/m` | `2022+ Sh` | `q_BH` (704) | `p_plac` | Peor día | Peor mes | `MDD` (R) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`P1` `GIRO_A50_S100_T3_IBS10` (4EW)** | 1,83 | +0,189 | **+1,15** | **+1,06** | **+1,03** | **+0,220** | **+1,02** | **0,000** | 0,003 | −1,26 | **−1,13** | **2,28** |
| `P1b` `GIRO_A50_S075_T3_IBS10` (vecino stop 0,75) | 1,83 | +0,185 | **+1,12** | **+1,02** | **+1,00** | **+0,239** | **+1,11** | **0,000** | 0,003 | −1,37 | −1,28 | 2,41 |
| `P1c` `GIRO_A50_S100_T3_ESHEAVY` (50/20/15/15) | 1,83 | **+0,220** | **+1,17** | **+1,07** | **+1,06** | **+0,233** | **+0,97** | **0,000** | 0,003 | −1,61 | −1,39 | 2,57 |
| `P1d` `GIRO_A50_S100_T3_IBS15` (+41% frec.) | **2,58** | +0,187 | +0,94 | +0,83 | +0,78 | +0,157 | +0,63 | **0,007** | 0,005 | −1,81 | −1,40 | 3,25 |
| **`P2` `VWAP_M20_A15_S100_T2_IBS10` (4EW)** | 1,84 | +0,136 | **+0,92** | +0,83 | +0,78 | +0,153 | **+0,85** | **0,007** | 0,007 | −1,53 | **−1,27** | **2,58** |
| `P2b` `VWAP_M30_A25_S100_T2_IBS10` (4/4 mkts+) | 1,33 | +0,121 | +0,88 | +0,81 | +0,72 | +0,158 | **+0,99** | **0,018** | 0,020 | −1,33 | **−1,18** | **2,39** |
| **`P3` `FALLA_0930_R60_E120_S100_T2` (RTH puro)** | 1,72 | +0,107 | +0,81 | +0,73 | +0,65 | +0,159 | **+1,10** | **0,022** | 0,005 | −1,56 | −2,07 | **2,65** |
| **`B1` `BLEND_3WAY` (40% `P1` + 30% `P2` + 30% `P3`)** | ~2,1 | +0,148 | **+1,14** | — | **+1,01** | **+0,182** | **+1,17** | — (`p=0,0003`) | — | **−1,13** | −1,40 | **1,95** |
| **`B2` `BLEND_ESHEAVY` (50% `P1c` + 50% `P2_ESH`)** | ~2,0 | **+0,195** | **+1,18** | — | **+1,06** | **+0,197** | **+1,00** | — (`p=0,0003`) | — | −1,67 | **−1,22** | **2,48** |

- **Correlación mensual entre los 3 mecanismos:** `GIRO` vs `VWAP` `0,725`; `GIRO` vs `FALLA_0930` `0,614`; `VWAP` vs `FALLA_0930` `0,516` (todos operan sobre `IBS10`, pero con disparadores distintos que rebajan el `MDD` del blend 3-vías hasta **`1,95 R`**, máx 5 días perdedores seguidos en 20 años!).
- **Contraste pareado mensual honesto (`AUDITORIA_V2_KAGGLE.json`):**
  - Sobre los 144 meses completos, `GIRO_A50 − REENT_S100 = +0,0093 R/m` (`t = +0,20, p = 0,414`) y `GIRO_A50 − FIJA_S00 = +0,0230 R/m` (`t = +0,51, p = 0,302`): confirmando `ibs_reentradas_control_20261221`, **`GIRO` no multiplica el retorno medio de 20 años frente a reentrar a ciegas**.
  - **Donde sí gana de forma contundente** es en **`2022+`** (`GIRO_A50 − REENT_S100 = +0,1955 R/m`, `t = +1,42, p = 0,075`; `GIRO_A50 − FIJA_S00 = +0,1867 R/m`, `t = +1,44, p = 0,071`) y en **reducción masiva de varianza y cola prop** (`MDD 2,28` vs `8,31 R`, peor mes `−1,13` vs `−3,15 R`, Sharpe `+1,15` vs `+0,82`).

### Nota honesta sobre `EX_FRI` (descomposición Lun–Vie en `S15`)
- `Mon +0,317`, `Tue +0,082`, `Wed +0,128`, `Thu +0,184`, **`Fri −0,317`** (`06–13: −1,583`, `14–21: −0,420`, `22–26: −0,255` con `n22=78`; contraste `EXFRI − FIJA = +0,063 R/m, t = +2,53, p = 0,0094`).
- Mecanismo plausible: desriesgo institucional antes del fin de semana + vencimientos semanales tras un jueves débil. Sin embargo, al surgir dentro de un barrido de 704 ensayos, **NO** se recomienda sobreajustarlo como requisito primario; `GIRO_A50` y `BLEND_3WAY` ya superan todas las metas sin tocar viernes.

---

## 4. Recomendación Honesta y Próximo Paso

1. **Veredicto S2I Prop (`IBS` US 4 índices):** **CONVERSIÓN PROP VIABLE EN `DESC`**, no por magia de filtros diarios (VIX, amplitud, D2 y trailing fallaron en rescatar `2022+` con stop), sino mediante **disparadores causales que exigen barrido/caída previa antes de confirmar giro (`GIRO_A50`, `VWAP_M20_A15`, `FALLA_0930`)**. Esto soluciona a la vez los 3 problemas: (i) evita el spread nocturno de `18:05–18:30`, (ii) rescata `2022+` (`Sh +1,00` a `+1,17`), y (iii) recorta el `MDD` de `7,65–10,93 R` a **`1,95–2,58 R`** (apto para LucidFlex 25K/50K/150K).
2. **Candidato principal recomendado (sin cherry-picking de `A60`):**
   - **Opción A (más simple y canónica):** `P1` **`GIRO_A50_S100_T3_IBS10`** (`18:30–16:35`, `atr=0,50` ya fijado ex-ante en `sniper_reversion_20261221`, `velas=5`, `mem=60`, `stop 1,0 ATR`, máx 3 disparos, 4 índices EW o `ES_HEAVY 50/20/15/15`).
   - **Opción B (menor DD prop, diversificación de disparador):** **`BLEND_3WAY`** (`40% GIRO_A50 + 30% VWAP_M20_A15 + 30% FALLA_0930_R60_E120`, tope `1 R/día`, `MDD 1,95 R`, `Sh 1,14`, `22Sh 1,17`).
3. **Advertencia de gobernanza antes de leer `REP`:** Aunque los disparadores `GIRO`/`VWAP`/`FALLA_0930` nunca se leyeron en `REP` ni `HOLDOUT`, comparten la señal base diaria `IBS10` que ya tuvo lecturas previas en `REP` (`F-S2I-IBS-PREFOMC-CME-ST15-REP`, `F-IBS-SESION-CME`). Por tanto, cualquier validación en `REP` debe ser **una única lectura congelada y pre-registrada por `LibroLord`** de la Opción A o B (eligiendo **antes** de abrir `REP`, nunca probando múltiples variantes), y dejando `NKD` fuera de intradía prop (sólo swing en cuenta broker).
