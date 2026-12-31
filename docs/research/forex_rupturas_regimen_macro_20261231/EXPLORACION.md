# Forex Props (Punto 3) — Rupturas `H1/H4` en `13` pares FX con filtro de régimen macro (`DESC` A5)

Estado: `REFUTADO / NO_REPETIR` (sólo `DESC` A5 `2016-01-01 .. 2026-09-30`, corte `2026-09-30T22:00:00Z`; cero `REP`, cero `HOLDOUT`).
Pre-registro: [IDEAS.md](IDEAS.md) (commit `8701cde55`, antes de correr en Colab).
Corrida Colab CPU: `127,0 s`, **`0` sesiones activas**, `199,88 CU`, **`survivors = 0`**.

---

## 1. Veredicto principal
- **Ninguna canasta ni par×régimen pasa la vara (`0` sobrevivientes).**
- Peor aún: **los `3` filtros macro (`DXY_TREND`, `BOND_DIV`, `VIX >= 18`) EMPEORARON las rupturas FX en lugar de mejorarlas**, porque cuando `DXY` o el diferencial `USTBOND−BUND` ya venían extendidos `20 d`, las rupturas `H4/H1` tendieron a **revertir con más fuerza**:
  - `FX12_H4_DONCH REG_MACRO_2OF3`: **`-11,85 pb (t = -3,71)`** vs `INV` **`-3,77 pb`** (`t_diff = -2,15`).
  - `FX12_H1_LDN3H REG_DXY_TREND`: **`-3,43 pb (t = -4,93)`** vs `INV` **`-1,23 pb`** (`t_diff = -2,64`).
- Coincide con la firma estructural vista hoy en `binarias_solape_y_fixes_20261231` (`SWEEP_CONT 44,8 %, t = -6,61`): **en Forex moderno (`2016–2026`), las rupturas de rango a corto/medio plazo sufren reversión sistemática**.

---

## 2. Resumen de canastas (`FX13` y `FX12` sin `USDMXN`)

| Canasta | Régimen | `n` (días) | `WR` | `PF` | `net` (pb) | `2×` (pb) | `t_net` | `t_diff vs INV` | `ea / la` | `ev / od` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| `FX13_H4_DONCH` | `NO_FILTER` | `1.159` | `34,7 %` | `0,73` | **`-6,91`** | `-10,80` | **`-3,96`** | — | `-4,8 / -8,8` | `-5,7 / -8,4` |
| `FX13_H4_DONCH` | `REG_DXY_TREND` | `398` | `32,2 %` | `0,72` | `-8,14` | `-12,07` | `-2,53` | `-0,44` | `+2,1 / -14,9` | `-8,5 / -7,7` |
| `FX13_H4_DONCH` | `REG_BOND_DIV` | `371` | `31,0 %` | `0,66` | `-10,41` | `-14,33` | `-2,97` | `-1,24` | `-2,7 / -14,3` | `-5,1 / -17,2` |
| `FX13_H4_DONCH` | `REG_VIX_MOD` | `542` | `33,6 %` | `0,74` | `-7,68` | `-11,57` | `-2,64` | `-0,34` | `-4,9 / -10,0` | `-4,1 / -14,4` |
| `FX13_H4_DONCH` | `REG_MACRO_2OF3` | `407` | `31,7 %` | `0,68` | `-9,98` | `-13,93` | `-2,97` | `-1,16` | `-3,0 / -14,3` | `-6,4 / -16,0` |
| `FX12_H4_DONCH` | `REG_MACRO_2OF3` | `393` | `30,3 %` | `0,62` | **`-11,85`** | `-15,37` | **`-3,71`** | **`-2,15`** | `-4,4 / -16,4` | `-6,4 / -21,1` |
| `FX12_H4_DONCH` | `INV_REG_MACRO_2OF3` | `735` | `37,5 %` | `0,83` | `-3,77` | `-7,31` | `-1,90` | — | `-3,9 / -3,6` | `-3,6 / -3,9` |
| `FX13_H1_LDN3H` | `NO_FILTER` | `1.296` | `40,9 %` | `0,63` | **`-2,35`** | `-4,57` | **`-5,96`** | — | `-2,0 / -2,6` | `-2,4 / -2,3` |
| `FX12_H1_LDN3H` | `REG_DXY_TREND` | `456` | `36,2 %` | `0,52` | **`-3,43`** | `-5,29` | **`-4,93`** | **`-2,64`** | `-2,2 / -4,3` | `-3,0 / -4,1` |
| `FX12_H1_LDN3H` | `INV_REG_DXY_TREND` | `839` | `43,4 %` | `0,78` | `-1,23` | `-3,08` | `-2,69` | — | `-1,5 / -1,0` | `-1,4 / -1,1` |
| `FX13_H1_LDN3H` | `REG_BOND_DIV` | `419` | `39,6 %` | `0,68` | `-2,22` | `-4,43` | `-2,73` | `+0,21` | `-0,6 / -3,0` | `-0,9 / -3,9` |
| `FX13_H1_LDN3H` | `REG_VIX_MOD` | `612` | `41,3 %` | `0,64` | `-2,68` | `-4,88` | `-3,91` | `-0,78` | `-2,9 / -2,5` | `-2,4 / -3,2` |

## 3. Mejores celdas por símbolo (`0` positivas robustas)
- El **mejor `t_net` de las `130` celdas individuales** fue apenas **`+0,78`** (`AUDUSD H1_LDN3H REG_BOND_DIV`: `n=335, +1,61 pb, ex5=-0,52 pb, la=-0,61 pb`).
- **`USDJPY` (`2016–2026-09` completo):** `H4_DONCH NO_FILTER` `+1,51 pb (t=+0,34, ex5=-3,34)` y `H1_LDN3H NO_FILTER` `-0,50 pb (t=-0,61)`. Ningún régimen macro lo rescató.

## 4. Cierre
- **No repetir** rupturas `H4` Donchian ni `H1` Londres 3h con filtros `DXY/BOND/VIX` sobre el universo FX amplio (`NO_REPETIR`).
- La señal real para investigación futura (si se vuelve a mirar) apunta al signo contrario: **los excesos direccionales / rupturas falsas en FX se desinflan**, razón por la cual **`EURJPY vs GBPJPY` dólar-neutral** sí ganó en Punto 1.
