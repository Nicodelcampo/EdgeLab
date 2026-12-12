# FABRICA_PRIMAS_PROP_V2: Tanda 2 de Primas Ortogonales para Props (resultado, 2026-12-06)

Estado: RESULTADO — Etapa EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`CONFIRMA`**, corrida `66.9s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**

> **AFECTADO por K71 (2026-12-09)**: fabrica_primas_prop.cargar_cme_d1_limpio armaba D1 de CME sin ajuste de roll (vía m1_largo.cargar, invisible para la búsqueda del nombre de archivo); sensibilidad chica en DESC+REP (canasta 1,136 → 1,123). Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-09: cargador ajusta por razón; primas_holdout_a6 mide la versión ajustada. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

## 1. Tamizado Anti-Ruido Tanda 2 (`2011–2026-09`)

Criterio causal en `DESC`: `Sh > 0,15`, `Sh_2x > 0` y `|corr_cola_izq_5%| <= 0,25` contra `Carril2_Sell16`.

| Familia V2 | Banda | `DESC Sh` | `DESC Sh 2x` | `REP Sh` | `DR Sh` (`t`) | `% meses +` | `p_placebo` | `corr` / `cola 5%` | Pasa |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `FAM_XSEC_FX_G10_MEANREV` | `C4_DESCARTE` | `-0.328` | `-0.797` | `-0.28` | **`-0.317`** (`-1.03`) | `45.4%` | `0.7647` | `0.1521` / **`0.0414`** | NO |
| `FAM_XSEC_SECTORES_BAB` | `C4_DESCARTE` | `0.147` | `0.138` | `-0.252` | **`0.056`** (`0.19`) | `50.4%` | `0.3137` | `-0.3294` / **`-0.132`** | NO |
| `FAM_CREDITO_FTQ_ROTACION` | `C2_MEDIA` | `0.373` | `0.344` | `1.238` | **`0.557`** (`1.89`) | `58.9%` | `0.1176` | `0.0345` / **`-0.0113`** | **SI** |
| `FAM_ESTAC_METALES_ENERGIA` | `C1_ALTA` | `0.772` | `0.763` | `1.276` | **`0.892`** (`3.02`) | `39.0%` | `0.0392` | `0.0748` / **`0.046`** | **SI** |
| `FAM_GLOBAL_DUAL_MOM` | `C2_MEDIA` | `0.448` | `0.44` | `0.996` | **`0.574`** (`1.94`) | `61.7%` | `0.1765` | `0.5114` / **`0.1094`** | **SI** |

## 2. Prueba 1: `CANASTA_V2_NUEVAS_DR` (`2011–2026-09 DESC+REP`)

- **Sobreviven el tamiz `DESC`:** `3/5` (FAM_CREDITO_FTQ_ROTACION, FAM_ESTAC_METALES_ENERGIA, FAM_GLOBAL_DUAL_MOM).
- **Canasta V2 `1x`:** Sharpe **`0.993` (`t = 3.41`, `q_BH = 0.000321`)** | `% meses + = 62.4%` | racha `3m` | `MDD@10% = -15.57%` | `p_placebo = 0.0196`.
- **Estrés `2x`:** Sharpe **`0.971`** | `corr_cola_izq_5% = 0.0602`.

## 3. Prueba 2: `CARTERA_MAESTRA_PROP_V2` (`2020–2026-09 DESC+REP`)

- **Diversificación efectiva (`N_eff`):** **`4.56`** (vs `4,13` de `MAESTRA_V1`) | Empírico puro: Sh **`1.746`** (`q_BH = 0.000116`).

| Cartera (`Base_10x` calibrada en vivo) | `Sh vivo` | `% meses +` | Racha | `FTMO 100K sd_750 EV/m` (`P(cob)` / `Q_DLL`) | Mejor `FTMO EV/m` | `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Lucid 150K sd_600` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`A_Solo_Carril2`** | **`0.5`** | **`61.7%`** | `3m` | `$175/m` (`0.314` / `0.567`) | **`$256/m`** (`sd_1250`) | `$72/m` (`0.171`) | `$72/m` |
| **`D_Hibrida_70_30`** | **`0.765`** | **`61.7%`** | `4m` | `$311/m` (`0.473` / `0.311`) | **`$590/m`** (`sd_1250`) | `$149/m` (`0.244`) | `$119/m` |
| **`CARTERA_MAESTRA_V1`** | **`0.816`** | **`66.7%`** | `4m` | `$332/m` (`0.545` / `0.252`) | **`$496/m`** (`sd_1250`) | `$142/m` (`0.248`) | `$111/m` |
| **`CARTERA_MAESTRA_V2`** | **`0.812`** | **`61.7%`** | `4m` | `$310/m` (`0.515` / `0.322`) | **`$586/m`** (`sd_1250`) | `$170/m` (`0.276`) | `$117/m` |

**Aporte al referente:** amplía la fábrica de primas ortogonales (Tanda 2 sobre `28` activos) elevando `N_eff` a `4.56` e integrando las patas sobrevivientes verificadas a `2x` costos en el evaluador prop (`veredicto=CONFIRMA`).
