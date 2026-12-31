# Profundización `DESC` A5 — Auditoría de las 2 `PISTA_VIVA` de FX (`2026-12-31`)

Pre-registro: [IDEAS.md](IDEAS.md) (commit `464119e9b`, antes de correr en Colab).
Resultados crudos: [RESULTADOS.json](RESULTADOS.json) (`348,672 B`, `1002.7 s` en Colab CPU, `0` sesiones activas, `199.85 CU`).
Ámbito estricto: **SÓLO `DESC` A5 (`< 2026-09-30T22:00:00Z`)**. **CERO `REP`, CERO `HOLDOUT`.**

---

## 1. Bloque A — `A1_DN_EURJPY_GBPJPY_L20_H10` (`2016–2026-09` M1 `DESC`)

### 1a. Sensibilidad a swap/carry asimétrico K33 (con triple swap de miércoles)
| Escenario swap | `n` | `WR` | `PF` | `gross` | `swap` | **`net` (pb)** | **`t_net`** | **`ex5`** | `ea / la` | `ev / od` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `SWAP_0` (puro precio) | `75` | `74,7 %` | `2,94` | `+20,31` | `0,00` | `+17,91` | `+3,89` | `+13,07` | `+19,9 / +15,2` | `+14,3 / +21,7` |
| `FLAT_05` (original) | `75` | `72,0 %` | `2,50` | `+20,31` | `+2,65` | `+15,26` | `+3,27` | `+10,45` | `+17,3 / +12,4` | `+11,6 / +19,0` |
| **`K33_1X` (triple mié)** | **`75`** | **`72,0 %`** | **`2,38`** | **`+20,31`** | **`+3,39`** | **`+14,52`** | **`+3,09`** | **`+9,72`** | **`+16,6 / +11,5`** | **`+10,9 / +18,3`** |
| **`K33_15X`** | `75` | `72,0 %` | `2,15` | `+20,31` | `+5,09` | `+12,82` | `+2,70` | `+8,04` | `+15,0 / +9,7` | `+9,2 / +16,6` |
| **`K33_2X`** | `75` | `69,3 %` | `1,93` | `+20,31` | `+6,79` | `+11,12` | `+2,32` | `+6,34` | `+13,4 / +7,9` | `+7,4 / +14,9` |
| `STRESS_FLAT_15` (`-1,5/d`) | `75` | `61,3 %` | `1,48` | `+20,31` | `+11,08` | `+6,83` | `+1,39` | `+2,09` | `+9,0 / +3,8` | `+3,1 / +10,7` |

- **`11 / 11` años consecutivos positivos (`K33_1X`):** `2016: +1,30`, `2017: +40,06`, `2018: +19,02`, `2019: +19,45`, `2020: +6,88`, `2021: +8,23`, `2022: +19,23`, `2023: +7,45`, `2024: +13,92`, `2025: +8,75`, `2026: +7,99`.
- **Hora de ejecución (`K33_1X`):**
  - `00:00 UTC`: `+14,52 pb` (`t=+3,09`, `ex5=+9,72`, `ea/la +16,6/+11,5`)
  - **`08:00 UTC` (Londres, evita rollover):** **`+12,31 pb` (`t=+2,70`, `ex5=+7,15`, `ea/la +14,8/+8,9`, `ev/od +9,5/+15,2`)**
  - `13:00 UTC`: `+8,47 pb` (`t=+1,92`, `ex5=+3,85`, `ea/la +9,1/+7,6`)
  - `16:00 UK`: `+8,18 pb` (`t=+1,82`, `ex5=+3,80`, `ea/la +7,7/+8,8`)
- **Descomposición por lado y pata (`K33_1X`):**
  - `LONG_EJ_SHORT_GJ`: `n=43, WR 72,1 %, net=+15,54 pb (t=+2,74), ea/la +25,13 / -0,66`.
  - `SHORT_EJ_LONG_GJ`: `n=32, WR 71,9 %, net=+13,14 pb (t=+1,64), ea/la +3,14 / +24,48`.
  - Patas: `leg1_EURJPY_mean = +1,80 pb`, `leg2_GBPJPY_mean = +18,51 pb`, `rt_cost = 2,40`, `swap_K33 = 3,39`.
  - Correlaciones del PnL neto con el subyacente en la ventana: `EURGBP -0,255`, `USDJPY -0,097`, `EURUSD +0,303`, `GBPUSD +0,400`.
- **Meseta de parámetros (`L∈{15..60} × H∈{5..15} × z∈{1,75..2,25}`):** **`45 / 45` (`100 %`) positivas**, `10 / 45` con `t >= 2,0` (pico `L=20, H=5, z=2,25`: `n=58, +15,55 pb, t=+3,35, ea/la +15,6/+15,4`).
- **Control — cruces JPY vecinos (`K33_1X`, `NO_REPETIR`):**
  - `EURJPY_AUDJPY L20 H10`: `+2,61 pb (t=+0,35, ea/la +9,7/-8,0)`
  - `GBPJPY_AUDJPY L20 H10`: `-8,01 pb (t=-0,94)`
  - `EURJPY_USDJPY L20 H10`: `-7,96 pb (t=-0,55)`
  - **Conclusión mecánica:** no es un truco genérico de carry JPY, es específicamente el spread **`EUR/GBP` neutralizado por beta del yen**.
- **Veredicto Bloque A:** **PASA la auditoría `DESC` completa** (sobrevive `K33_1X/1,5X/2X` y `08:00 UTC`, `45/45` meseta, `11/11` años positivos). **Candidata sólida para validar en ticks reales (`EURJPY` + `GBPJPY`) y, recién con permiso de Nico, gastar una lectura de `REP`.**

---

## 2. Bloque B — Anatomía en ticks/s1 de `WMR_1600UK EOM` (`2018–2026-07` `DESC`)

### 2a. Curva minuto a minuto relativa a `16:00 UK` (`mean_cum_bps` / spread)
- **`GBPUSD EOM (n=60)`:** `-30m +0,32` → `-5m -1,47` → **`0m 0,00 (spr 0,53 pb)`** → `+5m -1,94` → **`+30m -2,02 pb (spr 0,67 pb)`**
- **`GBPUSD T1_EOM (n=60)`:** `0m 0,00` → `+30m -0,40 pb` (sin efecto real)
- **`GBPUSD NON_EOM (n=1179)`:** `0m 0,00` → `+30m +0,42 pb`
- **`EURUSD EOM (n=60)`:** `-30m -0,02` → `-5m -1,05` → **`0m 0,00 (spr 0,25 pb)`** → `+5m -0,62` → **`+30m -1,55 pb`** → **`+45m -2,18 pb`**
- **`EURUSD T1_EOM (n=60)`:** `0m 0,00` → `+30m -0,84 pb`
- **`EURUSD NON_EOM (n=1179)`:** `0m 0,00` → `+30m +0,53 pb`

*Lectura estructural:* tanto `GBPUSD` como `EURUSD` **suben en los 5 minutos previos al fix (`15:55 → 16:00 UK`: `+1,47` y `+1,05 pb`) y revierten bruscamente tras las `16:00 UK`**. El spread real al fix es **más angosto** (`0,53 pb` / `0,25 pb`) que a las `16:05–16:30 UK`.

### 2b. Mejores offsets `EOM` y control `T1_EOM` (`DESC` exploratorio — tener en cuenta multiplicidad)
| Símbolo | Regla | Entrada UK | `h (s)` | `n` | `WR` | `EV_80` (`t`) | `EV_90` | `lin` | `spr in/out` | `ea / la` | `ev / od` |
|---|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| `EURUSD` | `FADE_PREFIX_15M` | `16:01` | `300` | `60` | **`73,3 %`** | `+32,0 %` (`+3,09`) | `+39,3 %` | `+2,41 pb` | `0,24 / 0,27` | `+38,9 / +22,4` | `+18,1 / +47,9` |
| `GBPUSD` | `FADE_PREFIX_15M` | `16:01` | `900` | `60` | **`71,7 %`** | `+29,0 %` (`+2,75`) | `+36,2 %` | `+4,01 pb` | `0,57 / 0,66` | `+28,6 / +29,6` | `+12,5 / +47,9` |
| `GBPUSD` | `SHORT_FIX` | `16:00` | `1800` | `60` | **`70,0 %`** | `+26,0 %` (`+2,42`) | `+33,0 %` | `+1,42 pb` | `0,53 / 0,67` | `+18,3 / +36,8` | `+1,3 / +54,3` |
| `GBPUSD` | `SHORT_FIX` | `16:01` | `1800` | `60` | **`70,0 %`** | `+26,0 %` (`+2,42`) | `+33,0 %` | `+0,56 pb` | `0,57 / 0,67` | `+18,3 / +36,8` | `+6,9 / +47,9` |
| `USDJPY` | `SHORT_FIX` | `15:55` | `300` | `60` | `68,3 %` | `+23,0 %` (`+2,11`) | `+29,8 %` | `+2,61 pb` | `0,33 / 0,29` | `+13,1 / +36,8` | `+12,5 / +35,0` |
| **Canasta** | `GBPUSD+EURUSD SHORT` | `16:01` | `1800` | `120` | `65,8 %` | `+18,5 %` (`+2,36`) | `+25,1 %` | `+0,98 pb` | — | `+13,1 / +26,0` | `-1,6 / +41,4` |

- **Control `T1_EOM` (`GBPUSD SHORT_FIX 16:00/16:01`):** `WR 45,0–51,7 %`, `EV_80 -7 % a -19 %` → confirma que el fenómeno es **exclusivo del último día hábil del mes (`EOM`)**.
- *Cautela de multiplicidad:* los picos puntuales `16:01 FADE_PREFIX_15M` salen de revisar `~240` celdas de la grilla de offset; se tratan como refinamiento descriptivo de la familia `WMR_1600UK EOM` ya registrada (`F-WMR1600-EOM-GBP-EUR-BIN`), **no** como descubrimiento independiente sin `REP`.
