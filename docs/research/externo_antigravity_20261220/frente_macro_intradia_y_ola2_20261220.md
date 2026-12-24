Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Ola 2 — Nuevo Frente `Macro → Intradía Prop` + `ID17` + `relevo_intra` + Espiral Fase 2 (`2026-12-20`)

> [!IMPORTANT]
> **Disciplina estadística y aislamiento:**
> - **0 lecturas de `REP`, `HOLDOUT` ni `TERMINAL >= 2026-10-01`.** Todas las mediciones empíricas son estrictamente `DESC` (`holdout.a5_bloque(fecha) == "DESC"`).
> - **`E:\EdgeLab-rev1206` intacto** y worktrees de Astra intactos. Todo el código de Fase 2 está commiteado en un worktree aislado: [E:/EdgeLab-wt-spiral-phase2-20261220](EdgeLab-wt-spiral-phase2-20261220) (rama `feat/spiral-phase2-macro-intraday-20261220`, commit **`d7856f4a6`**, sobre PR #237).

---

## 1. Nuevo Frente: `Macro → Intradía Prop` (`< 16:40 ET`, flat diario)

Módulo reutilizable y testeado en EdgeLab: [macro_a_intradia.py](macro_a_intradia.py) (`K68: intrasesión`, tests [test_macro_a_intradia.py](test_macro_a_intradia.py) `3/3` en verde).

### A. Qué ventajas macro SÍ sobreviven comprimidas en sub-ventanas intradía (`DESC`, costos canónicos reales `K33`)

| Familia | Activo / Micro | Mejor ventana (hora ET) | Ops (`ops/m`) | Bruto pb | Neto pb (`adv`) | `Sh` mes | `p_placebo` | `MAE_p95` (1x) | Tamiz `DESC` |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **`F1_IBS10_RTY`** | `M2K` | **`RTH_CLOSE` (14:00–15:55)** | 131 (`2.1`) | +14.76 | **+11.63** (`+10.55`) | **0.78** | **0.003** | **\$116** | **PASA** |
| **`F1_IBS10_NQ`** | `MNQ` | `RTH_CLOSE` (14:00–15:55) | 268 (`1.9`) | +18.36 | +12.55 (`+11.09`) | 0.66 | 0.003 | \$321 | borderline época |
| **`F1_IBS10_YM`** | `MYM` | `RTH_CLOSE` (14:00–15:55) | 275 (`1.9`) | +13.75 | +9.43 (`+8.28`) | 0.65 | 0.003 | \$137 | borderline época |
| **`F1_IBS20_NQ`** | `MNQ` | **`RTH_FULL` (09:30–15:55)** | 540 (`3.8`) | +16.63 | **+10.99** (`+9.57`) | **0.59** | **0.003** | \$609 | **PASA** |
| **`F1_IBS10_ES`** | `MES` | **`RTH_FULL` (09:30–15:55)** | 283 (`2.0`) | +15.98 | **+10.19** (`+7.68`) | **0.51** | **0.005** | \$361 | **PASA** |
| **`F6_VIX_STRESS_RTY`** | `M2K` | **`LONDON` (03:00–08:20)** | 198 (`3.1`) | +7.86 | **+4.55** (`+3.40`) | **0.40** | **0.037** | **\$158** | **PASA** |
| **`F3_TOM_RTY`** | `M2K` | **`RTH_FULL` (09:30–15:55)** | 279 (`4.4`) | +8.55 | **+5.42** (`+4.33`) | **0.37** | **0.013** | \$248 | **PASA** |
| **`F4_PRE_FOMC_RTY`** | `M2K` | **`GLOBEX_NIGHT` (18:05–03:00)** | 41 (`0.7`) | +26.05 | **+22.90** (`+21.81`) | **0.99** | **0.010** | **\$58** | **PASA** *(baja frec.)* |
| **`F4_PRE_FOMC_NQ`** | `MNQ` | `GLOBEX_NIGHT` (18:05–03:00) | 95 (`0.7`) | +16.40 | +10.88 (`+9.48`) | 0.54 | 0.007 | \$132 | **PASA** *(baja frec.)* |
| **`F4_PRE_FOMC_YM`** | `MYM` | `RTH_OPEN` (09:30–12:00) | 95 (`0.7`) | +12.64 | +8.32 (`+7.16`) | 0.56 | 0.013 | \$127 | **PASA** *(baja frec.)* |
| **`F4_PRE_FOMC_ES`** | `MES` | `GLOBEX_NIGHT` (18:05–03:00) | 95 (`0.7`) | +13.26 | +7.31 (`+4.74`) | 0.40 | 0.010 | \$85 | **PASA** *(baja frec.)* |
| **`F4_PRE_FOMC_ZN`** | `ZN` | `BOND_NY` (08:20–15:00) | 95 (`0.7`) | +10.27 | +6.18 (`+3.60`) | 0.30 | 0.003 | \$992 | **PASA** *(baja frec.)* |
| **`F4_PRE_FOMC_GC`** | `MGC` | `RTH_FULL` (09:30–15:55) | 84 (`0.7`) | +17.20 | +12.45 (`+11.08`) | 0.28 | 0.013 | \$296 | **PASA** *(baja frec.)* |

**Qué NO sobrevive intradía (cerrar este camino para props):**
- **`F5_TEMPQ` (Temporada trimestral):** **`0 / 8`** en Dukascopy CFD (`DEUIDXEUR`, `FRAIDXEUR`, `JPNIDXJPY`, `AUSIDXAUD`, spread real bid/ask) y **`0 / 5`** en futuros (`ES/NQ/YM/RTY/NKD`). Su ventaja es genuinamente multi-día/overnight.
- **`F2_TESOROS_FM` (`ZN`/`ZB`):** neto adverso negativo (`-1.95 pb` / `-4.22 pb`).
- **`F7_DONCH20_GC` (`MGC`):** neto adverso negativo (`-0.23 pb`).

### B. Evaluación realista en **LucidFlex 50K / 150K** (con control estricto de MAE intradía)

| Canasta (`DESC`, sin stop) | `Sh` anual | `MAE_p95` / `MAE_max` | `LUCID_FLEX_50K` (completa → **50 %**) | `qMAE` (50K) | Control `0 %` neto |
|---|---:|---|---|---|---|
| **5 patas solapadas** (`IBS10_ES`, `IBS10_RTY`, `IBS20_NQ`, `TOM_RTY`, `VIX_RTY`) | `0.851` | \$720 / **\$2,814** | `pasa 31.2 % → 20.8 %`, `cobro 18.6 % → 10.1 %`, `neto +$210 → +$27` | **97.2 %** | `-$60` |
| **3 patas disjuntas `M2K` `1x`** (`FOMC_GLOBEX` → `VIX_LONDON` → `IBS10_RTH_CLOSE`) | **`0.831`** | **\$77 / \$500** | `pasa 0.1 % → 0.0 %` (demasiado lento) | **0.0 %** | `-$135` |
| **3 patas disjuntas `M2K` `4x`** | **`0.831`** | \$307 / \$2,000 | `pasa 37.1 % → 24.4 %`, `cobro 15.4 % → 8.7 %`, `neto +$40 → -$43` | 48.8 % | `-$87` |
| **3 patas disjuntas `M2K` `5x`** | **`0.831`** | \$383 / \$2,499 | **`pasa 42.8 % → 30.0 %`, `cobro 22.6 % → 13.5 %`, `neto +$189 → +$49`** | 64.1 % | `-$41` |

> [!TIP]
> **Lectura clave para mantener vivo intradía en props:**
> Comprimir las señales macro a **ventanas cortas y disjuntas en el reloj** reduce el `MAE_p95` en **> 10×** (de `\$1,626` del IBS completo a `\$58–\$158` en `1x M2K`), preservando el `Sharpe ~ 0.83`. El siguiente salto natural de este frente es añadir **(1) stop/tope diario fijo por operación** para bajar `qMAE` desde `64 %` a `< 15 %`, y **(2) las patas ortogonales `MNQ`/`MYM`/`MES` en `GLOBEX_NIGHT` y `RTH_CLOSE`** antes de reservar `REP`.

---

## 2. Prioridad 1 — `ID17` (Cripto XS: Capacidad, Costos, MDD Real y Potencia `REP`)

Señal: `ID17 = log(qvol_7d / qvol_30d) * sign(ret_7d)`, rebalanceo semanal, dollar-neutral, Binance limpio PIT (`219` pares, funding real + deriva).

| Corte (`10 bps` RT, `DESC`) | Pares med. | `Sh_d` | `p_mes` | Sub-épocas `Sh_d` (`20–21 / 22–23 / 24–26`) | `corr` / `cola 10 %` vs `CRIPTO_COMBO` | `ΔSh` (`70/30` / `50/50`) | Potencia `REP` (`18m`) |
|---|---:|---:|---:|---|---|---|---:|
| `todos_0M` | 33 | **1.39** | 0.0050 | `1.19 / 1.26 / 1.58` | `+0.145 / +0.127` | `+0.306 / +0.228` | **55 %** |
| `vol_20M` (`>= $20M/d`) | 32 | **1.38** | 0.0060 | `1.26 / 1.23 / 1.55` | `+0.138 / +0.116` | `+0.310 / +0.229` | **54 %** |
| **`vol_50M` (`>= $50M/d`)** | 32 | **1.45** | **0.0040** | **`1.21 / 1.48 / 1.61`** | **`+0.157 / +0.118`** | **`+0.329 / +0.238`** | **54 %** |
| `top_30` | 30 | 1.16 | 0.0050 | `1.28 / 1.45 / 0.97` | `+0.172 / +0.142` | `+0.184 / +0.052` | 48 % |

- **MDD real de equity (`10 bps`):** `todos_0M` **`-23.50 %`** (`ret_acum +305.1 %`) · `vol_50M` **`-29.12 %`** (`ret_acum +394.0 %`).
- **Sensibilidad a costos (`todos_0M`):** `0 bps Sh_d=1.49` · `10 bps Sh_d=1.39` · `20 bps Sh_d=1.28` · **`30 bps Sh_d=1.17` (`IC90=[0.45, 1.56], p=0.0120`)**.
- **Veredicto:** **no se deteriora (se acelera en `2024–2026`), resiste `>= $50M/día` y `30 bps` RT, suma `+0.33` de Sharpe a `CRIPTO_COMBO` y alcanza `54–55 %` de potencia en `REP`. Lista para formalizar con `edgelab bloquear --shard` + `LibroLord.reservar()` y confirmar en `REP`.**

---

## 3. Prioridad 2 — Pre-Gate `0 α` de `relevo_intra` (Pares Densos + Inventario de Ticks)

Evaluado estrictamente sin PnL ni optimización de umbrales (`ventana` exacta de `relevo_intra.py`, `DESC`, RTH `09:30–15:55 ET`, `costos_canonicos.json` actualizado 2026-12-17):

| Par (contrato op.) | `ev/ses` | `2 × costo` | `\|mov 5m\|_med` | `ratio` (`\|mov5m\| / 2c`) | `% > 2c` (`2m / 5m / 10m`) | Lectura |
|---|---:|---:|---:|---:|---|---|
| **`NQ → RTY` (`M2K`)** | **1.03** | `1.1522` | **`1.45`** | **`1.258`** | `44.9 % /` **`58.4 %`** `/ 68.0 %` | **ÚNICO VIABLE EN 5m** |
| `NQ → YM` (`MYM`) | 0.78 | `14.98` | `10.0` | `0.668` | `23.6 % / 35.9 % / 48.7 %` | Marginal (solo 10m+) |
| `GC → SI` (`SIL`) | 0.97 | `0.04332` | `0.015` | `0.346` | `8.8 % / 17.2 % / 25.8 %` | No paga 2× costo |
| `ZN → ZB` (`ZB`) | 1.85 | `0.19302` | `0.03125` | `0.162` | `0.2 % / 1.2 % / 4.3 %` | Descartar (costo mata) |
| `ES → NQ` (`MNQ`, ctrl) | 0.16 | `3.955` | `1.75` | `0.442` | `18.9 % / 28.3 % / 36.7 %` | Baja densidad y ratio |

**Cobertura real en `E:\DatosNT8\tick_history`:**
- Ya disponibles: `6B` (573), `6E` (565), `6J` (574), `MYM` (365), `ZB` (134), `NQ` (116 — solo `09-26/12-26`), `ES` (111), `MGC` (1).
- **Faltan para ejecutar `NQ → RTY/M2K` en ticks/L1 real:** descargar ticks `< 2026-10-01` de **`RTY` o `M2K`** (en `spread_no_equity` solo hay 14 archivos de `M2K_09-26`) y más meses de **`NQ`** (y `YM/MYM` si se suma como secundario).

---

## 4. Prioridad 3 — Espiral Fase 2 + Estado PR #237

1. **Commit `d7856f4a6` (`feat/spiral-phase2-macro-intraday-20261220`, worktree aislado):**
   - [fdr_lord.py](fdr_lord.py): `LordFDRAdapter` envuelve `LibroLord` con la misma interfaz que `AlphaInvesting`, conectado opcionalmente en [daemon.py](daemon.py) (`alpha_mode="lord"`, 100 % retrocompatible).
   - [selector.py](selector.py): `cargar_priors_factores()` y parámetro `family_priors` retroalimentan el ranking Thompson desde `FACTORES.jsonl`.
   - [macro_a_intradia.py](macro_a_intradia.py) registrado en [config/modules.json](modules.json) (`45 modulos, 0 problemas`).
   - Tests: `55 passed` + `3 passed` en `test_macro_a_intradia.py` tras ajustar el `pnl` diario del fixture sintético a `$300 >= min_dia_usd` de 150K (**`56/56` en verde**).
2. **Triaje de los `31` preregistros abiertos** ([triaje_31_preregistros.json](triaje_31_preregistros.json)):
   - **`23`** `YA_MEDIDO_FALTA_RESULTADO_MD` (ya tienen JSON o mención en `FACTORES.jsonl`; solo falta cierre documental).
   - **`4`** `FORWARD_VIVO` (`forward_eproceso_20261211`, `forward_reversion_indices_20261211`, `regimen_forward_20261119`, `versiones_20261118`).
   - **`4`** `PENDIENTE_CERRAR_O_DESCARTAR` (`asia_bos_20261029`, `canasta_12_20261030`, `paquete_20261031`, `u1_zonas_20261025`).
3. **CI de PR #237:** `Navigation contracts` **`pass` (`48 s`)** · `CPU base and installed wheel` **`pass` (`2 m 32 s`, antes ~34 min)** · suite `CI` (`pytest research` + `pytest resto`) todavía en ejecución en GitHub al cierre de este reporte.

---

## 5. Artefactos y Trazabilidad (`scratch/`)
- [atlas_macro_a_intradia_desc.py](atlas_macro_a_intradia_desc.py) → [atlas_macro_a_intradia_desc.json](atlas_macro_a_intradia_desc.json)
- [auditoria_id17_capacidad_y_potencia_desc.py](auditoria_id17_capacidad_y_potencia_desc.py) → [auditoria_id17_capacidad_y_potencia_desc.json](auditoria_id17_capacidad_y_potencia_desc.json)
- [pregate_relevo_intra_pares_densos_desc.py](pregate_relevo_intra_pares_densos_desc.py) → [pregate_relevo_intra_pares_densos_desc.json](pregate_relevo_intra_pares_densos_desc.json)
- [triaje_31_preregistros.py](triaje_31_preregistros.py) → [triaje_31_preregistros.json](triaje_31_preregistros.json)
