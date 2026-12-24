Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Cierre definitivo del catalogo 62 / 62 — SOLO DESC (2026-12-20)

> [!IMPORTANT]
> **Catalogo 100 % auditado (`62 / 62` ideas de Lotes 1, 2 y 3) estrictamente en `DESC` (`< 2026-10-01`), con `0` lecturas gastadas de `REP` ni `HOLDOUT` y `0` escrituras en `E:\EdgeLab-rev1206` ni en los worktrees de Astra.**
>
> **Resultado neto tras depurar con controles, ablaciones, `sin-2024` y velas reales `1H`:**
> - **Intradia OHLC M1 (`26 / 26`):** **`0` sobrevivientes** (`11` Claude + `15` Gemini). Espacio M1 OHLC empiricamente agotado.
> - **Swing Prop / ETFs Multi-Activo (`25 / 25`):** **`0` sobrevivientes** que cumplan a la vez encaje de frecuencia y superen a su control pasivo (`ID08`/`ID10` tienen buen R/op pero `< 1 op/mes`, `NO_ENCAJA`).
> - **Cripto (`11 / 11`):** **`2` unicos candidatos vivos en `DESC`**, cada uno especifico de su venue y con advertencias claras: **`ID17`** (para **Binance amplio / `Lighter` / capital propio**) e **`ID44`** (unico que mejora a `CRIPTO_COMBO` bajo `min_1h_extremos` en **HyroTrader**).

---

## 1. Ultimas 7 ideas cerradas en esta ola (SOLO DESC)

### A. Cripto: `ID20`, `ID21`, `ID44` (+ re-chequeo corregido `ID46` con OFI real)

*Correccion metodologica:* se verifico que `crypto_binance_pit_ofi_1d` guarda `['qvol', 'count', 'taker_qvol']`, por lo que se calculo el OFI normalizado real `(2 * taker_qvol - qvol) / qvol` tanto para `ID20` como para re-auditar `ID46` (invariancia causal bit-a-bit por prefijo verificada `True`).

| Factor XS (`10 bps + deriva + funding real`) | Binance limpio (`39m`) | Bybit PIT (`32m`) | Corr. dia vs Combo Bybit | Veredicto `DESC` |
|---|---|---|---:|---|
| `ID20_OFI_UNCONGESTED_7D` | `Sh = +0.545` (`p=0.163`, `MDD 47.6%`) | `Sh = +0.868` (`p=0.075`, `MDD 29.7%`) | +0.391 | **NO_PASA** (en Binance empeora a OFI sin filtro `+0.695`; solapa Combo) |
| `ID20_CTRL_OFI_SIN_FILTRO` | `Sh = +0.695` (`p=0.107`, `MDD 44.4%`) | `Sh = +0.766` (`p=0.106`, `MDD 28.5%`) | +0.406 | Control |
| `ID46_OFI_FIP_14D_REAL` (corregido) | `Sh = +0.777` (`p=0.080`, `MDD 47.1%`) | `Sh = +0.566` (`p=0.176`, `MDD 44.8%`) | +0.398 | **NO_PASA** (debil en Bybit y solapa Combo) |

### B. HyroTrader `1H` real (`100 %` cobertura `BTCUSDT`/`ETHUSDT` + `CRIPTO_COMBO`): `ID21`, `ID44` y ablacion forense

Todas las corridas usan `edgelab.propfirm.cuenta.evaluar` (`HYRO_UN_PASO`, ventaja contraida al **`50 %`**, `6.000` caminos bootstrap de bloques de `10` dias, `DESC 2022–2026`, `942` dias).

| Estrategia / Ablacion (`DESC 2022–2026`) | Sharpe (`sin 2024`) | `p` mes | MDD | `v15` 1H cierre (`P12` / `N12`) | **`v15` 1H ext (`P12` / `N12` vs azar)** | **`v20` 1H ext (`P12` / `N12` vs azar)** |
|---|---:|---:|---:|---|---|---|
| `BASE_COMBO_BYBIT_100` | +1.059 (**1.238**) | 0.043 | 16.9 % | 50.2 % / +\$2,627 | 43.1 % / +\$336 (`-$1,821`) | 42.4 % / -\$4,344 (`-$6,592`) |
| `ID21_BTC_ETH_BREADTH_STP3` | +0.690 | 0.127 | 15.8 % | 38.7 % / +\$1,835 | 38.6 % / +\$1,763 (`+$521`) | 48.9 % / +\$2,662 (`+$1,087`) |
| `CTRL_BH_BTC_ETH_50_50` | +0.247 | 0.336 | 74.2 % | 41.1 % / +\$1,582 | 40.0 % / +\$313 (`-$237`) | 60.1 % / +\$857 (`+$68`) |
| **`ID44_FUND_DISP_SWITCH`** | **+0.946** (`0.597`) | 0.059 | 30.1 % | **53.5 % / +\$3,213** | **49.4 % / +\$2,083** (`-$138`) | **57.9 % / +\$438** (`-$1,923`) |
| `ABL_DISP_INVERTIDA` (placebo `disp_f`) | +0.357 (`0.328`) | 0.271 | 35.1 % | 46.7 % / +\$2,304 | 42.8 % / +\$434 | 52.7 % / -\$2,657 |
| `ABL_50_COMBO_50_BTCTREND` | +0.904 (`0.580`) | 0.067 | 25.2 % | 58.2 % / +\$4,007 | 47.6 % / +\$556 | 59.6 % / -\$1,267 |
| `ABL_70_COMBO_30_BTCTREND` | +1.050 (`0.949`) | 0.041 | 19.3 % | 61.1 % / +\$4,943 | 46.0 % / -\$232 | 58.6 % / -\$1,496 |
| `ABL_SOLO_BTC_TREND_100` | +0.492 (`-0.175`) | 0.197 | 39.9 % | 47.1 % / +\$2,132 | 42.9 % / +\$533 | 55.3 % / -\$536 |
| `CTRL_ESTATICO_50_COMBO_50_BE` | +0.618 | 0.151 | 39.1 % | 52.3 % / +\$3,112 | 42.2 % / -\$1,086 | 62.5 % / -\$1,128 |

> [!TIP]
> **Lectura forense de `ID44` (`disp_f` dispersion de funding en top-30 PIT):**
> - **A favor:** pasa el 51 % de los dias en `CRIPTO_COMBO`, 31 % en `BTC+ETH` (solo con `BTC_20d > 0`) y 18 % en caja. Es positivo en **4/5 anos** (`2022: +5.2%` evitando el `-57.5%` de BTC/ETH, `2023: +23.3%`, `2024: +63.2%`, `2025: -13.6%`, `2026: +36.2%`). Aplasta a su ablacion de dispersion invertida (`Sh +0.946` vs `+0.357`; `v15 ext +\$2,083` vs `+\$434`; `v20 ext +\$438` vs `-\$2,657`) y es la **unica estrategia de las 62** que mantiene neto positivo y `P12` en `49.4 %–57.9 %` bajo **`min_1h_extremos`** (`+\$2,221` a `+\$2,361` por encima del azar).
> - **En contra (advertencia honesta):** su `p_mensual` en `DESC` es borderline (`0.0586`) y su Sharpe sin 2024 baja a `0.597` (porque `BTC/ETH Trend` dio `-0.175` fuera de 2024). Necesitaria 1 lectura congelada en `REP` antes de considerarla operativa.

### C. Ultimas 4 ideas Swing / Multi-Activo (`ID13`, `ID15`, `ID24`, `ID25`) — `0 / 4`

| ID | Estrategia | Resultado `DESC` neto | Control / Epoca `2022–2026` | Veredicto `DESC` |
|---|---|---|---|---|
| **`ID13`** | Spillover shock `ES` -> 6 indices Dukascopy (`ap+15m`, 2 ses., `ask-bid` real + swap) | `n=305`, `net=-0.0091 R`, `Sh=-0.012`, `p=0.463` | `2022–2026: -0.189 R` (se invirtio); invertido `-0.028 R` | **NO_PASA** |
| **`ID15`** | Reversion `5d` spreads commodities (`GC-SI`, `GC-HG`, `CL-NG`) | `n=179`, `net=-0.0484 R`, `Sh=-0.327`, `p=0.869` | `GC_SI: -0.157 R`, `GC_HG: -0.056 R`, `CL_NG: +0.048 R` | **NO_PASA** |
| **`ID24`** | Spread Defensivo vs Ciclico (`SKEW` + `VIX/VIX3M`) | `n=52` (`0.4/m`), `net=+0.107 R`, `Sh=+0.243`, `p=0.201` | Sin frecuencia (`0.4/m`) y **`2022–2026: -0.180 R`** | **NO_PASA** |
| **`ID25`** | Tendencia semanal pendiente curva `TLT vs IEI` | `m=136`, `-1.08%/a`, `Sh=-0.584`, `p=0.976` | Negativo en las 3 epocas (`pre15`, `15–21`, `22–26`) | **NO_PASA** |

---

## 2. Inventario maestro definitivo (`62 / 62` ideas = 100 %)

| Carril | Total | Auditadas (`DESC`) | Descartadas limpias | Unicos sobrevivientes `DESC` (candidatos a `REP`) |
|---|---:|---:|---:|---|
| **Intradia prop OHLC M1** (`ID01–07`, `ID26–32`, `ID51–62`) | 26 | **26** | **26** (`11` Claude + `15` Gemini) | **0** — frente M1 OHLC agotado |
| **Swing Prop / ETFs** (`ID08–15`, `ID22–25`, `ID33–40`, `ID47–50`) | 25 | **25** | **25** *(2 con R/op alto pero `NO_ENCAJA`: `ID08`, `ID10`)* | **0** con encaje + control |
| **Cripto** (`ID16–21`, `ID41–46`) | 11 | **11** | **9** *(incluye `ID43` que cae a `Sh=0.45` con `1/vol`)* | **2** (`ID17` para Binance/capital propio; `ID44` para HyroTrader `1H`) |
| **TOTAL CATALOGO** | **62** | **62 (100 %)** | **60** | **2 pistas concretas (0 lecturas `REP` gastadas)** |

---

## 3. Tres opciones concretas para el proximo salto (decision de Nico)

Con el barrido `62 / 62` completamente cerrado en `DESC` sin quemar `REP`, el siguiente paso ya no es correr mas variantes M1/swing sobre los mismos precios, sino elegir uno de estos tres saltos:

1. **Opcion A — Abrir el unico frente intradia realmente virgen (ticks / L2 para `relevo_intra.py` de Astra):**
   - Nuestra auditoria sin objetivo ya demostro que `ES<->NQ` se vacio (`0.22 ev/ses`, `0` eventos en ticks de jul-2026), mientras **`NQ->YM` (`2.27 ev/ses`), `NQ->RTY` (`2.20`), `ZN->ZB` (`2.06`) y `GC->SI` (`1.62`)** tienen `7x–10x` mas densidad.
   - Accion: preparar un AddOn NT8 (o configuracion del descargador existente) para grabar ticks L1/L2 `< 2026-10-01` de `NQ, YM, RTY, ZN, ZB` y pasarle ese insumo limpio a Astra.
2. **Opcion B — Paquete congelado de pre-registro `REP` para Claude sobre los 2 unicos sobrevivientes (`ID17` e `ID44`):**
   - **`ID17`** (`log(qvol_7d/qvol_30d) * signo(ret_7d)`) en **Binance limpio (`219` pares, `Sh=1.276`, `4/6` anos positivos, corr `+0.035` vs `CRIPTO_COMBO`)** para diversificar capital propio / `Lighter`.
   - **`ID44`** (switch semanal por dispersion de funding top-30 entre `CRIPTO_COMBO` y `BTC/ETH` con filtro `BTC_20d > 0`) en **HyroTrader `1H`** (`v15 ext P12=49.4% / +\$2,083`, `v20 ext P12=57.9% / +\$438`), evaluado una sola vez en `REP` con pesos congelados y control estricto de `sin-2024`.
3. **Opcion C — Nuevas fuentes de datos no-OHLC:**
   - Traer datasets que hoy no existen en EdgeLab (por ej. cadenas de opciones intradia / flujo 0DTE, o series macro/credito FRED descargadas via navegador/Kaggle ya que `fred.stlouisfed.org` dio timeout directo desde esta PC).

---

## 4. Trazabilidad local de esta ola final (scratch)

- Cripto final (`ID20`, `ID21`, `ID44`, `ID46` OFI real): [auditoria_cripto_finales_id20_21_44_46_desc.py](auditoria_cripto_finales_id20_21_44_46_desc.py) -> [auditoria_cripto_finales_id20_21_44_46_desc.json](auditoria_cripto_finales_id20_21_44_46_desc.json)
- Ablacion forense `ID44` en HyroTrader `1H`: [ablacion_id44_hyro_1h_desc.py](ablacion_id44_hyro_1h_desc.py) -> [ablacion_id44_hyro_1h_desc.json](ablacion_id44_hyro_1h_desc.json)
- Swing/ETF finales (`ID13`, `ID15`, `ID24`, `ID25`): [triage_swing_finales_id13_15_24_25_desc.py](triage_swing_finales_id13_15_24_25_desc.py) -> [triage_swing_finales_id13_15_24_25_desc.json](triage_swing_finales_id13_15_24_25_desc.json)
