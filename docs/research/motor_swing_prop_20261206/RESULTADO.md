# MOTOR_SWING_MULTIACTIVO_PROP: Motor Swing Multi-Activo CME D1 (resultado, 2026-12-06)

Estado: RESULTADO — EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`NO_CONFIRMA`**, corrida `37.1s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**

- Celdas evaluadas (`5` mecanismos D1 × `14` futuros CME): **`70`** → **`70/70`** cumplen `friccion/R <= 0,05`.

## 1. Top 15 Celdas Swing D1 (`2008–2026 DESC+REP`, por Sharpe Neto)

| Celda (`Mecanismo__Inst`) | Clase | `Ops` DR | `Fric/R` | `R/op Neto` | Sh Neto | Sh Bruto | `t` Neto |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`SWING_IBS_LONG_TREND__NQ`** | `Equity` | `385` | `0.0099` | `+0.0897` | **`0.714`** | `0.801` | `2.67` |
| **`SWING_TSMOM_3H__NQ`** | `Equity` | `488` | `0.0099` | `-0.0022` | **`0.608`** | `0.638` | `2.28` |
| **`SWING_DONCHIAN_55_20__CL`** | `Energy` | `50` | `0.0083` | `+0.3492` | **`0.55`** | `0.557` | `2.03` |
| **`SWING_IBS_LONG_TREND__ES`** | `Equity` | `380` | `0.0148` | `+0.0634` | **`0.507`** | `0.64` | `1.9` |
| **`SWING_DONCHIAN_55_20__NQ`** | `Equity` | `54` | `0.0099` | `+0.3158` | **`0.368`** | `0.378` | `1.38` |
| **`SWING_TSMOM_3H__6E`** | `FX` | `601` | `0.0116` | `-0.0121` | **`0.316`** | `0.363` | `1.18` |
| **`SWING_VOL_EXP_CONT__RTY`** | `Equity` | `22` | `0.0057` | `+0.1652` | **`0.279`** | `0.298` | `0.73` |
| **`SWING_DONCHIAN_55_20__6E`** | `FX` | `57` | `0.0116` | `+0.1543` | **`0.263`** | `0.275` | `0.98` |
| **`SWING_DONCHIAN_55_20__ES`** | `Equity` | `54` | `0.0148` | `+0.0214` | **`0.246`** | `0.259` | `0.92` |
| **`SWING_TSMOM_3H__GC`** | `Metals` | `558` | `0.0136` | `+0.0001` | **`0.239`** | `0.289` | `0.89` |
| **`SWING_TSMOM_3H__CL`** | `Energy` | `578` | `0.0083` | `+0.0062` | **`0.231`** | `0.263` | `0.85` |
| **`SWING_IBS_LONG_TREND__GC`** | `Metals` | `284` | `0.0136` | `+0.0292` | **`0.216`** | `0.323` | `0.8` |
| **`SWING_TOM_LONG__GC`** | `Metals` | `159` | `0.0136` | `+0.0628` | **`0.211`** | `0.284` | `0.78` |
| **`SWING_TSMOM_3H__ES`** | `Equity` | `505` | `0.0148` | `-0.0120` | **`0.21`** | `0.251` | `0.79` |
| **`SWING_DONCHIAN_55_20__RTY`** | `Equity` | `27` | `0.0057` | `-0.1278` | **`0.196`** | `0.201` | `0.51` |

## 2. Prueba 1: `MOTOR_SWING_CME_WF` (`2014–2026-09` OOS Causal `DESC+REP`)

- **Sharpe OOS (`DESC+REP`):** **`-0.056` (`t = -0.17`, `q_BH = 0.568019`)** | `DESC=0.065` | `REP=-0.521`.
- **Estabilidad mensual:** **`52.6%` meses positivos**, peor racha `4` meses | **`p_placebo_wf = 0.6275`** (`med_nulo = -0.004`).

| `FTMO Swing 100K` (`sd_USD`) | `P(cobro) 0.5x` | `EV/m 0.5x` | `Q_DLL 0.5x` | `P(cobro) 1.0x` | `EV/m 1.0x` | `EV/m 0.0x` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sd_750` | `0.141` | **`$38/m`** | `0.468` | `0.133` | `$33/m` | `$43/m` |
| `sd_1000` | `0.123` | **`$53/m`** | `0.510` | `0.117` | `$45/m` | `$60/m` |
| `sd_1250` | `0.085` | **`$17/m`** | `0.681` | `0.082` | `$9/m` | `$28/m` |

## 3. Prueba 2: Aporte Marginal sobre `Carril2_Sell16` (`2014–2026-09 DESC+REP`, igual vol)

- **Correlación diaria `MOTOR_SWING_CME_WF` vs `Carril2_Sell16`:** **`0.1748`**.
- **`Carril2_Sell16` sola:** Sh **`0.626`** (`t=1.93`), `63.2%` meses +, peor racha `3m` | FTMO `0.5x` mejor `EV/mes = $150` (`P(cobro)=0.138`).
- **`COMBO_50_50_EQVOL`:** Sh **`0.372` (`t=1.15`, `q_BH=0.251392`)**, `60.5%` meses +, peor racha `4m` | FTMO `0.5x` mejor `EV/mes = $74` (`P(cobro)=0.189`).

**Aporte al referente:** extiende el motor causal a `14` futuros CME en `5` clases de activo bajo marco `D1` con stop `2,0 * ATR20`, cuantificando tanto su rendimiento independiente como su aporte marginal ortogonal junto a `Carril2_Sell16` (`veredicto=NO_CONFIRMA`).
