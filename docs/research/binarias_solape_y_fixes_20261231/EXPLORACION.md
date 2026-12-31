# Barrido en `DESC` A5 — Fixes institucionales Londres–NY y Barridas de sesión (2018–2026-09)

Estado: EXPLORACION (sólo `DESC` A5 `2018-01-01 .. 2026-09-30`, corte `2026-09-30T22:00:00Z`; cero `REP`, cero `HOLDOUT`).
Pre-registro: [IDEAS.md](IDEAS.md) (commit `c8d274ae8`, antes de correr en Colab).
Corrida Colab CPU: `679,6 s`, `716` filas totales (`EURUSD 1.302 d`, `GBPUSD 1.302 d`, `XAUUSD 1.296 d`, `USDJPY 1.302 d`, `0` días solapados, `0` sesiones activas, `199,88 CU`).

---

## 1. Snapshot empírico de payouts en vivo — Quotex Demo (`2026-12-31 14:30 UTC / 11:30 ARG`)

Capturas enviadas por Nico (pares FX **reales, no-OTC**; *verificar paridad en cuenta real y horario Tokio `00:55 UTC`*):

| Par real (Quotex Demo) | `1+ min` | `5+ min` | Nota operativa |
|---|---:|---:|---|
| **`EUR/JPY`** | `92 %` | **`92 %`** | Máximo observado en solape Londres–NY |
| **`AUD/JPY`** | `92 %` | **`90 %`** | — |
| **`EUR/AUD`** | `87 %` | **`90 %`** | — |
| **`EUR/GBP`** | `86 %` | **`90 %`** | — |
| **`GBP/USD`** | `86 %` | **`90 %`** | Supera ampliamente el `73,9 %` PUT de Deriv en Asia |

- Además Quotex ofrece **`OPERACIÓN PENDIENTE`** nativa en UI (permite fijar entradas por hora en fixes sin bots ni violar ToS).

---

## 2. Veredicto contra la vara pre-registrada (`n >= 40`, `EV_80 > +5 %`, `EV_75 > 0`, `t_ev80 >= 2,2`, `ea/la > 0`, `ev/od > 0`, `lat = 5/60 s`)

**`1` sola celda pasa la vara completa (`716` totales):**
- **`GBPUSD · WMR_1600UK · EOM · SHORT_FIX_1600 · lat = 60 s · h = 1800 s (30 m)`:**
  - `n = 59`, **`WR = 69,5 %`**, `tie = 0,0 %`, **`pBE_refund = 43,9 %`**, **`EV_75 = +21,61 %`**, **`EV_80 = +25,08 %` (`t = +2,31`)**, **`EV_90 = +32,03 %`**, `lin_net = +0,40 bp`, **`skew_lin = -1,13`** *(cola izquierda negativa: caso estructural ideal donde la binaria supera al lineal)*.
  - Estabilidad: `ea/la = +16,47 % / +36,80 %` (`2018–22` / `2023–26`), `ev/od = +4,52 % / +47,86 %` (pares/impares).
  - Con `lat = 5 s` da exactamente el mismo `WR 69,5 %` (`EV_80 +25,08 %`, `t = +2,31`; `ev/od -1,29 / +54,29 %`).
  - Control **`NON_EOM`** (`n = 1.234`, `lat = 60 s`, `h = 1800 s`): **`WR = 47,16 %`**, **`EV_80 = -15,02 %` (`t = -5,87`)**, `EV_90 = -10,31 %` → **`+22,3 pp` de brecha real de `WR`**.

---

## 3. Bloque 1 — Fixes institucionales y cortes (`WMR 16:00 UK`, `ECB 14:15 CET`, `NY Cut 10:00 NY`, `LBMA 10:30 / 15:00 UK`)

### B1a. `WMR_1600UK` — `EOM` vs `NON_EOM` (`lat = 60 s`)

| Símbolo | Grupo | Regla | `h (s)` | `n` | `WR` | `EV_75` | `EV_80` (`t`) | **`EV_90`** | `lin_net` | `skew` | `ea / la` (`EV_80`) | `ev / od` (`EV_80`) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| **`GBPUSD`** | **`EOM`** | **`SHORT_FIX_1600`** | `1800` | `59` | **`69,5 %`** | **`+21,6 %`** | **`+25,1 %` (`+2,31`)** | **`+32,0 %`** | `+0,40 bp` | **`-1,13`** | `+16,5 / +36,8` | `+4,5 / +47,9` |
| **`GBPUSD`** | `EOM` | `FADE_PREFIX_15M` | `900` | `59` | **`67,8 %`** | `+18,6 %` | `+22,0 %` (`+2,00`) | `+28,8 %` | **`+2,85 bp`** | `+1,44` | `+16,5 / +29,6` | `+4,5 / +41,4` |
| `GBPUSD` | `NON_EOM` | `SHORT_FIX_1600` | `1800` | `1.234` | `47,2 %` | `-17,4 %` | `-15,0 %` (`-5,87`) | `-10,3 %` | `-1,07 bp` | — | — | — |
| **`EURUSD`** | `EOM` | `FADE_PREFIX_15M` | `1800` | `60` | **`65,0 %`** | `+13,8 %` | `+17,0 %` (`+1,52`) | **`+23,5 %`** | **`+2,47 bp`** | `+0,32` | `+13,1 / +22,4` | `+6,9 / +28,6` |
| **`EURUSD`** | `EOM` | `FADE_PREFIX_15M` | `300` | `60` | **`65,0 %`** | `+13,8 %` | `+17,0 %` (`+1,52`) | **`+23,5 %`** | `+1,78 bp` | `+0,06` | `+13,1 / +22,4` | `+1,3 / +35,0` |
| **`EURUSD`** | `EOM` | `SHORT_FIX_1600` | `900` | `60` | **`65,0 %`** | `+13,8 %` | `+17,0 %` (`+1,52`) | **`+23,5 %`** | `+0,20 bp` | `-0,80` | `+18,3 / +15,2` | `+12,5 / +22,1` |
| `EURUSD` | `NON_EOM` | `SHORT_FIX_1600` | `900` | `1.232` | `47,8 %` | `-16,0 %` | `-13,6 %` (`-5,32`) | `-8,8 %` | `-0,65 bp` | — | — | — |
| `USDJPY` | `EOM` | `LONG_FIX_1600` | `1800` | `60` | `60,0 %` | `+6,7 %` | `+9,7 %` (`+0,85`) | `+15,7 %` | `+0,48 bp` | `-0,90` | `+0,6 / +22,4` | `+4,4 / +15,7` |
| `XAUUSD` | `NON_EOM` | `LONG_FIX_1600` | `900` | `1.237` | `52,6 %` | `-7,9 %` | `-5,3 %` (`-2,06`) | `0,0 %` | `-1,00 bp` | `-2,16` | `-7,5 / -2,1` | `-4,0 / -6,7` |

- **Hallazgo coherente de familia `WMR_1600UK EOM`:** tanto **`GBPUSD`** como **`EURUSD`** replican el mismo signo positivo (`SHORT_FIX_1600` y `FADE_PREFIX_15M` con `WR 65–69,5 %`, `ea/la` positivos y `ev/od` positivos) contra controles `NON_EOM` de `47–48 %` (`EV_80 -13,6` a `-15,0 %`). `EURUSD` no alcanza `t >= 2,2` sólo por tamaño de muestra (`n = 60`, ~`1` op/mes calendario).

### B1b / B1c / B1d (`ECB_1415CET`, `NYCUT_1000NY`, `LBMA_1030UK / 1500UK`) — **NO pasan la vara**
- **`NYCUT_1000NY` (`EOM`):** mejores filas `USDJPY SHORT_NYCUT lat=60 h=900` (`n=59, WR 64,4%, EV80 +15,9%, t=+1,41`) y `EURUSD FADE_PREFIX_30M lat=60 h=300` (`n=60, WR 63,3%, EV80 +14,0%, t=+1,24`); en `ALL_DAYS` nada destaca.
- **`ECB_1415CET`:** mejor fila `GBPUSD EOM FADE_PREFIX_15M lat=5 h=300` (`n=60, WR 60,0%, EV80 +8,0%, t=+0,70`). Sin señal robusta (`NO_REPETIR` para binarias).
- **`LBMA_1030UK` y `LBMA_1500UK` (`XAUUSD`):** mejores filas `WR 55,9–57,6 %` (`EV80 +0,7 % a +3,7 %`, `t <= +0,32`, `lin_net` negativo). Cerrados (`NO_REPETIR`).

---

## 4. Bloque 3 — Barridas de rango de sesión (`ASIA_SWEEP_LDN` y `LDN_SWEEP_NY`)

| Símbolo | Evento | Regla | `lat` | `h (s)` | `n` | `WR` | `tie` | `EV_80` (`t`) | **`EV_90`** | `lin_net` | `skew` | `ea / la` (`EV_80`) | `ev / od` (`EV_80`) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `EURUSD` | `ASIA_SWEEP_LDN` | `SWEEP_LO_FADE` | `60` | `1800` | `496` | `58,3 %` | `0,6 %` | `+5,5 %` (`+1,38`) | **`+11,3 %`** | `+0,77 bp` | `-0,29` | `+6,0 / +4,7` | `+7,6 / +3,0` |
| `EURUSD` | `ASIA_SWEEP_LDN` | `SWEEP_HI_FADE` | `60` | `1800` | `490` | `51,0 %` | — | `-7,8 %` (`-1,91`) | `-2,7 %` | `-0,38 bp` | — | — | — |
| `EURUSD` | `ASIA_SWEEP_LDN` | `SWEEP_BOTH_FADE` | `60` | `1800` | `986` | `54,7 %` | — | `-1,1 %` (`-0,39`) | `+4,4 %` | `+0,20 bp` | — | — | — |
| `EURUSD` | `ASIA_SWEEP_LDN` | **`SWEEP_CONT` *(ctrl)*** | `60` | `1800` | `986` | **`44,8 %`** | — | **`-18,8 %` (`-6,61`)** | `-14,3 %` | `-0,74 bp` | — | — | — |
| `EURUSD` | `ASIA_SWEEP_LDN` | **`NO_SWEEP_PLACEBO`** | `60` | `1800` | `313` | `50,5 %` | — | `-8,5 %` (`-1,67`) | `-3,5 %` | `+0,22 bp` | — | — | — |
| `USDJPY` | `ASIA_SWEEP_LDN` | `SWEEP_LO_FADE` | `5` | `1800` | `344` | `58,7 %` | `0,0 %` | `+5,7 %` (`+1,19`) | `+11,6 %` | `+0,63 bp` | `+0,21` | `-1,1 / +15,4` | `-0,6 / +12,6` |
| `XAUUSD` | `ASIA_SWEEP_LDN` | `SWEEP_LO_FADE` | `5` | `900` | `378` | `57,9 %` | `0,0 %` | `+4,3 %` (`+0,94`) | `+10,1 %` | `-1,57 bp` | `-1,16` | `-2,5 / +14,4` | `+1,0 / +8,4` |

- **Lectura honesta:** el efecto mecánico **contra la ruptura falsa** existe fuerte en `EURUSD` (`SWEEP_BOTH_FADE 54,7 %` vs **`SWEEP_CONT 44,8 %, t = -6,61`**), pero **no** alcanza potencia ni paga neto suficiente como estrategia simétrica de `Bloque 3` (`EV_80 = -1,1 %` en `BOTH`, y `LO_FADE` queda en `t = +1,38` sin `HI_FADE`, posible sesgo alcista / microestructura post-hoc). **No** se promueve como `PISTA_VIVA` de binarias.

---

## 5. Conclusión operativa para Quotex / Pocket Option / IQ Option / Deriv
1. **Mejor evento real en solape Londres–NY (`16:00 UK` último día hábil del mes):** **`WMR_1600UK EOM` (`SHORT_FIX_1600 30m` y `FADE_PREFIX_15M 15m/30m`)** en **`GBPUSD`** (`WR 69,5 %`, `t = +2,31`, **`EV_90 +32,0 %`**) y **`EURUSD`** (`WR 65,0 %`, `EV_90 +23,5 %`). Con **`OPERACIÓN PENDIENTE`** nativa de Quotex y payout real de `~90 %`, **no requiere bots**.
2. **Descartar para binarias:** `ECB_1415CET`, `LBMA_1030UK / 1500UK`, `NYCUT_1000NY` en `ALL_DAYS` y `SWEEP_CONT` (ruptura de rango asiático pierde fuerte `44,8 %`).
3. **Antes de arriesgar capital real:** verificar en **cuenta real** de Quotex/Pocket Option/IQ Option (Binary, nunca Digital) el payout exacto y que no congelen entradas a las `15:59–16:01 UK` del último día hábil del mes.
