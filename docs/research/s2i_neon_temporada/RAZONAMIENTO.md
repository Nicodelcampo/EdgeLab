# Razonamiento Profundo: Conversión Swing-a-Intradía Prop de `TEMPORADA_INTL4` y `TEMPORADA_RESULTADOS`

Estado: EXPLORACION (Antigravity, sólo DESC; nada confirmado).

**Fecha:** 2026-12-21  
**Rama / Worktree:** `feat/s2i-neon-kaggle-20261221`  
**Familia de campaña:** `S2I_NEON_TEMPORADA`  
**Partición estricta:** **SOLO A5 `DESC` (`< 2026-10-01`)**. `REP`, `HOLDOUT`, `EMBARGO` y `TERMINAL` permanecen 100% sellados y sin leer.

---

## 1. Diagnóstico Cuantitativo: ¿Por qué gana el Swing Semanal (`HO Sh 1.75`) y murió la Reapertura Diaria?

En EdgeLab existe una paradoja bien medida:
1. **`TEMPORADA_INTL4` semanal (swing Lunes apertura → Viernes cierre, ventana lunes en `[10, 45]` días post fin de trimestre)** alcanzó **4/4 mercados BH en HOLDOUT A5** (`JPN +0.649 R`, `FRA +0.460 R`, `AUS +0.279 R`, `DEU +0.269 R`), canasta **Sharpe 1.75 (`p = 0.0032`)** y validación histórica **pre-2006 (1990–2005)** `9/10` índices globales positivos (`p = 0.0001`).
2. **En cambio, todos los intentos previos de conversión diaria naive fallaron limpiamente en `DESC`:**
   - **Idea 81 (`NKD` diario `18:05–16:35`, `stop 1.5 ATR`):** bruto `+0.012 R/op` vs costo **`0.082 R/op`** → neto **`−0.070 R/op`**, Sharpe `−0.70`, `p_placebo = 0.833`.
   - **Lote 9 (`TR_RTH` y `TR_GLOBEX` en `ES` y `RTY`):** `TR_RTH__ES = −0.040 R/op` (`t = −2.46`), `TR_RTH__RTY = −0.032 R/op`, `TR_GLOBEX__ES = −0.016 R/op`. Solo `TR_GLOBEX__RTY` quedó levemente positivo (`+0.016 R/op`, `NO_CONCLUYENTE`).

### Anatomía exacta en `DESC` (descomposición intradía vs overnight, día de semana y ventana horaria)

Para entender **dónde vive físicamente** el retorno de la ventana `[10, 45]`, descompusimos las sesiones `DESC` de los 4 índices Dukascopy M1 (spread real `ask - bid`) y los 6 futuros NT8 (`ES, NQ, YM, RTY, EMD, NKD`):

#### A. Descomposición Cash-Intradía vs Overnight (Índices Internacionales Dukascopy, `DESC`)

| Índice | Días TEMP (`DESC`) | Spread med (`R`) | Cash Intradía (`TEMP`) | Overnight (`TEMP`) | Cash Intradía (`NON-TEMP`) | Overnight (`NON-TEMP`) | Exceso Intradía (`TEMP − NON`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`DEUIDXEUR`** | 595 | `0.0071` | `+0.0072 R` | **`+0.0291 R`** | `−0.0209 R` | `−0.0087 R` | **`+0.0281 R`** |
| **`FRAIDXEUR`** | 593 | `0.0121` | `+0.0008 R` | **`+0.0253 R`** | `−0.0215 R` | `−0.0190 R` | **`+0.0223 R`** |
| **`JPNIDXJPY`** | 568 | `0.0170` | `−0.0001 R` | **`+0.0440 R`** | `−0.0102 R` | `+0.0131 R` | `+0.0101 R` |
| **`AUSIDXAUD`** | 583 | `0.0231` | `+0.0079 R` | **`+0.0332 R`** | `−0.0212 R` | `−0.0143 R` | **`+0.0291 R`** |

**Hallazgo estructural #1 — El 80–95% del retorno de `TEMPORADA_INTL4` ocurre fuera del horario cash local, PERO en Europa gran parte de ese "overnight" ES INTRADÍA en horario extendido (cero carry nocturno):**
En `DEUIDXEUR` (hora Berlín, `DESC`):
- `09:00–17:30` (cash Xetra): `+0.0072 R` bruto (con `12:00–15:30` en `−0.0124 R`).
- **`15:30–21:55` (sesión US en DAX, cierre flat diario antes de 22:00 CET):** **`+0.0256 R` bruto**, spread real mediano **`0.0094 R`** → **`+0.0162 R` neto incondicional** (`NON-TEMP = +0.0021 R`, exceso calendario `+0.0235 R`).
- **`08:00–21:55` (día extendido DAX, flat diario):** **`+0.0258 R` bruto**, spread real mediano `0.0122 R` → **`+0.0139 R` neto** (`NON-TEMP = −0.0134 R`, exceso calendario **`+0.0391 R`**!).
- `01:15–08:00` (Asia DAX): `−0.0062 R` bruto y spread real `3×` más ancho (`0.0304 R`) → `−0.0357 R` neto (destruye valor).

**Explicación económica (Arbitraje de Huso Horario en Temporada de Resultados):**  
Las empresas europeas y globales reaccionan intensamente a los balances estadounidenses publicados **Before Market Open (12:00–15:00 CET)** y **After Market Close / sesión americana (15:30–22:00 CET)**. Cuando Xetra cierra a las `17:30 CET`, el índice DAX (`DEUIDXEUR` / `FDAX`) sigue cotizando líquido hasta `22:00 CET` con spread bajo (`~1.0–1.5 pts ≈ 0.009 R`), absorbiendo la deriva positiva de los resultados US sin pagar swap ni riesgo overnight. En cambio, durante `12:00–15:30 CET` (espera previa a la apertura de NY), el mercado europeo sangra (`−0.0124 R`), y de madrugada (`01:15–08:00`) el spread mata cualquier edge.

#### B. Asimetría del Ciclo Semanal de Balances (`Mon–Tue` vs `Wed–Thu`) en TODOS los índices

Al abrir los retornos de `TEMPORADA` por día de la semana (`D0=Lun .. D4=Vie`) en `DESC`:
- **Lunes (`D0`) y Martes (`D1`) concentran un impulso masivo en EE.UU. y la transferencia a Asia/Europa:**
  - `ES`: D0 `ov +0.042 / rth +0.026`; D1 `ov +0.023 / rth +0.034`.
  - `NQ`: D0 `ov +0.048 / rth +0.051`; D1 `ov +0.031 / rth +0.021`.
  - `YM`: D0 `ov +0.033 / rth +0.023`; D1 `ov +0.032 / rth +0.053`.
  - `RTY`: D0 `ov +0.062 / rth +0.066` (`+0.128 R`!); D1 `rth +0.097 R`!
  - `EMD`: D0 `ov +0.041 / rth +0.010`; D1 `ov +0.014 / rth +0.050`.
  - `NKD`: D1 `ov +0.086 R` (el único día donde `NKD` supera su costo de `0.082 R`!), mientras D0/D2/D3/D4 son planos o negativos.
  - `DEU` / `FRA`: Martes (`D1`) y Viernes (`D4`: `+0.054` / `+0.063 R`) son fuertemente positivos; Lunes cash (`D0`) y Miércoles (`D2`) son negativos.
- **Miércoles (`D2`) y Jueves (`D3`) RTH en EE.UU. son un lastre sistemático:**
  - `D2 RTH`: `ES −0.062`, `NQ −0.062`, `YM −0.032`, **`RTY −0.151 R`**, `EMD −0.077 R`.
  - `D3 RTH`: `ES −0.032`, `NQ −0.048`, **`RTY −0.086 R`**, `EMD −0.048 R`.

**Explicación económica:** El pico de reportes trimestrales se concentra entre el **martes al cierre y el jueves al cierre**. Lunes y martes capturan el posicionamiento previo al pico de balances (*pre-announcement drift* + sesgo positivo de sorpresas EPS ~75% + flujos de inicio de semana). Miércoles y jueves RTH absorben la toma de ganancias (*sell the news*), dispersión de *guidance* y compresión de volatilidad implícita una vez que publican los grandes emisores.

#### C. Advertencia Crítica del Placebo Calendario (Anti-Falsa Positiva)

En futuros US (`ES`, `NQ`, `EMD`), el retorno bruto incondicional de `Full (18:05–16:35)` en `DESC` es **menor** durante `TEMPORADA` (`ES +0.017`, `NQ +0.026`) que fuera de `TEMPORADA` (`ES +0.037`, `NQ +0.058`).  
Por lo tanto, **cualquier regla intradía US que simplemente capture deriva general alcista o efecto lunes/martes genérico DEBE fallar el placebo de calendario desplazado 3 semanas (`p_placebo`)**. Solo sobrevivirán mecanismos cuyo edge sea **específicamente superior dentro de la ventana de balances (`10–45`)** respecto al resto del calendario.

---

## 2. Arquitectura del Barrido Estructurado (8 Familias de Hipótesis)

Diseñamos un barrido estructurado de **~300–400 combinaciones dirigidas por hipótesis** (no *grid search* ciego), 100% **flat diario** (cero overnight, apto para prop firms), evaluado en Kaggle (`DEUIDXEUR` con `ask/bid` real + `RTY, ES, NQ, YM, EMD` con costos canónicos EdgeLab + CBOE VIX + calendario) y complementado localmente en `FRAIDXEUR`, `JPNIDXJPY`, `AUSIDXAUD` y `NKD` (estrictamente `DESC`):

1. **Familia 1 — Ventanas Horarias & Arbitraje de Huso Horario (DAX y Futuros US):**
   - `DEUIDXEUR` (hora Berlín, ejecución real `ask` entrada / `bid` salida y stop contra `bid_low`): `08:00–21:55`, `09:00–21:55`, `09:00–17:25`, `09:00–12:00`, `14:30–21:55`, `15:30–21:55`, `15:30–17:25`, `17:30–21:55`.
   - Futuros US (`RTY, ES, NQ, YM, EMD` con costos micro canónicos `M2K/MES/MNQ/MYM/EMD`): `18:05–16:35` (sesión CME completa flat diario), `18:05–09:25` (Globex pre-NY), `18:05–03:00` (Asia), `03:00–09:25` (Europa), `09:30–15:55` (RTH), `13:30–15:55` (tarde NY).
   - Stops: `sin stop`, `1.0 ATR`, `1.5 ATR`.

2. **Familia 2 — Ciclo Semanal de Balances (Día de la Semana):**
   - Subconjuntos causales por calendario: `ALL`, `Mon+Tue`, `Mon`, `Tue`, `Tue+Fri`, `Mon+Tue+Fri`, `ex-Wed`, `ex-WedThu`, `Fri`.
   - Hipótesis específica: capturar el *pre-announcement drift* de lunes/martes (y viernes en Europa) evitando el arrastre de miércoles/jueves RTH.

3. **Familia 3 — Sub-ventanas Dentro de `[10, 45]` Días Post-Trimestre:**
   - `10–24` (inicio de temporada: bancos + megacaps US), `10–25`, `15–35` (núcleo de mayor densidad de reportes), `25–45` (cola de temporada: mid/small caps + reportes internacionales), `ex_25_31` (excluyendo la pausa media observada en EU), y `10–45` completo.

4. **Familia 4 — Filtros de Estado Previos (Pagar Fricción SOLO en Días de Alto Payoff):**
   - **Dip / Reversión corta dentro de temporada:** `prev_red` (día previo bajista), `prev_ibs < 0.30`, `prev_ibs < 0.50`, `gap_down (< -0.15 ATR)`, `gap_up (> +0.15 ATR)`.
   - **Compresión de rango:** `NR7` (rango previo mínimo de 7 días), `prev_rng < 0.80 * ATR20`.
   - **Régimen de Volatilidad CBOE (lag causal `t-1`):** `VIX < SMA20` (calma / compresión de vol), `VIX > SMA20` (miedo / sobre-reacción), `VIX_down` (`VIX[t-1] < VIX[t-2]`), `VIX_contango` (`VIX9D < VIX`), `VIX_inv` (`VIX9D > VIX`), `RVX < SMA20` (para `RTY`).
   - **Tendencia / Calendario:** `close > SMA20`, `close < SMA20`, `ex_FOMC`, `ex_OPEX`.

5. **Familia 5 — Disparadores Intradía Causales (`disparadores.py`) + Stop + Re-entrada:**
   - Implementación exacta causal sobre M1 (entrada en apertura de la vela `j+1`, sin fuga futura) de:
     - `retroceso` (`atr = 0.25, 0.40`),
     - `giro` (`atr = 0.25, velas = 5, memoria = 60`),
     - `barrida` (`memoria = 120, espera = 15`),
     - `falla_de_rango` (`rango = 30, espera = 60`),
     - `ruptura` (`rango = 30`),
     - `vwap_reclamo` (`minutos_abajo = 30`),
     - `vwap_toque` (`atr = 0.25`),
     - `inmediata` con re-entrada (`stop_atr = 0.75/1.0`, `disparos = 2/3`, `enfriamiento = 15`).
   - Probados tanto en `DEUIDXEUR` (con `ask/bid` real) como en futuros US (`RTY, ES, NQ, YM, EMD`), combinando stops fijos (`0.75, 1.0 ATR`) y estructurales (`estructura`), con y sin objetivo (`2R, 3R`).

6. **Familia 6 — Confirmación Intra-Sesión (Flujo Temprano → Ventana Tardía):**
   - En `DEUIDXEUR`: retorno `09:00–15:25` negativo (compra en dip) o positivo (continuación) → operar `15:30–21:55` flat diario.
   - En futuros US: retorno Globex `18:05–09:25` negativo (compra en dip) o positivo (continuación) → operar RTH `09:30–15:55` flat diario.

7. **Familia 7 — Canastas Multi-Activo Intradía (`1 R` repartido por día):**
   - Canasta US-5 (`ES, NQ, YM, RTY, EMD`), Canasta US-Small (`RTY, EMD`), Canasta US+DEU (`DEUIDXEUR + RTY/ES/NQ`), y en local Canasta **`INTL4_INTRADIA`** (`DEUIDXEUR, FRAIDXEUR, JPNIDXJPY, AUSIDXAUD` + `NKD`).

8. **Familia 8 — Filtro Estadístico y Prop Brutal (Criterio de Supervivencia):**
   Para TODA combinación se reportará:
   - `ops`, `ops/mes`, `Bruto R/op`, `Costo R/op` (spread real `ask-bid` en Dukascopy; canónico micro `base` y `adverso` en NT8), **`Neto R/op`**, **`Neto Adverso R/op`**, `R/mes`.
   - `Sharpe` mensual anualizado, **`Sharpe_no3`** (excluyendo los 3 mejores meses), **`2022–2026`** (neto R/op y Sharpe reciente).
   - **`p_boot`** (bootstrap mensual centrado), **`p_placebo_3sem`** (prueba pareada/comparación contra calendario desplazado +21 días y rotación circular de calendario — exige que el edge sea específico de la temporada de balances y NO simple deriva alcista!).
   - **`q_BH`** (corrección Benjamini-Hochberg sobre TODOS los `N_trials` del barrido completo).
   - **Métricas Prop:** `worst_day_R`, `worst_month_R`, `MDD_R`, y **estabilidad de meseta (*plateau*)** (un ganador aislado cuyos vecinos de ventana/stop/parámetro colapsan se descarta como sobreajuste).

---

## 3. Regla de Decisión Honesta

- **`VIABLE_INTRADIA`:** Solo si existe una **meseta coherente** (no un pico aislado) con:
  1. `Neto R/op > 0` y `Neto Adverso R/op > 0`,
  2. `Sharpe >= 0.70` y **`Sharpe_no3 >= 0.40`** (no depende de 3 meses afortunados),
  3. **`2022–2026` positivo** (no muerto en el régimen moderno),
  4. **`p_placebo < 0.05`** (supera el calendario desplazado 3 semanas — demuestra efecto real de temporada de balances, no beta pasiva),
  5. **`q_BH <= 0.15`** (o consistente en `>= 3/4` mercados internacionales independientes en local),
  6. Drawdown y peor día compatibles con reglas prop (`worst_day` acotado, `MDD` controlable, frecuencia útil `>= 1.5 ops/mes` o como bloque diversificador de alta calidad).
- **`NO_VIABLE_INTRADIA`:** Si ninguna familia logra superar simultáneamente la fricción real + placebo de calendario + `no3` + `2022–2026` en meseta estable. En ese caso, reportaremos con total honestidad que `TEMPORADA_INTL4` es inherentemente una prima overnight/semanal que no sobrevive la conversión flat-diaria prop.
