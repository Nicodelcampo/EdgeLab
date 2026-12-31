# Forex Props (Puntos 1 y 2) — Pares/Cross-Asset multi-día y Rebalanceo EOM por bolsas (`DESC` A5)

Estado: EXPLORACION (sólo `DESC` A5 `2016-01-01 .. 2026-09-30`, corte `2026-09-30T22:00:00Z`; cero `REP`, cero `HOLDOUT`).
Pre-registro: [IDEAS.md](IDEAS.md) (commit `7d9944dc8`, antes de correr en Colab).
Corrida Colab CPU: `162,3 s`, `A = 49` filas + `B = 95` filas, **`0` sesiones activas**, `199,88 CU`.
*(Nota de cobertura: `USDJPY_m1.parquet` en `edgelab-dukascopy-m1-20261222` cubre `2023-01..2026-09`; `BUND/UKGILT/USTBOND` desde `2018–2019`; resto `2016-01..2026-09`.)*

---

## 1. Veredicto contra la vara pre-registrada (`n >= 40`, `net/2x > 0`, `t_net >= 2,0`, `t_ex >= 1,8`, `ea/la > 0`, `ev/od > 0`, `ex5 > 0`)

**`1` sobreviviente en `144` filas totales:**
- **`A1_DN_EURJPY_GBPJPY_L20_H10` *(spread dólar-neutral `EURJPY` vs `GBPJPY`, `beta` OLS causal `L = 20 d`, `|z| >= 2,0`, salida `|z| <= 0,5` o `10 d`, `2,4 pb` RT + `0,5 pb/d` swap)*:**
  - `n = 75`, **`WR = 72,0 %`**, **`PF = 2,50`**, **`net = +15,26 pb` (`2× = +10,20 pb`)**, **`t_net = +3,27`**, **`t_ex = +3,27`**, **`ex5 = +10,45 pb`**.
  - Estabilidad temporal: **`ea/la = +17,26 / +12,41 pb`** (`2016–21` / `2022–26`), **`ev/od = +11,59 / +19,02 pb`** (pares/impares).
  - Meseta vecina: `L20_H5` (`n=78, WR 66,7 %, +9,40 pb [2× +5,07], t=+1,97, ea/la +8,87/+10,17`), `L60_H5` (`+9,55 pb, t=+1,60`), `L60_H10` (`+12,96 pb, t=+1,53`).
  - *Nota económica clave:* un spread dólar-neutral `EURJPY − β·GBPJPY` equivale en buena medida a una reversión de **`EURGBP` neutralizada por régimen de yen**. Como control, `A1_EURGBP_L20_H10` dio `WR 68,1 %, +14,49 pb (2× +8,92), ea/la +5,26/+29,87, ev/od +15,09/+13,82`, pero con mayor ruido (`t = +1,01`) por no cubrir beta del yen.

---

## 2. Bloque A — Reversión multi-día (`A1` estructural vs `A2` cross-asset vs `A_CTRL` univariado)

| Bloque | Regla | `n` | `WR` | `net` (pb) | `2×` (pb) | `t_net` | `t_ex` | `ex5` | `ea / la` | `ev / od` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| **`A1_FX_SPREAD_DN`** | **`EURJPY_GBPJPY L20 H10`** | **`75`** | **`72,0 %`** | **`+15,26`** | **`+10,20`** | **`+3,27`** | **`+3,27`** | **`+10,45`** | **`+17,3 / +12,4`** | **`+11,6 / +19,0`** |
| `A1_FX_SPREAD_DN` | `EURJPY_GBPJPY L20 H5` | `78` | `66,7 %` | `+9,40` | `+5,07` | `+1,97` | `+1,97` | `+4,90` | `+8,9 / +10,2` | `+1,8 / +17,1` |
| `A1_FX_SPREAD_DN` | `EURJPY_GBPJPY L60 H5` | `69` | `59,4 %` | `+9,55` | `+4,78` | `+1,60` | `+1,60` | `+1,44` | `+9,7 / +9,4` | `+20,9 / -3,5` |
| `A1_FX_SPREAD_DN` | `EURJPY_GBPJPY L60 H10` | `57` | `59,6 %` | `+12,96` | `+6,28` | `+1,53` | `+1,53` | `+1,32` | `+15,3 / +10,2` | `+29,3 / -6,5` |
| `A1_FX_PAIR` | `EURGBP L20 H10` | `72` | `68,1 %` | `+14,49` | `+8,92` | `+1,01` | `+0,09` | `+2,49` | `+5,3 / +29,9` | `+15,1 / +13,8` |
| `A2_CROSS_ASSET` | `USDJPY vs JPNIDX L60 H5` | `20` | `70,0 %` | `+48,58` | `+45,11` | `+1,80` | `+1,63` | `-4,13` | `— / +48,6` | `+46,5 / +50,3` |
| `A2_CROSS_ASSET` | `AUDUSD vs XAUUSD L60 H10` | `49` | `59,2 %` | `+24,93` | `+19,18` | `+1,08` | `+1,16` | `-9,62` | `+12,8 / +38,6` | `+11,3 / +40,3` |
| `A2_CROSS_ASSET` | `EURUSD vs BUND/UST L60 H5` | `48` | `62,5 %` | `+20,32` | `+16,77` | `+1,06` | `+1,22` | `-6,95` | `+42,7 / +5,7` | `+5,0 / +32,3` |
| `A2_CROSS_ASSET` | `USDCAD vs LIGHT L60 H10` | `57` | `57,9 %` | `+14,73` | `+9,07` | `+1,04` | `+0,97` | `-1,81` | `-0,5 / +32,9` | `+32,0 / +0,3` |
| `A_CTRL_UNIV` | `CTRL_UNI AUDUSD L60 H10` | `42` | `69,0 %` | `+55,70` | `+49,67` | `+1,96` | `+2,02` | `+18,93` | — | — |

- **Lectura honesta de `A2`:** **no agrega valor sobre el control univariado** (`AUDUSD` univariado superó a `AUDUSD vs XAUUSD/COPPER`; el resto quedó en `t <= +1,06` y **`ex5 < 0`**). Se cierra `A2` como `NO_REPETIR`.

---

## 3. Bloque B — Rebalanceo `EOM` guiado por bolsas internacionales (`Melvin & Prins`)

| Bloque | Cartera / Regla | `n` | `WR` | `net` (pb) | `2×` (pb) | `t_net` | `ex5` | `ea / la` | `ev / od` |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| `B_BASKET5` | `REBAL_HEDGE ALL K1` | `74` | `51,4 %` | `-0,21` | `-1,69` | `-0,08` | `-3,58` | `+2,0 / -3,1` | `+2,8 / -3,5` |
| `B_BASKET5` | `REBAL_HEDGE ALL K2` | `74` | `52,7 %` | `+2,77` | `+0,79` | `+0,60` | `-3,24` | `+9,5 / -6,1` | `+5,7 / -0,5` |
| **`B_BASKET5`** | **`REBAL_HEDGE ALL K3`** | `73` | `53,4 %` | **`+5,01`** | `+2,53` | `+0,87` | `-1,76` | `+6,8 / +2,7` | `+6,9 / +3,0` |
| `B_BASKET5` | `MOM_EQUITY ALL K3` *(ctrl opuesto)* | `73` | `43,8 %` | **`-9,96`** | `-12,44` | `-1,74` | `-17,27` | `-11,8 / -7,6` | `-11,8 / -7,9` |
| `B_PLACEBO` | `MIDMONTH_PLACEBO ALL K3` | `74` | `51,4 %` | **`-3,71`** | `-6,19` | `-0,38` | `-14,25` | `-5,3 / -1,6` | `-14,8 / +8,6` |
| `B_EOM_REBAL` | `GBPUSD_GBR REBAL_HEDGE ALL K3` | `71` | `66,2 %` | **`+18,36`** | `+15,76` | **`+2,04`** | `+8,92` | `+21,6 / +14,5` | `+13,0 / +24,5` |
| `B_EOM_REBAL` | `USDCHF_CHE REBAL_HEDGE MAG150 K1` | `39` | `64,1 %` | **`+9,91`** | `+8,31` | **`+2,04`** | `+3,27` | `+17,8 / +3,2` | `+13,0 / +5,9` |

- **Lectura honesta:** el signo económico de Melvin & Prins **se ve consistente** (`K3 REBAL_HEDGE +5,01` vs `MOM_EQUITY -9,96` vs `MIDMONTH_PLACEBO -3,71` — **`+15 pb`** de brecha direccional), pero a nivel cartera `FX_EOM_REBAL_5` **no tiene potencia** (`t = +0,87`, `ex5 = -1,76 pb`). Queda como `EN_SEGUIMIENTO` (no operable sola por baja frecuencia ~1 op/mes, no gastar `REP` ni `HOLDOUT`).

---

## 4. Qué queda abierto
- **`A1_DN_EURJPY_GBPJPY_L20_H10` (`PISTA_VIVA`):** validar en el futuro con **ticks reales** (`EURJPY` descargando ahora + `GBPJPY` pendiente) y **swap real de FTMO/5%ers** (porque los cruces del yen tienen carry asimétrico: *long `GBPJPY` / short `EURJPY`* vs *al revés* puede pagar o cobrar swap real muy distinto a `0,5 pb/d` plano), **manteniendo `REP` y `HOLDOUT` sellados** hasta verificar ese costo real.
