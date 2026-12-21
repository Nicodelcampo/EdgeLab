Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Auditoria forense cripto (ID17 + ablaciones + ID19/ID43/ID46) y evaluacion HyroTrader — SOLO DESC (2026-12-20)

> [!IMPORTANT]
> **Protocolo estricto:** 100 % **solo `DESC`** (`< 2026-10-01`, `39` meses `2021–2026` en Binance limpio; `32` meses / `942` dias `2022–2026` en Bybit PIT). **Cero lectura** de `REP`, `HOLDOUT` o `TERMINAL`. **Cero escrituras** en `E:\EdgeLab-rev1206` ni en los worktrees de Astra.
>
> **Control causal y de universo:** se excluyeron `TRADFI_EXCLUDE` + acciones tokenizadas (`SKHYNIXUSDT` y `SNDKUSDT` detectadas y removidas, quedando `219` pares limpios), se incluyo funding real (`funding_1d_panel_pre20261001.parquet`) + costo de deriva diaria de pesos, y se verifico **invariancia causal bit-a-bit por prefijo** (corte `2024-06-30`, diferencia maxima de pesos = `0.0`).

---

## 1. Hallazgos clave en una pagina

1. **`ID17_COMPLETA` (`log(qvol_7d/qvol_30d) * signo(ret_7d)`) es una interaccion genuina y ortogonal, pero su alfa individual vive en Binance amplio y en Bybit brilla como diversificador negativo:**
   - **Prueba por ablacion (Binance limpio, `10 bps + deriva`, `39m DESC`):** ni `ABL_SOLO_SIGN_7D` (`Sh = 0.078`, `p = 0.442`) ni `ABL_SOLO_QVOL_RATIO` (`Sh = 0.599`, `p = 0.135`, `sin_top3 = -0.57%`) funcionan solos. Al multiplicarlos surge **`ID17_COMPLETA`** con **`Sh = 1.276` (`+57.1 %/a`, `p = 0.0141`, `MDD 23.8 %`, `sin_top3 = +25.9 %/a`)** y correlacion casi nula contra `CRIPTO_COMBO` (`+0.035` diaria) y `BTC` (`+0.002`).
   - **Limite critico en Bybit PIT (`>= 180d & vol >= 50M`, `32m DESC`):** individualmente `ID17` cae a **`Sh = 0.433` (`+11.7 %/a`, `p = 0.234`, `MDD 32.8 %`, `sin_top3 = -4.35 %`, `2025 = -21.6 %`)** porque gran parte de su renta proviene de mid-caps excluidas por Bybit.
   - **Valor real en Bybit (hueco *"Sin medir"* de `CRIPTO_PROP_HYRO`):** su correlacion contra `CRIPTO_COMBO` restringido a Bybit es **negativa (`-0.118` diaria / `-0.185` mensual)** y **`-0.222` diaria contra `ID43`**. Mezclarlo recorta drasticamente la volatilidad y el peor dia intradia.
2. **`ID43_PATH_EFF_7D_4H` (`ret_7d / sum(|ret_4h|)`) es la sorpresa mas estable en Bybit (`5/5` anos positivos `2022–2026`):**
   - **Binance limpio (`10 bps + deriva`):** **`Sh = 1.413` (`+81.8 %/a`, `p = 0.0088`, `MDD 18.5 %`, `sin_top3 = +41.2 %/a`)**; sobrevive incluso a `40 bps` (`Sh = 0.978`, `p = 0.0457`).
   - **Bybit PIT (`10 bps + deriva`):** **`Sh = 1.059` (`+30.7 %/a`, `p = 0.0371`, `MDD 16.1 %`, `sin_top3 = +11.45 %/a`)**, positivo en los 5 anos (`2022: +4.8%`, `2023: +17.7%`, `2024: +32.6%`, `2025: +5.1%`, `2026: +21.8%`).
   - **Matiz honesto:** correlaciona `+0.892` con momentum puro `7d` (`ABL_SOLO_MOM_7D`) y `+0.500` diario / `+0.604` mensual con `CRIPTO_COMBO` Bybit; es una version de mejor calidad/menor drawdown de momentum, no un factor ortogonal como `ID17`.
3. **Evaluacion oficial en HyroTrader (`edgelab.propfirm.cuenta.evaluar`, `DESC 2022–2026`, `942` dias, trayectoria 4H simultanea exacta, ventaja contraida al `50 %`):**
   - Nuestra reconstruccion de `BASE_COMBO_BYBIT_100` reproduce con paridad exacta la linea `DESC` de `CRIPTO_PROP_HYRO` (`Sh = 1.059`, `p = 0.0431`, `+33.9 %/a` vs `Sh = 1.06`, `p = 0.042`, `282.6 USD/mes/10k` en Claude).
   - Al combinar **`50 % CRIPTO_COMBO + 25 % ID17 + 25 % ID43`** en Bybit `DESC`:
     - El Sharpe sube de **`1.059` a `1.312` (`+24 %`, `p = 0.0162`)**, el MDD mensual baja de **`16.9 %` a `12.9 %`**, la volatilidad anual cae de **`32.0 %` a `21.0 %`** y el peor dia 4H a `1x` cae casi a la mitad (**`-6.50 % -> -3.69 %`**).
     - En **`HYRO_UN_PASO | vol15` (zona prudente)** con ventaja contraida al 50 %: `P(retiro <= 12m)` sube de **`50.1 %` a `61.5 %`** (vs `35.9 %` sin ventaja), el **neto esperado a 12 meses casi se duplica (`+$2,641 -> +$5,100`, superavit sobre azar `+$2,720 -> +$4,069`)** y la mediana al primer retiro baja de `9.4` a `8.4` meses.
     - En **`HYRO_UN_PASO | vol20`** (solo requiere `0.95x` de apalancamiento en la mezcla): `P(retiro <= 12m) = 74.6 %` (`90.8 %` sin recorte), neto 12m **`+$7,170`** (`+$5,189` sobre azar) y neto 24m **`+$17,254`** (`+$33,142` sin recorte).
   - **Advertencia obligatoria:** bajo la cota extrema `min_pesimista` (todas las patas tocando high/low de barra 4H en el mismo instante), **ninguna** cartera pasa (`P12 = 1 %–19 %`), y `ID17`/`ID43` todavia no tienen ponderacion por volatilidad inversa ni control de squeeze ni verificacion en barras 1H.
4. **Descartes limpios:** `ID46_OFI_FIP_14D` es negativo en ambos universos (`Sh = -0.215` Binance, `-0.474` Bybit) -> **descartar**. `ID19_BTC_RESIDUAL_7D` se debilita en Bybit (`Sh = 0.626`, `p = 0.153`, `2026 = -19.7%`, `sin_top3 = +0.10%`) -> **baja prioridad**.

---

## 2. Auditoria comparativa: Binance limpio (219 pares) vs Bybit PIT (HyroTrader) — SOLO DESC

Todos los resultados usan **`10 bps` por lado + deriva diaria de pesos + funding real** (rebalanceo lunes, top-6 / hold <= 12, dollar-neutral 100 % bruto).

### A. Universo Binance limpio (`39` meses `DESC`, `2021–2026`)

| Factor | Ret. anual | Sharpe `10 bps` | IC 90 % | `p` mensual | MDD | Sin top-3 (`%/a`) | Sharpe `40 bps` | Funding (`%/a`) | Corr. dia vs Combo |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| **`ID17_COMPLETA`** | **+57.1 %** | **1.276** | `[0.57, 1.99]` | **0.0141** | 23.8 % | **+25.9 %** | 0.730 | +7.35 % | **+0.035** |
| `ABL_SOLO_SIGN_7D` | +3.1 % | 0.078 | `[-0.73, 1.06]` | 0.4418 | 73.3 % | -18.3 % | -0.470 | +3.29 % | +0.262 |
| `ABL_SOLO_QVOL_RATIO` | +38.4 % | 0.599 | `[-0.18, 1.28]` | 0.1347 | 60.8 % | -0.6 % | 0.288 | +10.56 % | +0.207 |
| `ABL_SOLO_MOM_7D` | +84.5 % | 1.495 | `[0.82, 2.32]` | 0.0048 | 23.8 % | +49.2 % | 1.042 | +10.20 % | +0.414 |
| **`ID43_PATH_EFF_7D_4H`** | **+81.8 %** | **1.413** | `[0.82, 2.13]` | **0.0088** | **18.5 %** | **+41.2 %** | **0.978** | +10.01 % | +0.467 |
| `ID19_BTC_RESIDUAL_7D` | +46.2 % | 1.293 | `[0.55, 2.23]` | 0.0082 | 23.0 % | +24.7 % | 0.611 | +2.88 % | +0.578 |
| `ID46_OFI_FIP_14D` | -5.5 % | -0.215 | `[-0.99, 0.60]` | 0.6654 | 50.6 % | -17.7 % | -0.807 | -2.42 % | +0.038 |

### B. Universo Bybit PIT (`>= 180d & vol >= 50M`, `32` meses `DESC`, `2022–2026`)

| Factor | Ret. anual | Sharpe `10 bps` | IC 90 % | `p` mensual | MDD | Sin top-3 (`%/a`) | Anos + (`22–26`) | Corr. dia vs Combo Bybit |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| **`ID43_PATH_EFF_7D_4H`** | **+30.7 %** | **1.059** | `[0.28, 1.90]` | **0.0371** | **16.1 %** | **+11.5 %** | **5 / 5** | +0.500 |
| `ABL_SOLO_MOM_7D` | +39.9 % | 1.027 | `[0.25, 1.77]` | 0.0466 | 19.5 % | +11.8 % | 5 / 5 | +0.426* |
| `ABL_SOLO_SIGN_7D` | +19.6 % | 0.689 | `[-0.08, 1.36]` | 0.1250 | 21.2 % | -2.4 % | 4 / 5 | +0.377* |
| `ID19_BTC_RESIDUAL_7D` | +13.9 % | 0.626 | `[-0.38, 1.64]` | 0.1527 | 23.6 % | +0.1 % | 4 / 5 (`26: -19.7%`) | +0.280* |
| **`ID17_COMPLETA`** | +11.7 % | 0.433 | `[-0.60, 1.63]` | 0.2340 | 32.8 % | -4.4 % | 3 / 5 (`25: -21.6%`) | **-0.118** |
| `ID46_OFI_FIP_14D` | -12.8 % | -0.474 | `[-1.77, 0.39]` | 0.7801 | 64.8 % | -31.5 % | 1 / 5 | +0.007* |

*\*Nota: en la corrida 1 (`auditoria_forense`), los marcados con asterisco se compararon contra `CRIPTO_COMBO` sin filtro Bybit; para `ID17` y `ID43` se recalculo la correlacion exacta contra `CRIPTO_COMBO` restringido a Bybit (`restringir=True`): **`ID17` = `-0.118` diaria / `-0.185` mensual**, **`ID43` = `+0.500` diaria / `+0.604` mensual**, **`ID17` vs `ID43` = `-0.222` diaria**.*

---

## 3. Mezclas Bybit y evaluacion HyroTrader (`edgelab.propfirm.cuenta`, SOLO DESC `2022–2026`)

Se uso el simulador oficial `edgelab.propfirm.cuenta.evaluar` (`6.000` caminos bootstrap por bloques de `10` dias, horizonte `2` anos, `costo_plano = 0.0020 * bruto_medio`, **ventaja contraida al `50 %`**) con la **trayectoria intradia simultanea exacta a 4H** (`min_4h`).

### A. Resumen de carteras (`DESC 2022–2026`, `942` dias, `1x` nominal)

| Cartera Bybit (`DESC`) | Ret. anual | Vol. anual | Sharpe | `p` mensual | MDD mensual | Peor dia 4H (`1x`) | `HYRO_UN_PASO vol20` P12 (`50%`) | Neto 12m (`50%` / `0%`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `BASE_COMBO_BYBIT_100` | +33.9 % | 32.0 % | 1.059 | 0.0431 | 16.9 % | -6.50 % | 67.9 % | +\$5,206 / +\$1,106 |
| `ID43_BYBIT_100` | +30.7 % | 29.0 % | 1.059 | 0.0371 | 16.1 % | -9.37 % | 66.4 % | +\$5,048 / +\$1,470 |
| `MEZCLA_75_COMBO_25_ID17` | +28.4 % | 23.7 % | 1.196 | 0.0274 | 13.3 % | -4.94 % | 72.2 % | +\$5,792 / +\$1,395 |
| **`MEZCLA_65_COMBO_35_ID17`** | +26.2 % | 21.2 % | 1.233 | 0.0246 | 13.4 % | -4.36 % | **76.3 %** | **+\$7,398** / +\$2,575 |
| `MEZCLA_60_COMBO_20_ID17_20_ID43` | +28.8 % | 22.8 % | 1.265 | 0.0192 | 13.3 % | -4.23 % | 72.1 % | +\$5,848 / +\$1,124 |
| **`MEZCLA_50_COMBO_25_ID17_25_ID43`** | +27.6 % | **21.0 %** | **1.312** | **0.0162** | **12.9 %** | **-3.69 %** | **74.6 %** | **+\$7,170** / +\$1,981 |
| `MEZCLA_70_COMBO_30_ID43` | +33.0 % | 28.5 % | 1.155 | 0.0266 | 15.6 % | -5.72 % | 65.1 % | +\$4,427 / +\$249 |

### B. Grilla de volatilidad en `HYRO_UN_PASO` (`min_4h` simultaneo, ventaja al `50 %`)

| Cartera | `vol12` P12 / Neto12 (`+alfa`) | `vol15` P12 / Neto12 (`+alfa`) | `vol20` P12 / Neto12 (`+alfa`) | `vol20` Neto24 (`50%` / `medida`) | Mediana 1er retiro (`vol15` / `vol20`) |
|---|---|---|---|---|---|
| `BASE_COMBO_BYBIT_100` | 41.8 % / +\$2,504 (`+$2,273`) | 50.1 % / +\$2,641 (`+$2,720`) | 67.9 % / +\$5,206 (`+$4,100`) | +\$12,942 / +\$25,330 | 9.4 m / 7.3 m |
| `MEZCLA_65_COMBO_35_ID17` | 47.0 % / +\$2,973 (`+$2,625`) | **62.3 %** / **+\$5,114** (`+$3,712`) | **76.3 %** / **+\$7,398** (`+$4,823`) | **+\$17,540** / +\$31,631 | 8.3 m / 6.3 m |
| **`MEZCLA_50_COMBO_25_ID17_25_ID43`** | **47.5 %** / **+\$3,052** (`+$2,853`) | **61.5 %** / **+\$5,100** (`+$4,069`) | **74.6 %** / **+\$7,170** (`+$5,189`) | **+\$17,254** / **+\$33,142** | 8.4 m / 6.5 m |

> [!CAUTION]
> **Por que no se debe celebrar todavia:**
> 1. **Solo `DESC`:** ni `ID17` ni `ID43` han tocado `REP` ni `HOLDOUT`. La seleccion de pesos (`50/25/25`, `65/35`) es diagnostico exploratorio en `DESC` y no constituye confirmacion.
> 2. **Cota `min_pesimista` sigue `NO_APTA` (`P12 = 1 %–19 %`):** antes de pre-registrar una mezcla para HyroTrader, `ID17` y `ID43` deben llevar la misma capa de riesgo que `CRIPTO_COMBO` (ponderacion por volatilidad inversa + tope de squeeze) y verificarse con **barras de 1 hora** (`1H`).
> 3. **Alternativa en capital propio (`Binance` / `Lighter`):** fuera del filtro estrecho de Bybit, `ID17` (`Sh = 1.28`, corr `+0.035` vs Combo) + `ID43` (`Sh = 1.41`) + `CRIPTO_COMBO` conforman una canasta mucho mas fuerte y sin costos de evaluacion ni tope diario del 4 %.

---

## 4. Novedad de Astra: cierre de calibracion `calib2` (25.000 mundos)

En lectura pasiva de [informe.json](informe.json), el paquete completo de evaluacion de Astra termino con resultado limpio:

- **Mundos nulos:** `12.000` -> **`0` falsos positivos** (`fpr_sup = 0.000307 <= 0.0004`, cumple la cota pre-fijada al 97.5 %).
- **Mundos alternativos:** `6.000` -> **`29` recuperaciones exactas** y **`0` identificaciones erroneas** (`inventario: 18/1953`, `asia: 10/2032`, `londres: 1/2015`; concentradas en senal fuerte nivel `3`: `27/1519`).
- Pendiente solo la auditoria y cierre formal de Astra dentro de su propio worktree (sin intervencion nuestra).

---

## 5. Trazabilidad local (scratch)

- Auditoria forense `ID17` + ablaciones + `ID19/ID43/ID46`: [auditoria_forense_cripto_id17_y_lote_desc.py](auditoria_forense_cripto_id17_y_lote_desc.py) -> [auditoria_forense_cripto_id17_y_lote_desc.json](auditoria_forense_cripto_id17_y_lote_desc.json)
- Simulacion HyroTrader (`edgelab.propfirm.cuenta`): [evaluar_hyro_mezclas_cripto_desc.py](evaluar_hyro_mezclas_cripto_desc.py) -> [evaluar_hyro_mezclas_cripto_desc.json](evaluar_hyro_mezclas_cripto_desc.json)
- Grilla `vol10–20` HyroTrader: [hyro_tabla_vols_desc.py](hyro_tabla_vols_desc.py) -> [hyro_tabla_vols_desc.json](hyro_tabla_vols_desc.json)

---

## 6. Proximo paso automatico (ola intradia `ID51–ID62` en `DESC`)

Siguiendo el referente principal (**edges intradia primero** para `LucidFlex` / `Tradeify`, sin overnight y sobre spreads reales medidos), la proxima ola evaluara en **`DESC` puro (`< 2026-10-01`, K68 estricto)** las ideas intradia aun no medidas del Lote 3 (`ID51–ID62`), priorizando:
1. **`ID53`** (ruptura tras defensa fallida del rango de 1ra hora — pista abierta en `F-IB-MADONNA-NO-DEFIENDE`),
2. **`ID54`** (fade RTH tras dia de tendencia ultra-limpia — pista abierta en `F-SELECTIVIDAD-INVERSA`, midiendo pata larga y corta por separado),
3. **`ID55` / `ID56` / `ID57`** (shocks cross-asset premarket `ZN -> NQ/RTY`, `HG -> RTY/YM`, `CL -> ZN/ZB`),
4. **`ID58` / `ID59` / `ID60` / `ID61`** (lull de mediodia indices, 08:30 FX `6E/6B`, `CL` 11:05–14:30, `GC` Londres -> `SI/HG`).
