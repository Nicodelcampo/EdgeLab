Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Ola 4 — Edge real: `limpia_7p` (`REP`) y `USA30IDXUSD → YM` (`DESC`, 10 años)

Fecha: `2026-12-20` · Foco: **100 % edge neto real** (cero simulaciones de cuentas prop) · Cero lectura de `HOLDOUT` ni `TERMINAL >= 2026-10-01` · `E:\EdgeLab-rev1206` y worktrees de Astra intactos.

---

## 1. `Macro → Intradía (limpia_7p)` — Lectura única en `REP` (`LibroLord`)

- Pre-registrada (`3903d11f6`, `bruto_sd = 0,242 <= 0,60`), bloqueada (`trial_shard.json`), aprobada en `puerta` (`L1..L4`) y evaluada en **una sola lectura `REP`** (`LibroLord`: `t = 1`, `nivel = 0,010937`, `p_simes = 0,248`, `rechazo = false`).
- **Veredicto formal:** **`NO_CONFIRMA_REP`** (registrada como `PISTA_VIVA` en `FACTORES.jsonl` como `F-MACRO-INTRADIA-LIMPIA7P-REP`).

| Métrica (cartera 7 patas, `1` micro/pata, stop `\$150`) | `DESC` (`1.318` ses, `63` m) | `REP` (`395` ses, `19` m) |
| --- | ---: | ---: |
| Operaciones / días activos | `610` / `356` | `168` / `99` |
| Neto `1×` / `2×` costo (USD) | `+\$8.007,30` / `+\$5.831,26` | `+\$637,76` / `+\$96,77` |
| Neto / op (`R_medio_op`) | `+\$13,13` (`+0,0875 R`) | `+\$3,80` (`+0,0253 R`) |
| `MDD` (USD) | `-\$723,65` | `-\$624,69` |
| `Sharpe` diario (`1×` / `2×`) | `1,200` / `0,885` | `0,447` / `0,069` |
| `Sharpe` mensual (`IC90`) | `1,219` (`[0,66; 1,78]`) | `0,496` (`[-0,68; 1,25]`) |
| `t_mes` / `p_mes` | `2,79` / `0,011` | `0,62` / **`0,248`** |
| Placebo fechas permutadas (`B=400`) | `-\$1.574,28` / `p = 0,0025` | `-\$363,68` / **`p = 0,1022`** |

### El hallazgo estructural por pata (sin re-selección sobre este `REP`)

| Pata | `DESC` USD/op (`R/op`, `2×`) | `REP` USD/op (`R/op`, `2×`) | `REP` ops | Lectura |
| --- | ---: | ---: | ---: | --- |
| `F4_FOMC_RTY__GLOBEX` | `+\$21,00` (`+0,140 R`, `+\$18,12`) | `-\$1,98` (`-0,013 R`, `-\$4,86`) | `10` | **Se revierte** |
| `F6_VIX_RTY__LONDON` | `+\$5,43` (`+0,036 R`, `+\$2,71`) | `-\$7,57` (`-0,050 R`, `-\$10,25`) | `45` | **Se revierte** |
| `F1_IBS10_RTY__RTH_CLOSE` | `+\$10,59` (`+0,071 R`, `+\$7,71`) | `-\$8,46` (`-0,056 R`, `-\$11,20`) | `43` | **Se revierte** |
| **`F4_FOMC_NQ__GLOBEX`** | **`+\$70,51` (`+0,470 R`, `+\$62,66`)** | **`+\$44,49` (`+0,297 R`, `+\$40,93`)** | `10` | **Sostiene fuerte** |
| **`F4_FOMC_YM__RTH_OPEN`** | `+\$5,21` (`+0,035 R`, `+\$1,74`) | **`+\$14,96` (`+0,100 R`, `+\$11,21`)** | `10` | **Sostiene** |
| **`F1_IBS10_YM__RTH_CLOSE`** | `+\$0,09` (`+0,001 R`, `-\$3,71`) | **`+\$18,84` (`+0,126 R`, `+\$15,28`)** | `40` | **Sostiene** |
| `F4_FOMC_ES__GLOBEX` | `+\$39,06` (`+0,260 R`, `+\$33,43`) | `+\$1,35` (`+0,009 R`, `-\$4,42`) | `10` | Positivo débil |

- **Toda la caída en `REP` salió de `RTY` (`-\$723,89`)**, elegido porque se vio bien en `DESC` (`2017–2026`). **No repetir patas de `RTY` con stop `\$150`.**
- **`NQ/YM/ES` sostuvieron `4/4` positivas (`+\$1.361,64` en `REP`)**. Disciplina: no se re-selecciona sobre este mismo `REP`; sólo pueden confirmarse en **forward / datos no vistos** (lidera `F4_FOMC_NQ__GLOBEX`).

---

## 2. `USA30IDXUSD → YM` (`DESC` 10 años, `3,38 M` barras M1 ingestadas)

Ingesta limpia en `E:\dukascopy_parquet_dev\USA30IDXUSD\USA30IDXUSD_m1.parquet`: `3.225` CSVs, `0` vacíos, `3.380.669` barras M1 (`2016-01-04` → `2026-09-30 20:14Z`), `120` filas descartadas en la frontera HOLDOUT-A4, `0` errores de monotonía/precios, spread mediano `3,002 pts`, solape exacto `shift=0` con `YM` (`1.869.171` barras comunes `DESC`).

### Experimento A — `U1-CRUZADO-TRASLADO` exacto (`USA30 → YM`, `DESC 2016–2026`)
**Refutada de plano en `DESC`:** clásico espejismo de puntos positivos (`+4,431 pts` brutos, `acierto = 62,2 %–64,6 %`) pero **`bruto_R_op = −0,0071 R`** por stops más grandes (`riesgo_mediano = 99 pts`).

| Contrato | `n` (`ses`) | Bruto (`R/op`) | Neto (`R/op`) | `R_total` | `IC90` | `p_boot_ses` | Años negativos |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| `MYM` base (`7,49 pts`) | `1.172` (`534`) | `−0,0071` | **`−0,1581`** | **`−185,26 R`** | `[−0,194; −0,123]` | `1,000` | **`11 / 11`** |
| `YM` std (`5,05 pts`) | `1.172` (`534`) | `−0,0071` | **`−0,1089`** | **`−127,65 R`** | `[−0,141; −0,077]` | `1,000` | **`10 / 11`** (`2022 +0,017 R`) |

### Experimento B1 — Bandas `OG/VI` de stop amplio (`u=8`, `09:30` → `2R` / `15:55`, `46` meses `DESC 2020–2026`)

| Estrategia | `n` | Bruto (`R/op`) | Neto (`R/op`) | `R_total` | `p_mes` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `YM_h60_u8` | `414` | `−0,0854` | `−0,1790` | `−74,10` | `1,000` |
| `YM_h80_u8` | `344` | `−0,0352` | `−0,1101` | `−37,87` | `0,914` |
| `YM_h100_u8` | `323` | `+0,0517` | `−0,0107` | `−3,46` | `0,552` |
| `USA30_h60_u8` | `387` | `−0,0641` | `−0,1577` | `−61,03` | `0,998` |
| `USA30_h80_u8` | `340` | `−0,0035` | `−0,0784` | `−26,67` | `0,854` |
| `USA30_h100_u8` | `316` | `+0,0200` | `−0,0424` | `−13,41` | `0,732` |

**`0 / 6` positivas en neto.** Subir `h60 → h100` mejora principalmente por diluir la fricción fija (`F-STOP-GRANDE-FRENTE-A-FRICCION`).

### Experimento B2 — Lente Macro `OG/VI` (`h80_u8`, stop `100 pts`, días `IBS20/VIX/FOMC`, `46` meses `DESC`)

| Ventana | Variante | `n` | Bruto (`R/op`) | Neto (`R/op`) | `p_boot_ses` | `p_mes` |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `RTH_CLOSE` | `open_stop100` | `308` | `−0,0887` | `−0,1636` | `0,991` | `0,972` |
| `RTH_CLOSE` | `lente_YM_h80` | `64` | `−0,2261` | `−0,3010` | `0,974` | `0,950` |
| `RTH_CLOSE` | `lente_USA30_h80` | `61` | `−0,2474` | `−0,3223` | `0,995` | `0,984` |
| `RTH_OPEN` | `open_stop100` | `314` | `−0,0408` | `−0,1157` | `0,909` | `0,884` |
| `RTH_OPEN` | `lente_YM_h80` | `110` | `−0,0394` | `−0,1143` | `0,790` | `0,758` |
| `RTH_OPEN` | `lente_USA30_h80` | `111` | **`+0,2202`** | **`+0,1453`** | `0,193` | `0,108` |

> [!WARNING]
> **Chequeo anti-autoengaño de `RTH_OPEN lente_USA30_h80`:** `R_total = +16,13 R`, pero **el año `2024` solo explica `+14,83 R` (`92 %` del total)**. Los otros 6 años suman `+1,30 R` en `93` operaciones (`+0,014 R/op` ≈ cero), con `IC90 = [−0,118; +0,432]`. **No es evidencia de edge.** La pista de `RTH_CLOSE` con `n = 18` también se desintegró en la muestra completa (`−0,322 R`).

---

## 3. Repositorios, ramas y CI

- **PR #237 (`chore/hygiene-memory-spiral-20261220`):** **`6 / 6` checks de CI en PASS** (`cpu-base`, `navigation-only`, `pytest research` ×2, `pytest resto` ×2). Listo para merge.
- **Fase 2 (`feat/spiral-phase2-macro-intraday-20261220`):** commit **`39711d2ba`** pusheado a `origin` ([E:\EdgeLab-wt-spiral-phase2-20261220](EdgeLab-wt-spiral-phase2-20261220)).
  - Incluye cierre formal de `ID17` (`NO_REPETIR`), cierre formal de `macro_intradia_limpia7p_20261220` (`PISTA_VIVA`), registro K28 en `config/simuladores_baseline.json` (`12 passed in 6.94s`), e índices regenerados (`2.609` documentos, `47` módulos, `0` problemas).
- **`E:\EdgeLab-rev1206`:** limpio (`git status --short` vacío).
- **Visor `YM` M1 LuxImb:** activo en `http://127.0.0.1:8092/`.

---

## 4. Qué queda con señal real vs qué cerrar ahora

- **Cerrar / descartar:** `ID17` cripto (`NO_REPETIR`), `U1-CRUZADO-TRASLADO USA30 → YM` (`11/11` años negativos en `MYM`), bandas `OG/VI` en `YM` (`0/6` netas y `RTH_OPEN USA30_h80` dominada `92 %` por `2024`), patas `RTY` con stop `\$150` (`−\$723,89` en `REP`).
- **Con señal que vale la pena profundizar / llevar a datos no vistos:**
  1. **`F4_FOMC_NQ__GLOBEX` (`+0,470 R` `DESC` → `+0,297 R` `REP`, `2× = +\$40,93/op`)**, `F4_FOMC_YM__RTH_OPEN` (`+0,035 → +0,100 R`), y `F1_IBS10_YM__RTH_CLOSE` (`+0,001 → +0,126 R`).
  2. **`NQ → RTY` (`relevo_intra`)** — el único par de microestructura que despejó `2× costos` en el pre-gate `0 α`, pendiente de ticks históricos de `RTY`/`NQ` (`< 2026-10-01`) o medición causal sobre M1/ticks ya disponibles.
  3. **Merge de PR #237** a `foundation/f0b-compatibility-probe` (6/6 verde).
