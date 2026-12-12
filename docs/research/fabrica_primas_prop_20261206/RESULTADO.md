# FABRICA_PRIMAS_PROP: Fábrica Modular de Primas Ortogonales para Props (resultado, 2026-12-06)

Estado: RESULTADO — Etapa EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`CONFIRMA`**, corrida `85.1s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**

> **AFECTADO por K71 (2026-12-09)**: fabrica_primas_prop.cargar_cme_d1_limpio armaba D1 de CME sin ajuste de roll (vía m1_largo.cargar, invisible para la búsqueda del nombre de archivo); sensibilidad chica en DESC+REP (canasta 1,136 → 1,123). Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-09: cargador ajusta por razón; primas_holdout_a6 mide la versión ajustada. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

## 1. Tamizado Anti-Ruido de las `5` Familias Nuevas (`2011–2026-09`)

Criterio causal en `DESC`: `Sh > 0,15`, `Sh_2x > 0` y `|corr_cola_izq_5%| <= 0,25` contra `Carril2_Sell16`.

| Familia | Banda | `DESC Sh` | `DESC Sh 2x` | `REP Sh` | `DR Sh` (`t`) | `% meses +` | `p_placebo` | `corr` / `cola 5%` | Pasa |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `FAM_CALENDARIO_FLUJOS` | `C1_ALTA` | `1.183` | `0.906` | `0.634` | **`1.043`** (`3.53`) | `63.1%` | `0.0196` | `0.0385` / **`-0.0508`** | **SI** |
| `FAM_XSEC_FX_G10` | `C4_DESCARTE` | `-0.985` | `-1.156` | `-0.684` | **`-0.923`** (`-2.99`) | `37.6%` | `0.9804` | `-0.1061` / **`-0.0919`** | NO |
| `FAM_XSEC_CME_NO_EQ` | `C4_DESCARTE` | `0.032` | `-0.064` | `0.143` | **`0.055`** (`0.19`) | `46.1%` | `0.6078` | `-0.0965` / **`-0.0758`** | NO |
| `FAM_SQX_BLOQUES_NO_EQ` | `C4_DESCARTE` | `-0.376` | `-0.626` | `-0.846` | **`-0.475`** (`-1.63`) | `31.9%` | `0.9216` | `-0.1743` / **`-0.073`** | NO |
| `FAM_CTA_TREND_NO_EQ_FX` | `C4_DESCARTE` | `-0.073` | `-0.196` | `-0.007` | **`-0.058`** (`-0.2`) | `43.3%` | `0.6078` | `-0.0343` / **`-0.0233`** | NO |

## 2. Prueba 1: `CANASTA_NUEVAS_PRIMAS_DR` (`2011–2026-09 DESC+REP`)

- **Sobreviven el tamiz `DESC`:** `1/5` (FAM_CALENDARIO_FLUJOS).
- **Canasta `1x`:** Sharpe **`1.027` (`t = 3.53`, `q_BH = 0.000205`)** | `% meses + = 63.1%` | peor racha `5m` | `MDD@10% = -10.51%` | `p_placebo = 0.0196`.
- **Estrés `2x` costos:** Sharpe **`0.769`** | **`corr_cola_izq_5%` vs `Carril2` = `-0.0507`**.

## 3. Prueba 2: `CARTERA_MAESTRA_PROP_ORTOGONAL` (`2020–2026-09 DESC+REP`, Empaquetador K28)

- **Diversificación efectiva (`N_eff`):** **`4.13`** (vs `4,6` de `D_Hibrida_70_30` anterior) | Empírico puro: Sh **`1.968`** (`q_BH = 1.4e-05`).

| Cartera (`Base_10x` calibrada en vivo) | `Sh vivo` | `% meses +` | Racha | `FTMO 100K sd_750 EV/m` (`P(cob)` / `Q_DLL`) | Mejor `FTMO EV/m` | `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Lucid 150K sd_600` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`A_Solo_Carril2`** | **`0.5`** | **`61.7%`** | `3m` | `$175/m` (`0.314` / `0.567`) | **`$256/m`** (`sd_1250`) | `$72/m` (`0.171`) | `$72/m` |
| **`D_Hibrida_70_30`** | **`0.765`** | **`61.7%`** | `4m` | `$311/m` (`0.473` / `0.311`) | **`$590/m`** (`sd_1250`) | `$149/m` (`0.244`) | `$119/m` |
| **`CARTERA_MAESTRA_PROP`** | **`0.814`** | **`66.7%`** | `4m` | `$331/m` (`0.543` / `0.253`) | **`$488/m`** (`sd_1000`) | `$144/m` (`0.250`) | `$109/m` |

## 4. Diagnóstico Exploratorio (`NO decide veredicto`): ¿Sirve usar R:R Negativo (`TP < SL`) para pasar props?

Evaluación sobre los 4 bloques SQX D1 en los 9 futuros no-equity (`DESC`), comparando `SL = 2,0 ATR` con `TP = 1,0 ATR` (`0,5:1`), `2,0 ATR` (`1:1`) y `4,0 ATR` (`2:1`), tanto en bruto histórico como **re-centrado a igual `Sharpe = 0,50`** (para aislar el efecto puro de asimetría/tasa de acierto en reglas prop):

| Perfil (`SQX D1`) | `Sh raw DESC` | Skew diaria | A igual `Sh=0,50`: `FTMO sd_1000 P(cobro)` / `EV/m` / `Q_DLL` | A igual `Sh=0,50`: `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Raw DESC FTMO EV/m` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`RR_05_1`** | `-0.495` | `-0.332` | `0.131` / **`$108/m`** / `0.691` | `$-30/m` (`0.050`) | `$-107/m` |
| **`RR_10_1`** | `-0.276` | `0.119` | `0.185` / **`$178/m`** / `0.547` | `$-18/m` (`0.061`) | `$-38/m` |
| **`RR_20_1`** | `-0.092` | `0.154` | `0.158` / **`$138/m`** / `0.582` | `$5/m` (`0.078`) | `$-17/m` |

**Aporte al referente:** consolida una fábrica modular de 5 primas económicas ortogonales reutilizando bloques SQX/AlgoCloud/EdgeLab, filtra por costos `2x`, placebo y correlación en cola izquierda `5%`, integra una cartera prop con `N_eff=4.13` (`veredicto=CONFIRMA`) y aísla empíricamente el efecto de R:R negativo en reglas prop.
