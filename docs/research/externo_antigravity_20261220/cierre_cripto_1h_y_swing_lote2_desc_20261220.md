Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Auditoria Cripto 1H + Cripto Ortogonal Lote 2 + Swing Prop Lote 2 — SOLO DESC (2026-12-20)

> [!IMPORTANT]
> **Resumen de rigor (cero `REP`/`HOLDOUT`, cero escrituras en el repo ni worktrees de Astra):**
> 1. **Auto-auditoria 1H + sin-2024 sobre HyroTrader:** al someter nuestras propias mezclas (`CRIPTO_COMBO + ID17_IV + ID43`) al control exacto de **extremos 1H (`min_1h_extremos`)** de Claude y al stress **sin 2024**, la ventaja en HyroTrader **no aguanta**: `ID17_IV` en Bybit concentra todo su retorno en `2024 (+64.3%)` y bajo `min_1h_extremos` todas las mezclas **empeoran** a `CRIPTO_COMBO` solo.
> 2. **Cripto ortogonal Lote 2 (`ID41`, `ID42`, `ID45`):** **`0 / 3`** sobreviven (todas negativas en Binance y Bybit; invariancia causal bit-a-bit `True`).
> 3. **Swing Prop / Capital Propio Lote 2 (`ID34–ID37`, `ID39–ID40`, `ID47–ID50`):** **`0 / 10`** pasan `DESC` (negativas o derrotadas por su propio control pasivo `RP` / `60/40` / `QQQ-EEM`).
> 4. **Avance global del catalogo:** **`55 / 62` ideas auditadas en `DESC`** sin gastar una sola lectura de `REP` (restan solo `7`: `ID13, ID15, ID20, ID21, ID24, ID25, ID44`).

---

## 1. Auto-auditoria 1H + stress sin-2024 de mezclas en HyroTrader (SOLO DESC `2022–2026`)

Nuestra reconstruccion de `BASE_COMBO_BYBIT_100` iguala al detalle el diagnostico 1H de Claude (`peor dia 1H = -6.6% / -10.5%`, `v15 ext P12 = 0.431`, `N12 = +\$336`, `v20 ext N12 = -\$4,344`). Lectura 100 % read-only del cache `data/crypto_binance_1h_prop` (`cobertura simbolos = 97%`, `cobertura barras con peso = 68%–71%` para `ID17_IV`/`ID43`, por lo que sus extremos 1H reales con 100 % de cobertura serian aun algo mas severos).

| Cartera Bybit (`DESC 2022–2026`) | Sharpe (`sin 2024`) | MDD | Peor 1H (`cierre / ext`) | `v12` 1H ext (`P12` / `N12`) | `v15` 1H cierre (`P12` / `N12`) | `v15` 1H ext (`P12` / `N12`) |
|---|---:|---:|---|---|---|---|
| **`BASE_COMBO_BYBIT_100`** | 1.059 (**1.238**) | 16.9 % | `-6.6% / -10.5%` | **37.8 % / +\$1,358** | 50.2 % / +\$2,627 | **43.1 % / +\$336** |
| `MEZCLA_75_COMBO_25_ID17_IV` | 1.231 (`1.208`) | 12.8 % | `-5.0% / -7.9%` | 31.7 % / -\$503 | 58.5 % / +\$4,543 | 35.9 % / -\$1,995 |
| `MEZCLA_65_COMBO_35_ID17_IV` | 1.302 (`1.173`) | 12.7 % | `-4.4% / -7.4%` | 30.0 % / -\$928 | 61.6 % / +\$5,234 | 36.5 % / -\$2,110 |
| `MEZCLA_50_25_ID17IV_25_ID43` | 1.346 (`1.250`) | 12.0 % | `-4.0% / -7.1%` | 31.6 % / -\$226 | 58.7 % / +\$4,730 | 33.3 % / -\$2,299 |

*Fuente completa: [evaluar_hyro_combo_id17_iv_1h_desc.json](evaluar_hyro_combo_id17_iv_1h_desc.json).*

> [!WARNING]
> **Por que `ID17` NO rescata a HyroTrader (y donde SI vale):**
> - **Concentracion en 2024 en Bybit PIT:** `ID17_IV` (`1/vol30` + cap short `0.125`) paso de `Sh = 0.433` a `Sh = 1.044`, pero el desglose anual revelo **`2022: -1.5%`, `2023: -1.0%`, `2024: +64.3%`, `2025: -17.4%`, `2026: +16.2%`**. Sin 2024, mezclar `ID17_IV` baja el Sharpe de `CRIPTO_COMBO` (`1.238 -> 1.173–1.208`).
> - **Efecto palanca sobre mechas 1H:** al bajar la volatilidad de la cartera de `32%` a `21%`, apuntar a `vol15` multiplica el nocional por `1.5x` y dispara los quiebres por mechas intradia (`min_1h_extremos`), hundiendo el neto 12m de `+\$336` a `-\$2,110`.
> - **Lectura correcta:** `ID17` sigue siendo un factor real y ortogonal **solo en el universo amplio de Binance (`219` pares, `4/6` anos fuertes `2021/22/24/25`, `Sh = 1.276`, `sin_top3 = +25.9%/a`, `corr = +0.035`)**, apto para **capital propio (`Binance`/`Lighter`)**, no para el universo estrecho ni el limite diario del 4 % de HyroTrader.

---

## 2. Cripto ortogonal Lote 2 (`ID41`, `ID42`, `ID45` + `ID43 [IV]`) — SOLO DESC

Invariancia causal bit-a-bit por prefijo (`2024-06-30`): **`True` en los 3 factores**. Costo: `10 bps` por lado + deriva diaria + funding real.

| Factor | Binance limpio (`39m`, `10 bps`) | Bybit PIT (`32m`, `10 bps`) | Bybit `inv_vol` (`10 bps`) | Corr. dia vs Combo Bybit | Veredicto |
|---|---|---|---|---:|---|
| **`ID41`** Reversion `28d-skip-7d` | `Sh = -0.465` (`-15.6%/a`, `MDD 67%`) | `Sh = -0.300` (`-7.9%/a`) | `Sh = -0.133` (`-2.7%/a`) | -0.352 | **DESCARTAR** |
| **`ID42`** Low Downside Beta BTC `45d` | `Sh = -0.688` (`-31.1%/a`, `MDD 143%`) | `Sh = -0.817` (`-25.2%/a`) | `Sh = -0.098` (`-2.3%/a`) | -0.178 | **DESCARTAR** |
| **`ID45`** Efecto loteria `MAX3 4H 14d` | `Sh = -0.910` (`-45.6%/a`, `MDD 169%`) | `Sh = -1.404` (`-36.5%/a`) | `Sh = -1.010` (`-22.4%/a`) | -0.326 | **DESCARTAR** |
| `ID43 [IV]` Eficiencia `4H 7d` (`1/vol`) | *(sin IV: `Sh = +1.413`)* | *(sin IV: `Sh = +1.059`)* | `Sh = +0.452` (`sinTop3 -4.5%`) | +0.370 | **DEBIL CON `1/vol`** |

---

## 3. Swing Prop y Capital Propio Lote 2 (10 ideas) — SOLO DESC

Todas las estrategias de ETFs direccionales medidas en **exceso estricto K66 sobre `DTB3`**, futuros con roll ajustado **K68** y costos reales medidos, y Dukascopy (`ID36`) con spread real `ask-bid`.

| ID | Estrategia | Resultado `DESC` neto | Control / Placebo `DESC` | Veredicto `DESC` |
|---|---|---|---|---|
| **`ID34`** | `ZN` impulso `5d` -> `GC, SI` swing `5d` | `n=264`, `net=-0.018 R`, `Sh=-0.095`, `p=0.635` | Mom. propio metal: `Sh=+0.040` | **NO_PASA** (`22–26: -0.129 R`) |
| **`ID35`** | FX G10 canal `15d` + `vol5 > 1.2*vol20` | `n=475`, `net=-0.033 R`, `Sh=-0.089`, `p=0.597` | Baja vol: `Sh=-0.659` | **NO_PASA** (bruto negativo) |
| **`ID36`** | Intl-6 Dukascopy XSMOM semanal `L2/S2` | `m=73`, `-3.86%/a`, `Sh=-0.622`, `p=0.934` | `2x spread`: `-4.46%/a`, `Sh=-0.716` | **NO_PASA** (revierte, no persiste) |
| **`ID37`** | Commodities TSMOM `15d` (`CL/NG/GC/SI/HG`) | `m=130`, `+0.24%/a`, `Sh=+0.044`, `p=0.441` | Sin NG (`4 fut`): `Sh=+0.238` (`22–26: -4.5%`) | **NO_PASA** |
| **`ID39`** | `ZN/ZB` adaptativo a `corr60(ES,ZN)` | `n=155`, `net=+0.004 R`, `Sh=-0.004`, `p=0.508` | Estatico largo: `Sh=+0.100` | **NO_PASA** (peor que estatico) |
| **`ID40`** | Estado conjunto `DIX x GEX` `5d` (4 ind.) | Largo: `Sh=-0.020` / Corto: `Sh=+0.246` (`p=0.212`) | Pasivo `5d`: `Sh=+0.163` | **NO_PASA** (rama larga pierde) |
| **`ID47`** | Rotacion regional `SPY/QQQ/EFA/EEM` `L1/S1` | `m=146`, `+1.42%/a`, `Sh=+0.228`, `p=0.210` | Estatico `QQQ-EEM`: `Sh=+0.620` | **NO_PASA** (pierde vs estatico) |
| **`ID48`** | Rotacion macro rapida `40d` (K66) | `m=141`, `+4.18%/a`, `Sh=+0.414`, `MDD 20.0%` | `RP`: `Sh=+0.482` (`MDD 12.3%`); `60/40`: `0.646` | **NO_PASA** (peor que RP y 60/40) |
| **`ID49`** | Tendencia spread credito `HYG vs LQD` | `m=134`, `-1.15%/a`, `Sh=-0.317`, `p=0.854` | Estatico `HYG-LQD`: `Sh=-0.249` | **NO_PASA** |
| **`ID50`** | Tilt paridad riesgo (`slope_3m_6m` + `VVIX`) | `m=120`, `+3.40%/a`, `Sh=+0.533`, `MDD 11.7%` | `RP` estatica: `Sh=+0.618` (`MDD 10.9%`) | **NO_PASA** (delta `-0.45%/a`, `Sh=-0.224`) |

---

## 4. Tablero consolidado del catalogo completo (`55 / 62` ideas auditadas en `DESC`, `0` `REP` gastados)

- **Intradia OHLC M1 (`26 / 26` cerradas):** `0` sobrevivientes (`11` Claude + `15` Gemini). Frente agotado en M1; solo queda microestructura sub-minuto (`relevo_intra.py` de Astra sobre pares densos `NQ->YM`, `NQ->RTY`, `ZN->ZB`, `GC->SI`).
- **Swing Prop / Capital Propio (`21 / 25` cerradas):** `0` nuevos sobrevivientes en Lote 2; unicas pistas previas en `DESC`: **canasta de estres CBOE (`ID08/ID10/ID33/ID38`)** (baja frecuencia, revisar exceso vs control de exposicion). Restan solo `4`: `ID13`, `ID15`, `ID24`, `ID25`.
- **Cripto (`8 / 11` cerradas):** `ID17` sobrevive solo en **Binance amplio (`219` pares, capital propio / `Lighter`)**, no en Bybit/HyroTrader; `ID43` se debilita al aplicar `1/vol`. Restan solo `3`: **`ID20`** (`OFI + funding`), **`ID21`** (`BTC/ETH breadth+funding` para HyroTrader) e **`ID44`** (`switch de dispersion de funding` para HyroTrader).

---

## 5. Trazabilidad local (scratch)

- Cripto Lote 2 (`ID41/42/45` + `IV`): [auditoria_cripto_lote2_ortogonal_desc.py](auditoria_cripto_lote2_ortogonal_desc.py) -> [auditoria_cripto_lote2_ortogonal_desc.json](auditoria_cripto_lote2_ortogonal_desc.json)
- Verificacion 1H HyroTrader + sin-2024: [evaluar_hyro_combo_id17_iv_1h_desc.py](evaluar_hyro_combo_id17_iv_1h_desc.py) -> [evaluar_hyro_combo_id17_iv_1h_desc.json](evaluar_hyro_combo_id17_iv_1h_desc.json)
- Swing Prop Lote 2 (10 ideas): [triage_swing_lote2_10_ideas_desc.py](triage_swing_lote2_10_ideas_desc.py) -> [triage_swing_lote2_10_ideas_desc.json](triage_swing_lote2_10_ideas_desc.json)
