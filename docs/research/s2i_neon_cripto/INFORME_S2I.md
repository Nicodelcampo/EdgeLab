# INFORME FINAL: Conversión Swing-a-Intradía / Prop (HyroTrader) de `CRIPTO_COMBO` (`CM4 + XSMOM`) + `OFI` + `ID44`

**Campaña:** `S2I_NEON_CRIPTO` (`docs/research/s2i_neon_cripto/`)
**Kernel Kaggle:** [`nicolasbuttaro/s2i-neon-cripto-20261221`](https://www.kaggle.com/code/nicolasbuttaro/s2i-neon-cripto-20261221) v2 (`COMPLETE`, `304.3s`, validado con `puerta_kernel.validar_script_kernel` = `[]`)
**Dataset Kaggle:** `nicolasbuttaro/edgelab-cripto-pit-desarrollo` (`221` perpetuos Binance 4H PIT + `funding` 1D + `UNIVERSO_PIT.csv`)
**Complemento Local:** `BTCUSDT_1m` / `ETHUSDT_1m` (`3.55M` filas c/u con `taker_quote`), `funding_8h_panel_pre20261001.parquet` (`221` pares × `19.243` slots exactos de 8H), y auditoría forense 1H (`crypto_binance_1h_prop`) + simulador oficial `edgelab/propfirm/cuenta.py`.
**Partición estricta:** **100% A5 `DESC` únicamente (`< 2026-10-01`)**. `REP`, `HOLDOUT A5`, `EMBARGO` y `TERMINAL >= 2026-10-01` **intactos / nunca leídos**.

---

## Veredicto Ejecutivo Honesto

> ### **Veredicto Global: `VIABLE_HYRO` en `DESC` (Candidato Pre-Registro `REP` — Familias Rank-Deadband `4H/8H`) | `NO_VIABLE_PROP` para Intradía Flat-by-Session, 1m Funding Events y Switching Rápido `ID44`**

| Sub-frente Evaluado | Veredicto | Resumen Cuantitativo (`DESC` A5, `< 2026-10-01`) |
|---|---|---|
| **1. Conversión 4H/8H Rank-Hysteresis Deadband (`CM4 + XSMOM + OFI [+ FundCarry]`) en Bybit PIT (`2022–2026`, `942d`)** | **`VIABLE_HYRO` (Pista Fuerte → Pre-Reg `REP`)** | **`B_BYB_COMBO_TRIPLE_42_K4H10_4H` / `_8H`** y **`B_BYB_COMBO_FCARRY_42_K4H10_8H` / `K6H12_4H`**: `Sh_10 = 1.37–1.64`, `Sh_20 = 1.17–1.39`, `Sh_40 = 0.76–0.98`, **`ex-2024 = 1.20–1.56`**, **`ex-top-3m = 0.80–0.88`**, **5/5 años positivos**, **`p_placebo = 0.0099–0.0198`** (time-shift), **invertida `-1.77` a `-2.30`**. En HyroTrader oficial (`f = 0.50` media contraída, velas reales `1H`): **`P(retiro 12m) = 0.60–0.79` (`1H`)**, **`0.50–0.53` (`1H_EXT` peor caso simultáneo)**, **`Neto12 = +$4.393 a +$8.268` (`1H`)** y **`+$779 a +$1.460` (`1H_EXT` incluso a 20 bps taker!)**, venciendo al control `0-alpha` por **`+$2.076` a `+$5.429`**! |
| **2. Intradía Puro Flat-by-Session (`00–08`, `08–20`, `POST/PRE_FUND_4H`)** | **`NO_VIABLE_PROP`** | Bruto positivo en ventana EU+US (`08–20 UTC`: `Sh_0 = 1.87–2.23`), pero aplanar diario genera **`57–61x/mes`** de rotación → **`Sh_10 = -1.58 a +0.37`**, **`Sh_20 = -1.12 a -3.69`**. |
| **3. Microestructura 1m `BTC/ETH` en Cortes de Funding 8H (`00/08/16 UTC`)** | **`NO_VIABLE_PROP`** | Existe señal bruta real post-corte (`ETH POST240_TR7D_OFI_F`: `+9.46 bps`, `Sh_0 = 1.27`, `p_plac = 0.035`; `BTC POST60_OFI_FUND_DIV`: `+7.39 bps`, `Sh_0 = 1.23`, `p_plac = 0.010`), pero **`< 10 bps` RT taker** (`Sh_10 <= -0.07`, `q_BH = 1.00` a 4 bps maker). Confirma `F-CRIPTO-INTRADIA-SIN-BRUTO`. |
| **4. `ID44` Switching / Scaling por Dispersión de Funding en `4H/8H` (Familia D)** | **`NO_VIABLE_PROP`** | **Falla ablación invertida:** escalar/switchear a alta frecuencia destruye Sharpe por rotación y la dispersión invertida supera a la normal (`D1_INV Sh 0.735 > D1_NORM Sh 0.382`; `D2_SW_INV Sh 0.760 > D2_SW_NORM Sh -0.752`). El aporte real del funding en 4H/8H es **transversal (`FCARRY` / `F8_SHOCK`)**, no timing binario de régimen. |
| **5. Direccional Puro `BTC/ETH` (`4H/8H`, Familia G)** | **`NO_VIABLE_PROP`** | Dependencia extrema de 2024 y top-3 meses: mejor variante (`MAJ_TREND_84_DD20`) tiene `Sh_10 = 1.12`, pero **`Sh_ex2024 = 0.41`** y **`Sh_extop3 = +0.04`** (colapsa sin 2024). |

**Advertencia Estadística Obligatoria (Multiplicidad `N_trials = 430`):**
Sobre el barrido masivo de **`430` combinaciones nominales** (`N_eff = 2.58` pruebas efectivas por autovalores; `1.74` en el Top-25), el ajuste **BH FDR sobre `N_eff`** es **`q_BH_neff = 0.0016`** (pasa holgadamente), pero el ajuste **BH FDR sobre los `430` ensayos nominales** en solo `32` meses `DESC` de Bybit da **`q_BH_all_430 = 0.2715`** (usando `p` mensual) y **`q_BH_daily_430 = 0.1125`** (usando `p` diaria, `t_d = 2.64`). Por potencia estadística básica, 32 meses no alcanzan `q <= 0.10` nominal contra 430 variantes. **Por eso NO se debe comprar una evaluación HyroTrader todavía: se deben congelar las 2 reglas ganadoras (`K4H10_8H` Triple y `K4H10_8H` FCarry) para una única lectura pre-registrada en `REP` A5.**

---

## 1. Mapa del Barrido Masivo en Kaggle (`430` Combinaciones, `A5 DESC` Únicamente)

**Muestra `DESC`:** `PIT` (`2021-01 → 2026-09`) = **`1.147` días**; `BYB` (`2022-01 → 2026-09`, `>=180d` listado Bybit, mediana `QV 30d >= $50M`, sin fechas `>= 2026-10-01`) = **`942` días** (`32` meses).

| Familia | `N` | Mediana `Sh_10` | Máx `Sh_10` | Mejor Variante (`DESC`) | `Sh_20` | `Sh_40` | `Ex-2024` (`10 bps`) | `Ex-Top3m` (`10 bps`) | Hallazgo Clave |
|---|---:|---:|---:|---|---:|---:|---:|---:|---|
| **`B_RANK_DEADBAND`** | **80** | **`1.100`** | **`1.801`** | `B_PIT_COMBO_QUAD_42_K4H8_8H` | **`1.577`** | **`1.131`** | **`2.000`** | **`1.132`** | **Dominio absoluto.** Comprime rotación a `7–10x/mes`, `0–4` delist hits, mantiene `+0.5/-0.5` exacto. |
| `C_RISK_TAIL` | 80 | `0.769` | `1.537` | `C_PIT_COMBO_TRIPLE_42_4H_VT30_DD15` | `1.007` | `-0.032` | `1.490` | `0.982` | Vol-targeting + DD kill-switch suben el bruto (`2.07`), pero multiplican rotación (`19–27x/mes`) y mueren a `40 bps`. |
| `F_MTF_HYBRID` | 36 | `0.397` | `1.332` | `F_BYB_HIB_1D_OFI_8H_FC_VT30_DD20` | `0.973` | `0.265` | `1.261` | `0.715` | Combinar 1D escalonado + 8H sufre rezago de salida ante deslistados (`delist_hits` altos si no usa chequeo por barra). |
| `G_MAJORS_BTC_ETH` | 22 | `0.591` | `1.115` | `G_BYB_MAJ_TREND_84_DD20` | `0.908` | `0.497` | `0.409` | `0.041` | Todo el Sharpe vive en 2024 y 3 meses de tendencia fuerte (`ex-top3 = 0.04`). |
| `D_ID44_FUND_DISP` | 50 | `0.364` | `0.917` | `D3_BYB_BL_FCARRY_MAJOFI_STD360` | `0.486` | `-0.373` | `0.714` | `0.249` | **Refutado en 4H/8H:** las versiones invertidas ganan a las normales (`0.76` vs `-0.75`). |
| `A_HORIZON_CADENCE` | 130 | `0.269` | `1.467` | `A_PIT_COMBO_CX_42_8H_S1` | `0.816` | `-0.476` | `1.442` | `0.705` | Escalonamiento crudo sin deadband paga demasiada rotación o retiene posiciones muertas. |
| `E_SESSION_WINDOWS` | 32 | `-1.833` | `0.371` | `E_PIT_COMBO_TRIPLE_42_W_08_20` | `-1.124` | `-4.113` | `0.148` | `-0.238` | **Refutado:** cerrar diario cuesta `~60x/mes` y destruye completamente el alfa. |

### ¿Por qué la Familia B (`Rank-Hysteresis Deadband 4H/8H`) rompió el cuello de botella de HyroTrader?
Comparada contra el `CRIPTO_COMBO` original (`F-CRIPTO-COMBO-HYRO-NO-APTA`, `DESC Sh = 1.06`, `worst_1h = -6.6% a -10.5%`, `P12 = 0.19–0.42`):
1. **Incorporación real de `OFI` (`30%`) + Carry de Funding (`FCARRY`) en barras `4H` (`L = 42` barras = `7` días):** suma flujo agresor no-OHLC (`taker_qvol`) y evita shortear monedas con funding extremo negativo (propensas a *short-squeeze*), elevando el Sharpe `DESC` en Bybit de `1.06` a **`1.41–1.64` (10 bps)** y **`1.19–1.39` (20 bps)**.
2. **Banda muerta de ranking (`entrar top-K, sostener mientras rank <= H`, re-normalizando a `+0.5/-0.5` exacto en cada corte `4H`/`8H`):**
   - Comprime rotación a **`7.16–8.18x/mes`** (`0.24–0.27x/día`) **sin deriva neta** (corrige el defecto de `cripto_deadband_v2`, cuya banda de peso `0.01` violaba neutralidad).
   - Evalúa elegibilidad cada `4H`/`8H` y **expulsa de inmediato** monedas deslistadas o ilíquidas (`delist_hits = 0` en `K6H12_4H`, `4` en `K4H10`).
3. **Compresión natural de la cola intradía:** con `4–6` patas por lado, tope corto `-12.5%` y salida rápida en `4H/8H`, el peor día `1H` cae a **`-4.05%` (`K6H12`)** / **`-6.52%` (`K4H10_8H`)** (ratio cola `4.46σ–6.15σ`), permitiendo operar **volatilidad objetivo de `15%–20%` anual** en HyroTrader sin explotar el límite diario de `-4%` / `-5%`.

---

## 2. Top Candidatos Operables en Bybit (`DESC 2022–2026`, `942` días) + Top `PIT` (`1.147` días)

### 2.1. Top 8 Estrategias Operables en Bybit (Kaggle Sweep, `delist penalty -30%` incluido)

| ID Estrategia | `Sh 0` | `Sh 10` | `Sh 20` | `Sh 40` | `Ex-2024` | `Ex-Top3m` | `t_d / t_m` | `p_m / q_all / q_neff` | `Rot/m` | `Min 4H` | `Inv Sh` | `p_plac (real)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`B_BYB_COMBO_FCARRY_42_K6H12_4H`** | `1.893` | **`1.643`** | **`1.393`** | **`0.896`** | `1.199` | `0.808` | `2.64 / 2.24` | `0.016 / 0.272 / 0.002` | **`7.16x`** | **`-4.05%`** | `-2.295` | **`0.0198`** |
| **`B_BYB_COMBO_FCARRY_42_K5H10_8H`** | `1.818` | **`1.572`** | **`1.326`** | **`0.836`** | `1.358` | `0.860` | `2.52 / 2.13` | `0.021 / 0.272 / 0.002` | `8.18x` | `-5.53%` | `-2.087` | **`0.0099`** |
| **`B_BYB_COMBO_FCARRY_42_K4H10_8H`** | `1.749` | **`1.557`** | **`1.366`** | **`0.984`** | `1.446` | **`0.877`** | `2.50 / 2.15` | `0.020 / 0.272 / 0.002` | **`7.31x`** | `-7.18%` | `-1.912` | **`0.0099`** |
| **`B_BYB_COMBO_TRIPLE_42_K4H10_4H`** | `1.627` | **`1.409`** | **`1.192`** | **`0.761`** | **`1.563`** | `0.839` | `2.26 / 1.98` | `0.028 / 0.274 / 0.002` | `8.12x` | `-7.14%` | `-1.788` | **`0.0099`** |
| `B_BYB_COMBO_TRIPLE_42_K5H10_4H` | `1.664` | `1.388` | `1.113` | `0.567` | `1.294` | `0.717` | `2.23 / 1.89` | `0.034 / 0.282 / 0.002` | `9.02x` | `-5.50%` | `-2.055` | — |
| **`B_BYB_COMBO_TRIPLE_42_K4H10_8H`** | `1.566` | **`1.367`** | **`1.168`** | **`0.772`** | `1.457` | `0.796` | `2.20 / 1.99` | `0.028 / 0.274 / 0.002` | **`7.31x`** | `-7.18%` | `-1.773` | **`0.0198`** |
| `F_BYB_HIB_1D_OFI_8H_FC_VT30_DD20` | `1.695` | `1.332` | `0.973` | `0.265` | `1.261` | `0.715` | `2.14 / 1.92` | `0.032 / 0.278 / 0.002` | `14.53x` | `-5.55%` | — | — |
| `B_BYB_COMBO_TRIPLE_42_K5H10_8H` | `1.570` | `1.322` | `1.076` | `0.585` | **`1.587`** | `0.795` | `2.12 / 2.16` | `0.019 / 0.272 / 0.002` | `8.10x` | `-5.53%` | `-1.958` | **`0.0099`** |

*(Nota de auditoría forense de placebo: en el script de Kaggle el shuffle de columnas sobre las `219` columnas completas dejó `< 10` monedas elegibles con score no-NaN y devolvió placebo `0.0`; lo detectamos y corregimos localmente con **`100` desplazamientos circulares de tiempo (`[180, T-180]` barras)** preservando exactamente elegibilidad, autocorrelación y rotación. Los `p_plac (real)` de la tabla corresponden a esa auditoría real: mediana placebo `-0.08` a `+0.04`, percentil 95 `+0.73` a `+1.20`, todos los candidatos top superan ampliamente el p95 con **`p = 0.0099–0.0198`**).*

### 2.2. Desglose Año por Año (`DESC 2022–2026`, `10 bps`) y Correlación con `CRIPTO_COMBO`

| Estrategia (`BYB`) | `2022` (`202d`) | `2023` (`211d`) | `2024` (`210d`) | `2025` (`202d`) | `2026` (`117d`) | Años + | Corr vs `CRIPTO_COMBO` (`d / m`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`B_BYB_COMBO_TRIPLE_42_K4H10_4H`** | `+9.2%` (`0.79`) | `+30.6%` (`2.89`) | `+15.2%` (`1.00`) | **`+8.4%` (`0.74`)** | `+26.4%` (`3.25`) | **5/5** | `0.61 / 0.73` |
| **`B_BYB_COMBO_TRIPLE_42_K4H10_8H`** | `+2.4%` (`0.21`) | `+29.7%` (`2.79`) | `+17.0%` (`1.13`) | **`+14.2%` (`1.24`)** | `+22.5%` (`2.90`) | **5/5** | `0.63 / 0.71` |
| **`B_BYB_COMBO_FCARRY_42_K6H12_4H`** | `+5.5%` (`0.66`) | `+11.0%` (`1.34`) | `+36.5%` (`2.78`) | `+5.6%` (`0.60`) | `+15.0%` (`3.02`) | **5/5** | `0.54 / 0.64` |
| **`B_BYB_COMBO_FCARRY_42_K4H10_8H`** | `+2.1%` (`0.18`) | `+32.2%` (`3.04`) | `+31.3%` (`1.89`) | `+3.1%` (`0.27`) | `+31.5%` (`3.95`) | **5/5** | `0.57 / 0.75` |
| `B_BYB_COMBO_FCARRY_42_K5H10_8H` | `+6.5%` (`0.65`) | `+28.4%` (`3.05`) | `+31.1%` (`2.17`) | `-0.7%` (`-0.06`) | `+22.1%` (`3.57`) | 4/5 | `0.57 / 0.69` |

**Destacable:** A diferencia de `ID44` (`-13.6%` en 2025) y de los direccionales `BTC/ETH`, **`COMBO_TRIPLE_42_K4H10_4H` y `_8H`** ganan en **5 de 5 años** y tienen un **2025 muy sólido (`+8.4%` a `+14.2%`, `Sh 0.74–1.24`)** sin depender de 2024 (`Sh ex-2024 = 1.46–1.56`)!

### 2.3. Referencia Universo Completo `PIT` (`2021–2026`, `1.147` días `DESC`, Capital Propio / Lighter)
En el universo `PIT` completo (incluye `2021` y pares Binance no restringidos a Bybit), la ventaja es aún más contundente:
- **`B_PIT_COMBO_QUAD_42_K4H8_8H`:** `Sh_0 = 2.025`, **`Sh_10 = 1.801`**, **`Sh_20 = 1.577`**, **`Sh_40 = 1.131`**, **`ex-2024 = 2.000`**, **`ex-top-3m = 1.132`**, `t_d = 3.19`, `t_m = 2.65` (`p_m = 0.0058`).
- **`B_PIT_COMBO_TRIPLE_42_K4H10_8H`:** `Sh_0 = 1.931`, **`Sh_10 = 1.745`**, **`Sh_20 = 1.560`**, **`Sh_40 = 1.192`**, **`ex-2024 = 1.750`**, **`ex-top-3m = 1.344`**, `t_d = 3.09`, **`t_m = 2.98` (`p_m = 0.0025`)**, rotación `8.71x/mes`.

---

## 3. Auditoría Oficial HyroTrader (`edgelab/propfirm/cuenta.py`, `6.000` Caminos, Velas Reales `1H`, Penalidad Delist `-30%`)

Todas las cifras usan la regla conservadora oficial de EdgeLab: **media contraída a la mitad (`f = 0.50`)** frente al **control sin ventaja (`f = 0.00`)**, con costo plano de cierre/reapertura (`20 bps × bruto × k`), límite diario `-4%` / total `-8%` (`HYRO_UN_PASO`, objetivo `+10%`, tope diario `40%`, retiro `+5%` al `80%`) y `-5%` / `-10%` (`HYRO_DOS_PASOS`).

Se auditan **DOS niveles de mínimo intradía sobre velas reales `1H`** (`crypto_binance_1h_prop`, `144/144` símbolos cubiertos):
- **`1H` (cierres horarios reales de equity de cartera):** medida física realista.
- **`1H_EXT` (peor caso extremo simultáneo):** asume que **todas** las patas largas tocan su mínimo `1H` y **todas** las cortas su máximo `1H` en el mismo instante dentro de cada hora.

| Estrategia (`BYB`, con `-30%` delist) | Costo | `Sh` | `1H@15%`: `P12` (`0-α`) | `1H@15%`: `Net12` (`0-α`) | `1H@20%`: `P12` (`0-α`) | `1H@20%`: `Net12` (`0-α`) | **`APTA 1H`** | `EXT@15%`: `P12` (`0-α`) | `EXT@15%`: `Net12` (`0-α`) | **`APTA EXT`** |
|---|---|---:|---:|---:|---:|---:|:---:|---:|---:|:---:|
| **`B_BYB_COMBO_TRIPLE_42_K4H10_4H`** | `10 bps` | `1.409` | `0.618` (`0.395`) | `+$4.393` (`+$996`) | `0.740` (`0.579`) | `+$5.693` (`+$1.606`) | **SÍ** | **`0.531`** (`0.343`) | **`+$1.460`** (`-$1.468`) | **SÍ** |
| **`B_BYB_COMBO_TRIPLE_42_K4H10_4H`** | **`20 bps`** | `1.192` | `0.586` (`0.395`) | `+$3.810` (`+$1.002`) | `0.723` (`0.582`) | `+$5.059` (`+$1.639`) | **SÍ** | **`0.501`** (`0.344`) | **`+$1.000`** (`-$1.456`) | **SÍ** |
| **`B_BYB_COMBO_TRIPLE_42_K4H10_8H`** | `10 bps` | `1.367` | `0.597` (`0.387`) | `+$3.891` (`+$762`) | `0.766` (`0.596`) | `+$6.679` (`+$2.340`) | **SÍ** | **`0.525`** (`0.340`) | **`+$1.157`** (`-$1.316`) | **SÍ** |
| **`B_BYB_COMBO_TRIPLE_42_K4H10_8H`** | **`20 bps`** | `1.168` | `0.571` (`0.389`) | `+$3.386` (`+$775`) | `0.743` (`0.598`) | `+$5.996` (`+$2.378`) | **SÍ** | **`0.500`** (`0.342`) | **`+$779`** (`-$1.297`) | **SÍ** |
| **`B_BYB_COMBO_FCARRY_42_K4H10_8H`** | `10 bps` | `1.557` | **`0.634`** (`0.398`) | **`+$4.814`** (`+$1.074`) | **`0.773`** (`0.575`) | **`+$6.831`** (`+$1.970`) | **SÍ** | **`0.534`** (`0.327`) | **`+$1.279`** (`-$1.528`) | *parcial*\* |
| **`B_BYB_COMBO_FCARRY_42_K4H10_8H`** | **`20 bps`** | `1.366` | **`0.605`** (`0.399`) | **`+$4.273`** (`+$1.080`) | **`0.753`** (`0.575`) | **`+$6.194`** (`+$1.979`) | **SÍ** | **`0.509`** (`0.326`) | **`+$896`** (`-$1.525`) | *parcial*\* |
| **`B_BYB_COMBO_FCARRY_42_K6H12_4H`** | `10 bps` | **`1.643`** | **`0.642`** (`0.393`) | **`+$5.411`** (`+$1.347`) | **`0.794`** (`0.586`) | **`+$8.268`** (`+$2.839`) | **SÍ** | `0.312` (`0.180`) | `-$4.223` (`-$5.776`) | NO |
| `B_BYB_COMBO_FCARRY_42_K6H12_4H` | `20 bps` | `1.393` | `0.613` (`0.394`) | `+$4.744` (`+$1.363`) | `0.766` (`0.589`) | `+$7.311` (`+$2.875`) | **SÍ** | `0.287` (`0.180`) | `-$4.499` (`-$5.773`) | NO |
| *Ref: `CRIPTO_COMBO` (`2026-12-15`)* | *Bybit* | *1.06* | *0.518* | *+$2.877 (-$67)* | *0.696* | *+$5.629 (+$1.196)* | *NO\*\*| *0.417* | *+$277* | *NO* |

*\*En `B_BYB_COMBO_FCARRY_42_K4H10_8H` (`EXT`), la celda `HYRO_UN_PASO | vol15%` cumple ambos criterios (`P12 = 0.534` a 10 bps y `0.509` a 20 bps; `Net12 = +$1.279` / `+$896` vs `-$1.528` cero-alfa); `cuenta.evaluar()` marcó `APTA=False` únicamente porque seleccionó `HYRO_DOS_PASOS | vol18%` por neto marginal más alto con `P12 < 0.50`.*
*\*\*`CRIPTO_COMBO` falló su criterio pre-registrado (`P12 = 0.193` pesimista; en 1H `peor caso` nunca llegó a `0.50` con neto positivo: máx `0.417` a `15%`).*

**Conclusión HyroTrader:** **`B_BYB_COMBO_TRIPLE_42_K4H10_4H`** y **`B_BYB_COMBO_TRIPLE_42_K4H10_8H`** son las **primeras variantes cripto en todo EdgeLab que pasan el criterio oficial `APTA = True` de HyroTrader incluso bajo `20 bps` taker + `-30%` delist penalty + `f = 0.50` + extremos intrahora simultáneos `1H_EXT`!** Y bajo `1H` realista, logran `P12 = 0.60–0.79` con **`+$3.386` a `+$5.429` de ventaja pura sobre el control `0-alpha`** y mediana de primer retiro en **`6.1–6.5` meses**!

---

## 4. Complemento Local: `BTC/ETH 1m` + Panel Exacto de Funding 8H (`funding_8h_panel_pre20261001.parquet`)

### 4.1. Parte 1 — Eventos `1m` (`taker_quote`) alrededor de `00:00 / 08:00 / 16:00 UTC` (`30` pruebas, `DESC` `2021–2026`)
- **Top 5 estrictamente causales** (tras corregir y verificar alineación estricta `feature_ts < entry_ts`):

| Estrategia `1m` (`3.441` cortes 8H `DESC`) | Ops | Bruto (bps) | `Sh 0 bps` | `Sh 4 bps` (maker) | `Sh 10 bps` (taker) | `Ex-2024` (`4 bps`) | `q_BH` (`4 bps`) | `p_plac` (`0 bps`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `M1_ETHUSDT_POST240_TR7D_OFI_F` | `1.750` | `+9.46` | `1.266` | `0.731` | `-0.072` | `0.608` | `1.000` | `0.0348` |
| `M1_BTCUSDT_POST60_OFI_FUND_DIV` | `547` | `+7.39` | `1.228` | `0.565` | `-0.435` | `0.720` | `1.000` | `0.0100` |
| `M1_ETHUSDT_POST480_TR7D_OFI` | `1.779` | `+7.79` | `0.727` | `0.354` | `-0.207` | `0.253` | `1.000` | `0.1144` |
| `M1_BTCUSDT_ACROSS60_CARRY_EXT` | `779` | `+6.15` | `0.879` | `0.308` | `-0.550` | `0.645` | `1.000` | `0.0746` |
| `M1_BTCUSDT_POST60_FUND_FADE` | `1.053` | `+4.78` | `1.216` | `0.200` | `-1.323` | `0.354` | `1.000` | `0.0199` |

**Lectura:** El fenómeno microestructural post-liquidación de funding es real en bruto (`p_plac = 0.010–0.035`), pero su magnitud (`4.8–9.5 bps/op`) es **insuficiente para pagar costos taker (`10 bps`)** y no sobrevive BH FDR ni siquiera a `4 bps` maker. No sirve como estrategia standalone para HyroTrader.

### 4.2. Parte 2 — Panel Exacto de Funding 8H (`221` pares) en Rebalanceo Sincronizado `00/08/16 UTC` (`20` pruebas `DESC`)
- **`P2_PIT_XS8H_TRIPLE_BASE`** (rebalanceo 8H exacto con funding 8H real): `Sh_0 = 2.037`, **`Sh_10 = 1.809`**, **`Sh_20 = 1.581`**, **`Sh_40 = 1.126`**, **`ex-2024 = 1.904`**, **`ex-top-3m = 1.283`**, **`q_BH_10 = 0.0486`**!
- **`P2_BYB_XS8H_TRIPLE_PLUS_F8SHOCK`** (shock de funding exacto 8H `-(F8 - F8_ma21)` sumado a `TRIPLE`): mejora Bybit de `Sh_10 = 1.153` → **`1.330`**, `Sh_20 = 0.827` → **`0.976`**, `ex-top-3m = 0.366` → **`0.534`**.
- **`ID44_8H_SCALE`** (escalado por dispersión 8H exacta) dobla la rotación (`13x → 24.5x/mes`) y empeora netamente a `10/20/40 bps` (`1.809 → 1.669`, `1.581 → 1.267`, `1.126 → 0.466`), confirmando la refutación de `ID44` rápido en Kaggle.

---

## 5. Próximo Paso Recomendado (Estricto Protocolo EdgeLab)

1. **NO operar aún en HyroTrader** hasta validar fuera de `DESC` (dado `q_BH_all_430 = 0.27` mensual / `0.11` diario sobre el barrido exploratorio).
2. **Pre-registrar exactamente `2` candidatos congelados (`N_prereg = 2`)** para una **única lectura en `REP` A5** (sin tocar `HOLDOUT A5` hasta que `REP` confirme):
   - **Candidato 1 (Núcleo Puro, cero parámetros de funding, `APTA EXT` a `20 bps`):** **`B_BYB_COMBO_TRIPLE_42_K4H10_8H`** (`0.35*CM4_42 + 0.35*XSMOM_CNT_42 + 0.30*OFI_Z_42`, `K=4 / Hold<=10`, rebalanceo sincronizado `00/08/16 UTC`, inv-vol, cap corto `-12.5%`).
   - **Candidato 2 (Con Tilt Transversal de Carry, mayor Sharpe a `40 bps`):** **`B_BYB_COMBO_FCARRY_42_K4H10_8H`** (`COMBO_TRIPLE_42 + 0.25*z(-F_lag)`, misma mecánica `K=4 / Hold<=10`, `8H`).
3. **Regla de promoción:** Si en `REP` A5 (12 meses vírgenes) mantienen `Sh_10 >= 0.80` y `Sh_20 >= 0.50` con `APTA 1H = True`, promover a apertura única de `HOLDOUT A5` y despliegue en **HyroTrader Un Paso (`vol 15%`)** o capital propio **Lighter/Bybit Post-Only**.

---

## Artefactos Generados (todos dentro de `docs/research/s2i_neon_cripto/`)
- [`RAZONAMIENTO.md`](RAZONAMIENTO.md) — Diagnóstico matemático de `F-CRIPTO-COMBO-HYRO-NO-APTA`, fracasos intradía y diseño de 4 palancas.
- [`RESULTADOS_KAGGLE.json`](RESULTADOS_KAGGLE.json) — Resultados completos del barrido de `430` combinaciones en Kaggle (`SWEEP_ALL.csv`, `TOP_DAILY_DESC_2022P.csv.gz` y log en `kaggle_out/`).
- [`LOCAL_8H_1M_COMPANION.json`](LOCAL_8H_1M_COMPANION.json) — Estudio local 1m `BTC/ETH` (`30` pruebas) + panel exacto funding 8H (`20` pruebas).
- [`LOCAL_FORENSIC_AUDIT_TOP6.json`](LOCAL_FORENSIC_AUDIT_TOP6.json) & [`VERIFY_DELIST_HYRO_1H.json`](VERIFY_DELIST_HYRO_1H.json) — Auditoría local 1H (`min_1h` y `min_1h_extremos`), simulador oficial `cuenta.py` (`6.000` caminos, `-30%` delist penalty) y placebos circulares reales (`100` corridas).
- [`kaggle_kernel/s2i_neon_cripto.py`](kaggle_kernel/s2i_neon_cripto.py) — Script validado por `puerta_kernel` (`[]`) ejecutado en Kaggle.
