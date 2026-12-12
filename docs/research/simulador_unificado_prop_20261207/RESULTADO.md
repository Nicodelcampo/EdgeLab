# SIMULADOR_UNIFICADO_EDGELAB_PROP: Pasado + Prop Firms + Gestion de Riesgo (2026-12-07)

Estado: DIAGNOSTICO — Simulador unificado causal (`21` fuentes reales de EdgeLab: Base + `V1–V4` activas; corrido en `94.0s`). CERO pruebas estadisticas nuevas en `TRIAL_REGISTRY_GLOBAL.jsonl`. **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**

> **AFECTADO por K71 (2026-12-09)**: fabrica_primas_prop.cargar_cme_d1_limpio armaba D1 de CME sin ajuste de roll (vía m1_largo.cargar, invisible para la búsqueda del nombre de archivo); sensibilidad chica en DESC+REP (canasta 1,136 → 1,123). Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-09: cargador ajusta por razón; primas_holdout_a6 mide la versión ajustada. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

## 1. Matriz Pasado <-> Presente: Retencion OOS Empirica por Banda (`2015–2026-09`)

| Banda causal IS | Casos (`yr x est`) | `Sh IS` mediano | `Sh OOS` mediano | Retencion media | `% OOS > 0` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`C1`** | `40` | `0.936` | **`0.754`** | `0.628` | `65.0%` |
| **`C2`** | `21` | `0.707` | **`0.405`** | `0.637` | `76.2%` |
| **`C3`** | `22` | `0.639` | **`0.742`** | `1.005` | `59.1%` |
| **`C4`** | `163` | `-0.052` | **`-0.387`** | `-0.047` | `36.2%` |

## 2. Simulacion Walk-Forward en el Pasado (`2015–2026-09 DESC+REP`, sin reoptimizar)

| Cartera Unificada OOS | `N_eff` medio | `Sh 1x` (`t`) | `Sh 2x` | `% meses +` | Peor racha | `MDD@10%` | `p_placebo` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`UNIF_SOLO_C1`** | `2.85` | **`1.154`** (`3.43`) | `1.031` | `64.8%` | `5m` | `-14.09%` | `0.0196` |
| **`UNIF_ESCALONADA_C1_C2`** | `3.52` | **`1.249`** (`3.71`) | `1.129` | `64.8%` | `5m` | `-15.45%` | `0.0196` |
| **`UNIF_COMPLETA_C1_C2_C3`** | `3.64` | **`1.238`** (`3.68`) | `1.106` | `65.7%` | `5m` | `-15.58%` | `0.0196` |
| **`UNIF_CONTROL_C4`** | `11.7` | **`0.222`** (`0.66`) | `0.191` | `41.9%` | `5m` | `-39.99%` | `0.2745` |

## 3. Politica Optima de Riesgo Diario `B*` (`25% Nulo + 45% Pesimista 0.5x + 30% Base`)

### `UNIF_ESCALONADA_C1_C2` (`Sh_oos 19–26 = 1.372`, `Sh_base calibrado = 0.85`)
- **Recomendado Bayesiano (con `EV_pes05 > 0` y `Q_DLL <= 0.35`):** FTMO 100K = **`sd_500`** | Lucid 50K = **`sd_400`** | Lucid 150K = **`sd_600`**.

| Cuenta / Riesgo diario `B` | `EV Bayes/m` | `EV Base/m` | `EV Pes 0.5x/m` | `EV Nulo/m` | `Q_DLL` (`FTMO`) / `P(gan)` | Guardas |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| FTMO 100K `sd_500` | **`$63/m`** | `$135/m` | `$50/m` | `$1/m` | `Q=0.000` / `P=0.549` | SI |
| FTMO 100K `sd_750` | **`$176/m`** | `$303/m` | `$159/m` | `$54/m` | `Q=0.370` / `P=0.504` | NO |
| FTMO 100K `sd_1000` | **`$275/m`** | `$443/m` | `$257/m` | `$107/m` | `Q=0.537` / `P=0.394` | NO |
| FTMO 100K `sd_1250` | **`$354/m`** | `$592/m` | `$315/m` | `$138/m` | `Q=0.605` / `P=0.329` | NO |
| Lucid 50K `sd_200` | **`$36/m`** | `$64/m` | `$32/m` | `$10/m` | `P=0.369` | SI |
| Lucid 50K `sd_300` | **`$72/m`** | `$117/m` | `$66/m` | `$28/m` | `P=0.327` | SI |
| Lucid 50K `sd_400` | **`$112/m`** | `$169/m` | `$107/m` | `$54/m` | `P=0.280` | SI |
| Lucid 150K `sd_400` | **`$16/m`** | `$47/m` | `$12/m` | `$-14/m` | `P=0.294` | SI |
| Lucid 150K `sd_600` | **`$69/m`** | `$122/m` | `$63/m` | `$16/m` | `P=0.337` | SI |

### `UNIF_COMPLETA_C1_C2_C3` (`Sh_oos 19–26 = 1.434`, `Sh_base calibrado = 0.85`)
- **Recomendado Bayesiano (con `EV_pes05 > 0` y `Q_DLL <= 0.35`):** FTMO 100K = **`sd_500`** | Lucid 50K = **`sd_400`** | Lucid 150K = **`sd_600`**.

| Cuenta / Riesgo diario `B` | `EV Bayes/m` | `EV Base/m` | `EV Pes 0.5x/m` | `EV Nulo/m` | `Q_DLL` (`FTMO`) / `P(gan)` | Guardas |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| FTMO 100K `sd_500` | **`$64/m`** | `$136/m` | `$51/m` | `$1/m` | `Q=0.000` / `P=0.549` | SI |
| FTMO 100K `sd_750` | **`$177/m`** | `$304/m` | `$160/m` | `$55/m` | `Q=0.367` / `P=0.504` | NO |
| FTMO 100K `sd_1000` | **`$278/m`** | `$449/m` | `$257/m` | `$112/m` | `Q=0.540` / `P=0.398` | NO |
| FTMO 100K `sd_1250` | **`$374/m`** | `$610/m` | `$338/m` | `$156/m` | `Q=0.587` / `P=0.340` | NO |
| Lucid 50K `sd_200` | **`$36/m`** | `$62/m` | `$31/m` | `$11/m` | `P=0.369` | SI |
| Lucid 50K `sd_300` | **`$72/m`** | `$114/m` | `$66/m` | `$30/m` | `P=0.327` | SI |
| Lucid 50K `sd_400` | **`$109/m`** | `$165/m` | `$103/m` | `$52/m` | `P=0.274` | SI |
| Lucid 150K `sd_400` | **`$16/m`** | `$48/m` | `$11/m` | `$-13/m` | `P=0.284` | SI |
| Lucid 150K `sd_600` | **`$70/m`** | `$124/m` | `$62/m` | `$17/m` | `P=0.336` | SI |

## 4. Mapa Vigente de Bandas al Presente (`2026-09-30 DESC+REP`)

| Fuente | Banda | `% dias+` | `Sh 1x` (`t`) | `Sh 2x` | `corr` / `cola 5%` | Peso `C1+C2` | Peso `C1+C2+C3` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Carril2_Sell16` | **`C1`** | `89.8%` | `0.779` (`3.065`) | `0.676` | `1.0` / `1.0` | `16.7%` | `16.0%` |
| `Global_VolComp_M1DK` | **`C2`** | `25.2%` | `0.518` (`1.727`) | `0.49` | `0.0876` / `-0.0162` | `10.0%` | `9.6%` |
| `RP_Canasta_InvVol` | **`C3`** | `100.0%` | `0.346` (`1.345`) | `0.234` | `0.1027` / `0.1575` | `0.0%` | `4.0%` |
| `CME_Div10` | **`C1`** | `99.2%` | `1.44` (`3.236`) | `1.328` | `0.0957` / `0.0115` | `16.7%` | `16.0%` |
| `FAM_CALENDARIO_FLUJOS` | **`C1`** | `22.2%` | `1.043` (`3.534`) | `0.781` | `0.0385` / `-0.0508` | `8.3%` | `8.0%` |
| `FAM_XSEC_FX_G10` | **`C4`** | `100.0%` | `-0.923` (`-2.985`) | `-1.097` | `-0.1061` / `-0.0919` | `0.0%` | `0.0%` |
| `FAM_XSEC_CME_NO_EQ` | **`C4`** | `100.0%` | `0.055` (`0.188`) | `-0.043` | `-0.0965` / `-0.0758` | `0.0%` | `0.0%` |
| `FAM_SQX_BLOQUES_NO_EQ` | **`C4`** | `99.8%` | `-0.475` (`-1.628`) | `-0.729` | `-0.1743` / `-0.073` | `0.0%` | `0.0%` |
| `FAM_CTA_TREND_NO_EQ_FX` | **`C4`** | `100.0%` | `-0.058` (`-0.199`) | `-0.179` | `-0.0343` / `-0.0233` | `0.0%` | `0.0%` |
| `FAM_XSEC_FX_G10_MEANREV` | **`C4`** | `100.0%` | `-0.317` (`-1.026`) | `-0.785` | `0.1521` / `0.0414` | `0.0%` | `0.0%` |
| `FAM_XSEC_SECTORES_BAB` | **`C4`** | `100.0%` | `0.056` (`0.191`) | `0.048` | `-0.3294` / `-0.132` | `0.0%` | `0.0%` |
| `FAM_CREDITO_FTQ_ROTACION` | **`C2`** | `100.0%` | `0.557` (`1.887`) | `0.53` | `0.0345` / `-0.0113` | `10.0%` | `9.6%` |
| `FAM_ESTAC_METALES_ENERGIA` | **`C1`** | `60.4%` | `0.892` (`3.019`) | `0.881` | `0.0748` / `0.046` | `16.7%` | `16.0%` |
| `FAM_GLOBAL_DUAL_MOM` | **`C4`** | `96.3%` | `0.574` (`1.945`) | `0.567` | `0.5114` / `0.1094` | `0.0%` | `0.0%` |
| `FAM_CURVA_TASAS_STEEPENER` | **`C4`** | `96.0%` | `-0.625` (`-2.137`) | `-0.918` | `-0.0189` / `0.0115` | `0.0%` | `0.0%` |
| `FAM_COMMOD_XSEC_MOM` | **`C4`** | `100.0%` | `-0.246` (`-0.843`) | `-0.281` | `-0.037` / `-0.0335` | `0.0%` | `0.0%` |
| `FAM_METALES_RATIO_MACRO` | **`C4`** | `96.4%` | `-0.195` (`-0.666`) | `-0.273` | `-0.0398` / `-0.0722` | `0.0%` | `0.0%` |
| `FAM_EVENTOS_FOMC_DRIFT` | **`C2`** | `9.3%` | `0.446` (`1.505`) | `0.281` | `0.1402` / `0.0169` | `5.0%` | `4.8%` |
| `FAM_SECTORES_XSEC_MOM` | **`C4`** | `100.0%` | `-0.287` (`-0.971`) | `-0.306` | `0.1047` / `0.014` | `0.0%` | `0.0%` |
| `FAM_BONOS_METALES_MOM_ACTIVO` | **`C1`** | `92.8%` | `0.855` (`2.895`) | `0.81` | `0.032` / `0.0292` | `16.7%` | `16.0%` |
| `FAM_FX_G10_TREND_ACTIVO` | **`C4`** | `100.0%` | `-0.472` (`-1.527`) | `-0.61` | `-0.0477` / `0.0331` | `0.0%` | `0.0%` |

**Aporte al referente:** unifica las `21` fuentes de EdgeLab bajo `confianza_v3` + evaluador prop FTMO/Lucid y calibra de forma causal tanto la retención OOS esperada por banda como el riesgo diario `B*` óptimo bajo mezcla bayesiana de incertidumbre.
