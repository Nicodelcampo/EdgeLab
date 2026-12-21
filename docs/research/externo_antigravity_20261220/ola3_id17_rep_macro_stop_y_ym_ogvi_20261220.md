Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Ola 3 — Cierre `ID17` (`REP`), `Macro → Intradía Prop` v2 (`7` patas + `DLL` estricto) y propuesta `YM` OG/VI

Fecha: `2026-12-20` · Alcance: cero lectura de `HOLDOUT` ni `TERMINAL >= 2026-10-01` · `E:\EdgeLab-rev1206` y worktrees de Astra intactos.

---

## 1. Propuesta concreta para aglomeraciones OG/VI en `YM`

### Antecedentes verificados (sin repetir errores)
- **`U1-CRUZADO` (`USATECH` → `NQ`)** funcionó **porque el sensor era el CFD de Dukascopy**, no el futuro (`+16,8/+21,5 pts` vs `+0,4` en `NQ` propio; anticorrelado con `R −0,584`, `SOM −0,322`, `T −0,252`).
- **`T2_3_U1_NQ_A_YM_CRUZADO` (`NQ → YM`)** ya está **`NO_REPETIR`** (`DESCARTADA_EN_A5`, `p_Simes = 0,5661`). **No re-correr `NQ → YM`.**
- **`E:\dukascopy_desarrollo\USA30IDXUSD`** **ya está descargado en disco**: **`3.226` archivos `.csv`** (`2016-01-04.csv` → `2026-09-30.csv`), justo hasta la frontera pre-holdout (`< 2026-10-01`). Todavía no está convertido a `parquet_dev`.
- `edgelab/bridge/indicators/bandas_concentracion.py` ya implementa las bandas causales `OG+VI`, pero **advertencia de look-ahead**: su `t1` se extiende con barras futuras. En el diagnóstico de hoy se usó un *snapshot* causal exacto en `t_ini` (`detectar_bandas_fast` con paridad numpy).

### Diagnóstico rápido `DESC` en `YM` (`11` meses recientes `2025-02..2026-07`, `273` días `DESC`, `costo_base MYM = 7,49 pts`)

| Grilla (`alto` pts / `umbral` zonas) | Bandas totales | Bandas / día | Duración media (h) |
| --- | ---: | ---: | ---: |
| `h20_u8` | `1.126` | `4,12` | `18,8` |
| `h30_u5` | `1.198` | `4,39` | `21,1` |
| **`h30_u8`** | **`963`** | **`3,53`** | **`19,9`** |
| `h30_u12` | `750` | `2,75` | `19,1` |
| `h40_u8` | `834` | `3,05` | `20,8` |

Lente de entrada límite en banda `h30_u8` viva **debajo** del precio en días macro (`IBS_prev < 0,20` o `VIX_STRESS`), stop `piso − 10 pts` (estrictamente causal en `t_ini`):

| Ventana | Días macro | Fills lente (`tasa`) | `open` neto (pb) | `open` MAE p95 (USD) | `lente` neto (pb) | `lente` MAE p95 (USD) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `RTH_OPEN` | `69` | `40` (`58,0 %`) | `−7,00` | `\$321,14` | `−4,25` | `\$23,75` |
| `RTH_CLOSE` | `67` | `18` (`26,9 %`) | `−1,18` | `\$263,29` | **`+8,82`** | `\$23,75` |

> [!WARNING]
> **Chequeo de fricción (`F-STOP-GRANDE-FRENTE-A-FRICCION`):** en `MYM`, `c_base = 7,49 pts` (`\$3,745`). Un stop de `30 + 10 = 40 pts` paga **`0,187 R` de fricción por operación** (más del doble del límite de `0,08 R`). Además, `n = 18` fills en `RTH_CLOSE` es puramente exploratorio en `DESC` (`0` significancia reclamada).

### Plan recomendado en 3 líneas (ordenado por valor esperado)
1. **Línea 1 (prioridad #1, replica el mecanismo de `U1-CRUZADO`):** ingestar los `3.226` CSVs de `USA30IDXUSD` (`2016-01-04` → `2026-09-30`) y correr el sensor **CFD `USA30IDXUSD` → futuro `YM`** (ya pre-registrado en `u1_cruzado_traslado_20261208` sin usar `NQ`), con geometría de stop amplio (`>= 94 pts` para mantener fricción `<= 0,08 R`).
2. **Línea 2 (lente macro causal con stop amplio):** probar las bandas `OG/VI` como filtro de entrada/ubicación de stop sobre las patas macro **`IBS10` / `VIX_STRESS` / `FOMC`** **con `alto >= 60–80 pts` y stop `>= 94–120 pts`** en todo `DESC 2017–2026` (evitando la fricción de `0,187 R`), y también en `ES`/`NQ` donde la fricción relativa es menor.
3. **Línea 3 (filtro causal de densidad `n0`):** usar únicamente `n0` (zonas contenidas **al nacer**, sin mirar `t1` ni `n` máximo futuro) como régimen de compresión/acumulación antes de `RTH_CLOSE`.

---

## 2. Cierre formal de `ID17` (`cripto_id17_vol_ratio_20261220`) — `NO_CONFIRMA_REP` → `NO_REPETIR`

Pre-registrada, bloqueada (`trial_shard.json`), validada en `puerta` (`L1..L4`) y evaluada en **una única lectura confirmatoria `REP`** reservada en `LibroLord` (`t = 1`, `nivel = 0,010937`, `p_simes = 0,592`, `rechazo = false`).

| Métrica | `DESC` (`1.154` d, `70` m) | `REP` (`360` d, `65` m) |
| --- | ---: | ---: |
| Universo / liquidez | `219` pares / `>= \$50M/d` | `219` pares / `>= \$50M/d` |
| Turnover diario medio | `10,70 %` | `10,88 %` |
| Retorno anualizado | `+60,99 %` | **`−9,84 %`** |
| Retorno acumulado | `+441,68 %` | `−18,41 %` |
| `MDD` | `−26,95 %` | **`−55,74 %`** |
| `Sharpe` diario (`10 bps` / `30 bps`) | `1,563` / `1,320` | **`−0,211` / `−0,419`** |
| `Sharpe` mensual (`IC90`) | `1,381` (`[0,99, 1,77]`) | `−0,077` (`[−0,68, 0,55]`) |
| `t_mes` / `p_mes` | `3,34` / `0,001` | `−0,18` / **`0,592`** |
| Placebo perm. (`pb/d` / `p`) | `−0,08` / `0,0025` | `−0,06` / **`0,6933`** |
| `ΔSh` vs `CRIPTO_COMBO` (`70/30` / `50/50`) | `+0,423` / `+0,429` | **`−0,590` / `−1,182`** |
| `corr_cola_10` vs `CRIPTO_COMBO` | `+0,088` | **`−0,496`** |

- Años en `REP`: **`4/6` negativos** (`2021: −0,05 %`, `2022: +1,00 %`, `2023: −9,43 %`, `2024: −0,30 %`, `2025: +3,26 %`, `2026: −4,18 %`).
- **Decisión:** **NO desplegar capital** ni reintentar variantes de `qvol_7d/qvol_30d * sign(ret_7d)` en cripto. Registrada como `F-CRIPTO-ID17-VOL-RATIO-NO` (`NO_REPETIR`) en [FACTORES.jsonl](FACTORES.jsonl) y cerrada en [RESULTADO.md](RESULTADO.md). Se eliminó además el import sin uso `combo_series` de [cripto_id17_vol_ratio.py](cripto_id17_vol_ratio.py).

---

## 3. `Macro → Intradía Prop` v2 (`DESC` solamente, stop barra-a-barra M1 + `DLL` estricto sin look-ahead)

> [!NOTE]
> **Auditoría propia (corrección de look-ahead):** en la corrida previa de `12` patas (`sin_stop__dll_propio`, `Sh = 1,054`), `_aplicar_dll_propio` usaba `np.maximum(eff_pnl, -dll_usd - cum_pnl)` cuando el `MAE` del slot tocaba `-dll_usd`, conservando recuperaciones posteriores del mismo slot. En la evaluación limpia de `7` y `8` patas de abajo se usó **`_aplicar_dll_propio_estricto`**: si el `MAE` del slot cruza `-dll_usd`, **liquida conservadoramente en `-dll_usd`** sin ver la recuperación.

### Efecto del stop `\$150` sobre cada pata individual (`DESC`, `1` micro)
- **Sobreviven o mejoran (`7` patas limpias):**
  - `F4_FOMC_RTY__GLOBEX` (`M2K`): `+\$21,00` → **`+\$21,00/op`** (`wr = 65,9 %`, `MAE p95 = \$58,38`)
  - `F4_FOMC_NQ__GLOBEX` (`MNQ`): `+\$31,67` → **`+\$30,72/op`** (`wr = 60,0 %`, `MAE p95 = \$131,50`)
  - `F4_FOMC_ES__GLOBEX` (`MES`): `+\$17,92` → **`+\$13,39/op`** (`wr = 49,5 %`, `MAE p95 = \$84,90`; `+\$17,92` intacto en `stop_250`)
  - `F6_VIX_RTY__LONDON` (`M2K`): `+\$2,97` → **`+\$5,43/op`** (`wr = 55,1 %`, `MAE p95 = \$150,00`)
  - `F4_FOMC_YM__RTH_OPEN` (`MYM`): `+\$6,03` → **`+\$5,39/op`** (`wr = 47,4 %`, `MAE p95 = \$127,19`)
  - `F1_IBS10_RTY__RTH_CLOSE` (`M2K`): `+\$10,19` → **`+\$11,31/op`** (`wr = 60,0 %`, `MAE p95 = \$115,76`)
  - `F1_IBS10_YM__RTH_CLOSE` (`MYM`): `+\$3,30` → **`+\$3,96/op`** (`wr = 49,1 %`, `MAE p95 = \$137,54`)
- **Excluidas (dañadas por el stop ajustado):** `F1_IBS20_EX10_NQ` (`−\$4,18`), `F1_IBS20_EX10_YM` (`−\$3,81`), `F6_VIX_ES` (`−\$0,63`), `F6_VIX_NQ` (`+\$8,27 → +\$1,99`), y `F1_IBS10_NQ` (ver comparación `7p` vs `8p` abajo).

### Canasta limpia disjunta `7` patas (`limpia_7p`) vs `8` patas (`+IBS10_NQ`) en LucidFlex (`2.500` rutas, `DLL` estricto)

| Variante | Stop | Escala | `50K` (`DLL \$400`) `Sh` | `pasa` | `cob 12m` | `qMAE` | Neto `12m` (`comp` / `50%` / `0%`) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| **`limpia_7p`** | `\$150` | `1x` | **`1,20`** | `14,1 %` | `0,5 %` | **`0,1 %`** | `−\$131` / `−\$134` / `−\$135` |
| **`limpia_7p`** | `\$150` | `2x` | **`1,14`** | `50,4 %` | `17,2 %` | **`11,7 %`** | `+\$56` / `−\$51` / `−\$101` |
| **`limpia_7p`** | `\$150` | **`3x`** | `0,89` | **`51,0 %`** | **`24,3 %`** | `40,5 %` | **`+\$245`** / **`+\$55`** / `−\$44` |
| **`limpia_7p`** | `\$250` | **`3x`** | `0,91` | **`52,6 %`** | **`25,7 %`** | `41,7 %` | **`+\$273`** / **`+\$64`** / `−\$41` |
| `limpia_7p` | `\$150` | `4x` | `0,63` | `38,8 %` | `18,6 %` | `76,1 %` | `+\$203` / `+\$54` / `−\$24` |
| `limpia_8p` (`+IBS10_NQ`) | `\$150` | `2x` | `0,77` | `47,3 %` | `19,0 %` | `44,2 %` | `+\$111` / `−\$6` / `−\$69` |
| `limpia_8p` (`+IBS10_NQ`) | `\$150` | `3x` | `0,43` | `35,7 %` | `14,6 %` | `82,5 %` | `+\$121` / `+\$43` / `−\$9` |

- **Hallazgo clave:** `IBS10_NQ` empeora drásticamente la relación riesgo/quiebra bajo stop fijo (`Sh` cae de `1,14 → 0,77` en `2x` y `0,89 → 0,43` en `3x`; `qMAE` se dispara de `11,7 % → 44,2 %` y `40,5 % → 82,5 %`).
- **`150K` (`DLL \$800`)** conserva `Sh = 1,14–1,20` en `1x–4x` (`qMAE = 0,0 %–7,1 %`), pero requiere escala **`6x–8x`** para alcanzar el target de evaluación en `252` días (`1x–4x` solo cobra `0 %–10,8 %`).
- **Advertencia:** todas las métricas de esta sección son **`DESC` solamente** (`1.318` sesiones en el span de `RTY`). Antes de operar o abrir `REP`, corresponde congelar la canasta `limpia_7p` (`stop_150` o `stop_250`) en un pre-registro formal y evaluar `1` sola lectura `REP` (y verificar `6x–8x` en `150K`).

---

## 4. Estado de repositorios, ramas y CI

- **Rama Fase 2 (`feat/spiral-phase2-macro-intraday-20261220`):** commit **`55d2b2085`** pusheado a `origin` ([E:\EdgeLab-wt-spiral-phase2-20261220](EdgeLab-wt-spiral-phase2-20261220)).
  - Incluye: cierre formal de `ID17` (`RESULTADO.md`, `RESULTADO.json`, `SERIES_DESC_REP.csv.gz`, `trial_shard.json`, `LIBRO_LORD.json`, `F-CRIPTO-ID17-VOL-RATIO-NO` en `FACTORES.jsonl`), limpieza del import sin uso en `cripto_id17_vol_ratio.py`, port de los 3 fixes del visor en `viewer/nt8_bridge/index.html`, e índices regenerados (`2.607` documentos, `46` módulos, `0` problemas).
  - Verificación local: **`93 passed in 59.64s`** (`EXIT_PYTEST=0`).
- **PR #237 (`chore/hygiene-memory-spiral-20261220` en `baa4bafbc`):** `cpu-base` **PASS** (`2m48s`), `navigation-only` **PASS** (`50s`); `pytest research (python 3.12)` y `pytest resto (python 3.12)` siguen **pending** en GitHub Actions.
- **`E:\EdgeLab-rev1206`:** limpio (`git status --short` vacío).
- **Visor `YM` M1 LuxImb:** sigue activo en `http://127.0.0.1:8092/` (`task-13494`).
