# Exploración: `gestion_dinamica_sl_tp_desc_20261231`

Estado: `EXPLORACION` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Archivos: [IDEAS.md](IDEAS.md) · [RESULTADOS.json](RESULTADOS.json) · [RESULTADOS_COHORTE2.json](RESULTADOS_COHORTE2.json) · [EXP_C_TICK_PARITY.json](EXP_C_TICK_PARITY.json) · [ESTRES_PROP_B2.json](ESTRES_PROP_B2.json) · [colab_gestion_dinamica_sl_tp_desc.py](colab_gestion_dinamica_sl_tp_desc.py) · [colab_gestion_dinamica_ampliado_desc.py](colab_gestion_dinamica_ampliado_desc.py) · [colab_exp_c_ticks_only.py](colab_exp_c_ticks_only.py) · [correr_estres_prop_local.py](correr_estres_prop_local.py).

---

## Veredicto ejecutivo (187.001 operaciones `DESC`, `99` series, `M1` + Ticks CME)

**NO se confirma la hipótesis de que modificar dinámicamente `TP ↔ SL` (por penetración de precio, tiempo o volumen horizontal) cree ventaja nueva ni rescate estrategias positivas en bruto pero negativas en neto.** La evidencia de altísima potencia (`MDE 80 % = 0,00518 R` en Cohorte 1, `187.001` trades totales) revela una **única ley estructural**:

$$\mathbb{E}[\Delta R] \approx \operatorname{sign}(\text{drift}_{\text{residual}}) \times (-\Delta \text{Exposición})$$

- **En estrategias con ventaja neta real (`Cohorte 1`, `25` oficiales + `Cohorte 2 NET_POS`, `14` series):** **`0/24` sobrevivientes positivos** sobre `max_null` (`10.000` perms por día). Acercar `SL` o `TP` recorta exposición a drift positivo → **`ΔR < 0`** en **`23/24` reglas** de Cohorte 1. La **única** regla con `ΔR > 0` fue el control de signo opuesto `P_SL2TP_WIDEN_05` (*alejar* el `TP` al penetrar `SL`: `+0,00321 R`, `t = +2,27`, `19/25` estrategias, `17/21` años, debajo de `q95 = 2,779`). La **única** que cruzó `max_null` fue **negativa**: `V_SHARE_DUAL` (`-0,0216 R`, `t = -2,98` en Cohorte 1; `-0,0355 R`, `t = -3,65` en `Cohorte 2 NET_POS`).
- **En estrategias positivas en bruto pero negativas en neto (`Cohorte 2 BRUTO_POS_NETO_NEG`, `44` series en `TP=2R`, `37` en salida nativa):** **`0/24` sobrevivientes positivos sobre `q95 = 2,913`** y tasa de rescate casi nula (**`1–2 / 44` en `TP=2R` y `0–2 / 37` en nativa, con `0` series rescatadas a `t_cl > 1,65`**). La fricción (`-0,12` a `-0,17 R`) es **`10×` mayor** que cualquier ahorro de exposición (`+0,004` a `+0,016 R`).
- **En estrategias perdedoras o de drift nulo (`BRUTO_NEG` `16` series, `FUNDEDSYNC_15`, `ORB_5M_4` con horizonte fijo `15:55 NY`):** ajustar el `SL` por tiempo o avance (`T_SL_TIGHT_05`, `P_TP2SL_TIGHT_LIN_05`) sí mejora `ΔR` de forma significativa (`+0,005` a `+0,016 R`, `t = +3,3` a `+5,9`, `4/4` índices en `ORB_5M_4`) — **únicamente porque reduce el tiempo expuesto a drift negativo / friccional** (y rescata **`0/3`** en `ORB_5M_4`).
- **Auditoría exacta en ticks CME (`Exp C`, `382` trades `NQ/YM/ES`, `100 %` `tick_type=trade`):** la aproximación analítica `M1` de volumen horizontal es **excelente** en proporción normalizada (**`sh_adv`/`sh_fav`: Spearman `0,9872`, Pearson `0,9918`, error mediano `0,21 pp`**) y en escala bruta (Spearman `0,92–0,95`). En los ticks reales, las reglas dinámicas de `SL/TP` y volumen dan **`-0,0020` a `-0,0118 R`** respecto de `BASE` (salvo `P_TP2SL_BE_50` `+0,0058 R` en `382` trades, dentro del ruido).
- **Auditoría de fuga `t_max` detectada y corregida en el acto:** en la primera pasada de Cohorte 1, `RATCHET_BE_TGRN40` parecía dar **`+0,0366 R` (`t = +5,94`, `dSh = +0,767`)** en `MOMENTUM_RUPTURA`. Al auditar la fórmula se confirmó que `t_max = i_fin - i_ent + 1` usaba `sale_ny` real (que en `RUPTURA_PREVIA`, `55,3 %` stops, termina en minutos en vez de `15:55 NY`), filtrando ex-post los trades detenidos por stop. Al re-medir **con reloj programado fijo** (`15:55`/`16:30`/`08:20`/`16:35`/`09:25`), `RATCHET_BE_TGRN40` colapsó a **`-0,0012 R` (`t = -0,21`, `dSh = +0,055`)** y `RESCUE_TP0_TRED40` pasó a **`-0,0117 R` (`t = -2,57`)**. Las reglas de **Precio** y **Volumen Horizontal** nunca usaron `t_max` y fueron **`100 %` causales** desde el inicio.

---

## 1. Marco de medición, potencia y controles anti-sesgo

1. **Pareamiento exacto + clustering por día:** cada regla se mide como $\Delta_i = R_{\text{mod}, i} - R_{\text{base}, i}$ sobre la misma operación `i`, con error estándar agrupado por fecha `sesion` (`t_cl`), `max_null` (`10.000` permutaciones `sign-flip` simultáneas sobre las `24` reglas), *block-bootstrap* (`2.000` reps por día) para `ΔSharpe`, **LOSO** y **LOYO**.
2. **Potencia (`MDE 80 %`, `α = 0,05`):** **`0,00518 R`** en el pool de Cohorte 1 (`15.505` trades, `2.482` días) — detecta efectos tan chicos como medio centésimo de `R`.
3. **`Sanity 0A` — Prueba Martingala (nulo exacto de Doob, `5.000` trayectorias × `120` velas × `8` sub-pasos sin drift):** **`PASS = True`** (`base_mean = -0,00077 R`, peor `|ΔR| = 0,01320 R`, peor `|t| = 2,619 < 3,0`). Confirma ausencia de sesgo intrabarra o lookahead en el motor `@njit`.
4. **`Sanity 0B` — Reconstrucción `M1` de línea base nativa:** **`15.505 / 15.506` (`100,0 %`)** operaciones emparejadas en `13` mercados futures CME; en las `8` estrategias con stop nativo (`6.405` ops): **`corr = 0,9987`, sesgo `-0,0007 R`, `MAE = 0,0195 R`**. En las estrategias sin stop nativo: `corr_nostop = 0,9990–0,9999`.

---

## 2. Etapa 0 — Auditoría *model-free* de drift residual (`SL=1R, TP=2R`)

| Arquetipo | Banda `MAE` | `n` | `P(win) emp − P_RW` | `E[R_final − R_actual]` | Lectura |
|---|---|---:|---:|---:|---|
| **`ALL`** | `[0,00–0,25)` | `15.311` | `+22,11 pp` | `+0,0967 R` | Edge fuerte al inicio |
| `ALL` | `[0,50–0,75)` | `6.126` | `+4,17 pp` | `+0,0681 R` | Aún positivo en promedio |
| `ALL` | `[0,75–1,00)` | `3.671` | `+1,72 pp` | `+0,0420 R` | No se invierte a negativo |
| **`MOMENTUM_RUPTURA`** | `[0,00–0,25)` | `2.674` | `+17,82 pp` | `+0,1421 R` | Momentum real al arranque |
| **`MOMENTUM_RUPTURA`** | `[0,75–1,00)` | `604` | **`-1,12 pp`** | **`-0,0007 R`** | **Se apaga el drift cerca del stop** |
| **`REVERSION_MIEDO`** | `[0,00–0,25)` | `12.637` | `+23,02 pp` | `+0,0870 R` | Edge de reversión |
| **`REVERSION_MIEDO`** | `[0,75–1,00)` | `3.067` | **`+2,28 pp`** | **`+0,0504 R`** | **Sigue positivo: recortar TP regala rebote** |

---

## 3. Cohorte 1 — `25` estrategias oficiales (`15.505` trades `DESC`)

### 3.1 `Exp A` (`SL=1R, TP=2R`, `q95_max_null = 2,779`, `q99 = 3,257`)
- Base: `R_bruto = +0,09821`, `R_neto = +0,06005`, `WR = 53,14 %`, `q05 = -1,0465`.
- **`0/24` sobrevivientes positivos**; `1` negativo (`V_SHARE_DUAL`). Sensibilidad `TP=1R` (`q95 = 2,847`): **`0/24` sobrevivientes positivos**.
- *Nota sobre filas `T_*`:* en el JSON original de Cohorte 1 las filas de Tiempo (`T_*`) tienen sesgo ex-post en estrategias con stop nativo; sus valores corregidos con reloj programado fijo figuran en la §3.3.

| Regla (`Precio` y `Vol. Horiz.` 100 % causales) | Familia | `ΔR` | `t_cl` | `ΔSharpe` (`IC95`) | Amplitud | `LOSO min` | `M` / `R` (`ΔR`) | `> q95` |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **`P_SL2TP_WIDEN_05` (control opuesto)** | `PRECIO` | **`+0,00321`** | `+2,27` | `+0,018 [-0,029; +0,060]` | `19/25` | `+0,0024` | `+0,0070 / +0,0024` | No |
| `P_TP2SL_TIGHT_LIN_05` | `PRECIO` | `-0,00069` | `-0,53` | `+0,003 [-0,056; +0,060]` | `16/25` | `-0,0015` | `+0,0040 / -0,0017` | No |
| `P_TP2SL_BE_70` | `PRECIO` | `-0,00079` | `-0,89` | `-0,006 [-0,040; +0,024]` | `4/25` | `-0,0009` | `+0,0011 / -0,0012` | No |
| `V_ADV_TP_SHRINK_NORM` | `VOL_HORIZ` | `-0,00129` | `-0,51` | `+0,052 [-0,039; +0,167]` | `9/25` | `-0,0018` | `-0,0031 / -0,0009` | No |
| `P_TP2SL_BE_50` | `PRECIO` | `-0,00205` | `-1,02` | `-0,007 [-0,086; +0,074]` | `8/25` | `-0,0027` | `+0,0004 / -0,0026` | No |
| `P_SL2TP_SHRINK_LIN_05` | `PRECIO` | `-0,00264` | `-1,43` | `+0,010 [-0,045; +0,059]` | `4/25` | `-0,0031` | `-0,0033 / -0,0025` | No |
| `P_TP2SL_TRAIL_LOCK50` | `PRECIO` | `-0,00274` | `-2,14` | `-0,036 [-0,084; +0,012]` | `5/25` | `-0,0031` | `-0,0053 / -0,0022` | No |
| `V_ADV_TP_BE_50` | `VOL_HORIZ` | `-0,00354` | `-0,78` | `+0,093 [-0,099; +0,294]` | `7/25` | `-0,0048` | `-0,0086 / -0,0024` | No |
| `P_SL2TP_BE_70` | `PRECIO` | `-0,00398` | `-1,33` | `+0,010 [-0,096; +0,112]` | `7/25` | `-0,0045` | `-0,0034 / -0,0041` | No |
| `P_DUAL_SHRINK05_TIGHT05` | `PRECIO` | `-0,00426` | `-1,93` | `-0,010 [-0,088; +0,062]` | `10/25` | `-0,0046` | `-0,0014 / -0,0049` | No |
| `V_DUAL_NORM` | `VOL_HORIZ` | `-0,00556` | `-1,30` | `+0,033 [-0,131; +0,210]` | `8/25` | `-0,0067` | `-0,0035 / -0,0060` | No |
| `P_SL2TP_BE_50` | `PRECIO` | `-0,00854` | `-1,64` | `+0,025 [-0,160; +0,221]` | `6/25` | `-0,0097` | `-0,0112 / -0,0079` | No |
| `V_UNWEIGHTED_ADV_TP` | `VOL_HORIZ` | `-0,00923` | `-1,64` | `+0,017 [-0,172; +0,221]` | `6/25` | `-0,0113` | `-0,0231 / -0,0061` | No |
| `P_DUAL_BE50_BE50` | `PRECIO` | `-0,00996` | `-1,78` | `+0,019 [-0,186; +0,220]` | `6/25` | `-0,0109` | `-0,0148 / -0,0089` | No |
| **`V_SHARE_DUAL`** | `VOL_HORIZ` | **`-0,02159`** | **`-2,98`** | `-0,194 [-0,470; +0,079]` | `5/25` | `-0,0232` | `-0,0190 / -0,0222` | **Sí (neg.)** |

### 3.2 `Exp B` — Overlay sobre salida nativa + `--estres-vivo` en `PROP_B2_LIMPIA`
- `ALL_25` (`base_r_neto = +0,07177`, `q05 = -1,0467`): **todas las reglas causales de Precio y Volumen bajan `ΔR`** (`-0,0017` a `-0,0142 R`). Los rescates `TP=0/0,5R` suben levemente `dSharpe` (`RESCUE_TP05_MAE50`: `+0,161 [0,000; +0,332]` con `ΔR = -0,0030 R`), pero en prop **empeoran el `neto12`**:
  - `AXI_SELECT_ACCEL_100K` (`2.993` días `DESC`, `1R = 0,5 %`): `BASE` **`+\$2.307` (`P12 61 %`, `Sh +1,367`)** vs `RESCUE_TP0_MAE50 +\$1.827` (`54 %`), `RESCUE_TP0_MAE70 +\$2.103` (`58 %`), `RESCUE_TP0_HV50 +\$2.109` (`58 %`), `RATCHET_BE_MFE100 +\$1.982` (`57 %`), `RATCHET_BE_HVF50 +\$1.685` (`53 %`).
  - `FTMO_DOS_PASOS`: `BASE +\$44` (`13 %`) vs todas las reglas causales de Precio/Volumen **`-\$76` a `-\$307` (`7–11 %`)**.
  - *(Nota: las filas `ov_RESCUE_TP0_TRED40`, `ov_RATCHET_BE_TGRN40` y `tp2_T_DUAL_ASYM` en [ESTRES_PROP_B2.json](ESTRES_PROP_B2.json) están **invalidas por el bug de `t_max`**, corregido en §3.3.)*

### 3.3 Re-chequeo de reglas de Tiempo con **horizonte programado fijo (CERO fuga `t_max`)**
Al sustituir `sale_ny` real por la hora programada fija (`15:55`/`16:30`/`08:20`/`13:55`/`16:35`/`11:00`/`09:25`) en las `13` estrategias con stop/salida temprana (`7.821` trades):

| Grupo (`n`) | Regla de Tiempo | `ΔR` | `t_cl` | `ΔSharpe` (`IC95`) |
|---|---|---:|---:|---:|
| **`ALL_13_SCHED`** (`7.821`) | `T_TP_DECAY_05` | `-0,00674` | `-2,51` | `-0,082 [-0,188; +0,021]` |
| `ALL_13_SCHED` (`7.821`) | `T_SL_TIGHT_05` | `-0,01188` | `-3,02` | `-0,245 [-0,462; -0,050]` |
| `ALL_13_SCHED` (`7.821`) | `T_RED_TP_SHRINK` | `-0,00447` | `-2,60` | `-0,071 [-0,138; -0,010]` |
| `ALL_13_SCHED` (`7.821`) | `T_GREEN_SL_TIGHT` | `-0,00546` | `-1,63` | `-0,085 [-0,259; +0,082]` |
| `ALL_13_SCHED` (`7.821`) | `T_DUAL_ASYM` | `-0,00975` | `-2,61` | `-0,158 [-0,360; +0,016]` |
| `ALL_13_SCHED` (`7.821`) | `T_STOP_EARLY_50` | `-0,02849` | `-3,62` | `-0,465 [-0,854; -0,073]` |
| `ALL_13_SCHED` (`7.821`) | `RESCUE_TP0_TRED40` | `-0,00719` | `-1,49` | `-0,030 [-0,234; +0,178]` |
| `ALL_13_SCHED` (`7.821`) | `RATCHET_BE_TGRN40` | `-0,01666` | `-2,81` | `-0,218 [-0,480; +0,044]` |
| `MOMENTUM_RUPTURA` (`2.843`) | `RESCUE_TP0_TRED40` *(era `+0,0166, t=+3,07`)* | **`-0,01166`** | **`-2,57`** | `-0,139 [-0,275; -0,004]` |
| `MOMENTUM_RUPTURA` (`2.843`) | `RATCHET_BE_TGRN40` *(era `+0,0366, t=+5,94`)* | **`-0,00117`** | **`-0,21`** | `+0,055 [-0,119; +0,227]` |
| `PROP_B2_LIMPIA` (`1.800`) | `RATCHET_BE_TGRN40` | `+0,00790` | `+1,16` | `+0,140 [-0,016; +0,306]` |

---

## 4. `Exp C` — Auditoría exacta `M1` analítico vs Ticks CME (`382` trades, `2025–2026`)

Fuente: `nicolasbuttaro/edgelab-ticks-nt8-canonical` (`MES/MNQ/MYM` con `price_ticks * tick_size`, `100 %` `tick_type = "trade"`, lectura *row-group streaming* `< 100 MB` RAM): `NQ = 183`, `YM = 100`, `ES = 99`.

- **Paridad de volumen horizontal:**
  - Proporción normalizada **`sh_adv` / `sh_fav`**: **Spearman `0,9872`, Pearson `0,9918`, error absoluto mediano `0,0021` (`0,21 pp`)**.
  - Volumen ponderado y bruto (`w_adv`, `w_fav`, `v_adv`, `v_fav`): **Spearman `0,9219–0,9469`** (escala micro/mini `0,64–0,70`).
- **Paridad de `R` y `ΔR`:**

| Regla | `R_tick` medio | `R_M1` medio | `ΔR_tick` | `ΔR_M1` | `|ΔR_tk − ΔR_m1|` | `corr(R_tk, R_m1)` |
|---|---:|---:|---:|---:|---:|---:|
| `BASE` | `+0,1236` | `+0,1007` | `0,0000` | `0,0000` | `0,0000` | **`0,9858`** |
| `P_SL2TP_BE_50` | `+0,1125` | `+0,0944` | `-0,0111` | `-0,0063` | `0,0230` | **`0,9880`** |
| `P_TP2SL_BE_50` | `+0,1294` | `+0,1092` | `+0,0058` | `+0,0085` | `0,0042` | **`0,9869`** |
| `P_DUAL_SHRINK05_TIGHT05` | `+0,1201` | `+0,1049` | `-0,0035` | `+0,0041` | `0,0149` | **`0,9877`** |
| `V_ADV_TP_SHRINK_NORM` | `+0,1216` | `+0,1075` | `-0,0020` | `+0,0068` | `0,0442` | **`0,9572`** |
| `V_DUAL_NORM` | `+0,1118` | `+0,1032` | `-0,0118` | `+0,0025` | `0,0824` | **`0,9271`** |

---

## 5. Cohorte 2 — Universo ampliado (`171.496` trades, `74` series, incluye `BRUTO+ / NETO-`)

Fuentes (`99,98 %` match en `M1`): `FUNDEDSYNC_15` (`154.260`, `15:55 NY` fijo), `ORB_5M_4` (`10.266`, `15:55 NY` fijo), `ATH_PLANTILLAS_9` (`6.382` — *nota: en `ATH_PLANTILLAS_9` las reglas `T_*` comparten la salvedad de `salida` realizada*), `DOCS_2_EXTRA` (`YEN_PAGO` + `METALES_03`, `588`, reloj fijo).

| Estrato / Fuente (`n` / series) | `Base bruto/neto` (`eqw`) | `max_null` `pos` | Mejor regla `TP=2R` (`ΔR` / `eqw` / `t_cl`) | Rescatadas a `neto > 0` (`t > 1,65`) |
|---|---|---|---:|---:|
| **`NET_POS`** (`8.001` / `14`) | `+0,1556 / +0,0891` | **`[]`** (`neg: V_SHARE_DUAL -0,0355, t=-3,65`) | `T_DUAL_ASYM` (`+0,0055 / +0,0031 / +1,43`) | — |
| **`BRUTO_POS_NETO_NEG` (`TP=2R`)** (`112.537` / `44`) | `+0,0255 / -0,1211` | **`[]`** (`q95=2,913`) | `T_SL_TIGHT_05` (`+0,0043 / +0,0075 / +2,72`) | **`1–2 / 44` (`0` con `t > 1,65`)** |
| **`BRUTO_POS_NETO_NEG` (`OV nat.`)** (`113.589` / `37`) | `+0,0492 / -0,1239` | `T_SL_TIGHT_05`, `T_GREEN_SL_TIGHT`, `P_TP2SL_TIGHT_LIN_05` | `P_TP2SL_TIGHT_LIN_05` (`+0,0060 / +0,0051 / +4,23`) | **`0–2 / 37`** |
| **`BRUTO_NEG`** (`50.958` / `16`) | negativo | `P_DUAL_SHRINK05_TIGHT05` (`+0,0174, t=+5,85`), `P_TP2SL_TIGHT_LIN_10` | Cortar exposición frena la pérdida | **`0 / 16`** |
| `FUNDEDSYNC_15` (`154.260` / `57`) | `+0,0043 / -0,1711` | `T_GREEN_SL_TIGHT`, `T_SL_TIGHT_05`, `T_DUAL_ASYM`, `P_TP2SL_TIGHT_LIN_05`, `P_DUAL_SHRINK05_TIGHT05` | `P_SL2TP_BE_50` (`+0,0056 / +0,0128 / +1,89`) | **`1 / 51`** |
| `ORB_5M_4` (`10.266` / `4`, fijo `15:55`) | `+0,0286 / -0,1489` | **`P_TP2SL_TIGHT_LIN_05` (`+0,0161, t=+3,34`)**, `T_SL_TIGHT_05` (`+0,0102, t=+4,25`), `T_GREEN_SL_TIGHT` | `P_TP2SL_TIGHT_LIN_05` (`4/4` índices) | **`0 / 3`** |
| `DOCS_2_EXTRA` (`588` / `4`) | `+0,1386 / +0,0927` | **`[]`** | `T_SL_TIGHT_05` (`+0,0055 / +0,0067 / +1,31`) | — |

---

## 6. Conclusión operativa y qué NO repetir

1. **No aplicar** reglas dinámicas `SL ↔ TP` por penetración de precio, tiempo ni volumen horizontal a las estrategias ganadoras de EdgeLab (`PROP_B2_LIMPIA`, `NET_POS`): reducen `R_neto` medio, reducen `neto12` en prop y **la única significativa (`V_SHARE_DUAL`) destruye `-0,022` a `-0,036 R`**.
2. **Tampoco rescatan** estrategias positivas en bruto pero negativas en neto (`BRUTO_POS_NETO_NEG`): el ahorro máximo (`+0,005` a `+0,016 R`) no alcanza para cubrir un déficit friccional de `-0,12` a `-0,17 R` (**`0` rescates estadísticamente significativos en `44` series**). La palanca sigue siendo **diseñar con stop grande frente a la fricción** (`F-STOP-GRANDE-FRENTE-A-FRICCION`), no recortar `SL/TP` a mitad de operación.
3. **Valor metodológico reutilizable:** la aproximación analítica de **volumen horizontal en `M1`** (`_update_hv_bar`) queda validada contra ticks CME reales con **Spearman `0,9872` en `sh_adv`/`sh_fav` (`0,21 pp` MAE)**.
4. No se gasta lectura de `REP` ni `HOLDOUT`.
