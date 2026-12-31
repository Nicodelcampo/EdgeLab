# Generalización fuera de activo de Scherman (`S3` / `S1`) y `CBOE SKEW` — `DESC` `2006–2026-09`

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: swing diario/semanal (`~3–8` ops/año por activo, `swing_prop` / capital propio).
Lectura en dos preguntas:
- **Pregunta 1 (¿`SCHERMAN_S3` y `SCHERMAN_S1` congelados generalizan a activos NO vistos, superando el retorno incondicional de cada activo?):** **SÍ, de forma contundente.**
  - **`SCHERMAN_S3` (0 parámetros re-optimizados):** **`11/17`** mercados no vistos positivos netos y **`11/17`** con exceso positivo sobre su retorno incondicional. En **índices bursátiles no vistos: `9/10` positivos netos y `9/10` con exceso positivo** (sólo falla `CHEIDXCHF`). Destacan **`JPNIDXJPY` (`PF 3,30, +67,9 pb, EX +61,2, t_ex +2,64, DD -4,0 %`)**, **`FRAIDXEUR` (`PF 2,16, EX +43,9, t_ex +2,24`)**, **`ESPIDXEUR` (`PF 2,15, EX +45,2, t_ex +2,10`)**, **`AUSIDXAUD` (`PF 2,01, EX +29,4`)** y **`EMD_FUT` (`PF 1,74, EX +37,0`)**. En metales, bonos y FX spot pierde — **especificidad económica limpia de índices accionarios**.
  - **`SCHERMAN_S1` (`L5`, `BB30`, 0 parámetros re-optimizados):** **`8/8`** activos no vistos positivos netos y **`7/8`** con exceso positivo sobre el incondicional. Destacan **`YM_FUT+VXD` (`PF 2,32, +110,8 pb, EX +102,2, t_ex +2,13, DD -6,2 %`)**, **`XAUUSD+GVZ` (`ref.`, `WR 76,1 %, PF 2,35, EX +62,7, t_ex +2,04`)**, **`USA30+VXD` (`PF 2,00, EX +97,4`)** y **`XAGUSD+GVZ` (`PF 1,40, EX +67,4`)**.
- **Pregunta 2 (¿`CBOE SKEW` —el 11.º índice sin probar— aporta señal standalone en `ES` o `XAUUSD`?):** **NO.** **`17/18`** celdas tienen **exceso negativo** contra el incondicional (`t_ex` entre `-1,30` y `+0,10`). Como diagnóstico sobre `S3_ES`, `SKEW_Z > 0` (`PF 2,43, DD -6,4 %`) y `SKEW_Z <= 0` (`PF 1,68, DD -11,7 %`) ganan exactamente lo mismo (`+38,2 pb`): no usar como filtro.

Variantes miradas: `21` mercados en Bloque 1 (`S3`), `11` en Bloque 2 (`S1`), `18` celdas `SKEW` standalone + `4` cortes diagnósticos en `S3_ES`. Colab CPU estándar: `98,6 s`, `0` sesiones activas.

---

## 1. Bloque 1 — `SCHERMAN_S3` congelado (`lat = 1`, exceso Welch vs incondicional)

| Activo | Grupo | Años | `n` | `WR` | `PF` | `net_bps` | `ctrl` | **`EX`** | **`t_ex`** | `ex5` | `DD` | `ea / la` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `ES_FUT` *(ref.)* | US fut | `06–26` | `123` | `74,0 %` | `1,98` | `+40,0` | `+8,7` | `+31,4` | `+1,85` | `+27,0` | `-10,6 %` | `+38,6 / +41,3` |
| `NQ_FUT` *(ref.)* | US fut | `06–26` | `118` | `67,0 %` | `1,91` | `+46,5` | `+14,6` | `+31,8` | `+1,70` | `+30,9` | `-7,9 %` | `+78,5 / +17,5` |
| **`JPNIDXJPY`** | **Global** | `16–26` | `57` | `70,2 %` | **`3,30`** | **`+67,9`** | `+6,7` | **`+61,2`** | **`+2,64`** | `+39,4` | **`-4,0 %`** | `+33,4 / +89,6` |
| **`FRAIDXEUR`** | **Global** | `16–26` | `60` | **`75,0 %`** | **`2,16`** | **`+35,6`** | `-8,3` | **`+43,9`** | **`+2,24`** | `+19,5` | `-7,1 %` | `+23,7 / +46,8` |
| **`ESPIDXEUR`** | **Global** | `16–26` | `58` | `72,4 %` | **`2,15`** | **`+38,8`** | `-6,3` | **`+45,2`** | **`+2,10`** | `+15,7` | `-5,9 %` | `+15,8 / +60,3` |
| **`AUSIDXAUD`** | **Global** | `16–26` | `57` | **`75,4 %`** | **`2,01`** | **`+35,0`** | `+5,7` | **`+29,4`** | `+1,56` | `+17,9` | `-7,4 %` | `+26,8 / +39,2` |
| **`EMD_FUT`** | **US fut** | `06–26` | `110` | `66,4 %` | **`1,74`** | **`+40,3`** | `+3,3` | **`+37,0`** | `+1,68` | `+24,0` | `-12,0 %` | `+49,6 / +31,9` |
| `RTY_FUT` | US fut | `17–26` | `35` | `57,1 %` | `1,51` | `+32,5` | `-2,3` | `+34,8` | `+0,84` | `-19,1` | `-8,5 %` | `+32,9 / +32,2` |
| `USA30` | US spot | `16–26` | `56` | `71,4 %` | `1,60` | `+23,6` | `-0,1` | `+23,7` | `+1,12` | `+1,7` | `-6,2 %` | `+28,6 / +18,9` |
| `YM_FUT` | US fut | `06–26` | `118` | `71,2 %` | `1,39` | `+17,4` | `+4,7` | `+12,7` | `+0,77` | `+5,6` | `-12,1 %` | `+13,4 / +21,0` |
| `EUSIDXEUR` | Global | `16–26` | `63` | `63,5 %` | `1,31` | `+16,8` | `+1,7` | `+15,2` | `+0,57` | `-5,4` | `-9,9 %` | `-7,0 / +39,9` |
| `CHEIDXCHF` | Global | `16–26` | `43` | `69,8 %` | `0,76` | `-17,7` | `-1,5` | `-16,2` | `-0,49` | `-40,6` | `-13,0 %` | `+2,0 / -36,5` |
| `6E_FUT` | FX fut | `06–26` | `78` | `62,8 %` | `1,47` | `+9,3` | `-2,1` | `+11,3` | `+1,36` | `+0,7` | `-3,4 %` | `+12,5 / +6,9` |
| `ZN_FUT` | Bono fut | `06–26` | `77` | `55,8 %` | `1,19` | `+3,2` | `-1,6` | `+4,8` | `+0,71` | `-2,9` | `-2,8 %` | `+6,1 / +0,6` |
| `XAUUSD` / `XAGUSD` / `COPPER` | Metal | `16–26` | `32–47` | `53–64 %` | `0,65–0,90` | `-9,0 / -59,8 / -15,6` | — | `-8,6 a -65,4` | neg | neg | `-14 a -26 %` | No aplica |
| `USTBOND` / `BUND` / `EURUSD` | Bono/FX | `16–26` | `15–38` | `40–60 %` | `0,46–0,65` | `-21,2 / -15,1 / -11,1` | — | `-4,9 a -17,3` | neg | neg | `-2,5 a -7,6 %` | No aplica |

*(Resumen `UNSEEN S3`: `11/17` positivos netos y `11/17` exceso positivo; en **índices bursátiles no vistos**: **`9/10` net>0 y `9/10` excess>0**.)*

## 2. Bloque 2 — `SCHERMAN_S1` (`L5`, `BB30`, `lat = 1`) fuera de activo

| Par | Grupo | `n` | `WR` | `PF` | `net_bps` | `ctrl` | **`EX`** | **`t_ex`** | `ex5` | `DD` | `ea / la` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`YM_FUT+VXD`** | US fut | `78` | `62,8 %` | **`2,32`** | **`+110,8`** | `+8,7` | **`+102,2`** | **`+2,13`** | `+37,3` | **`-6,2 %`** | `+106,0 / +115,1` |
| **`XAUUSD+GVZ`** *(ref.)* | Metal | `71` | **`76,1 %`** | **`2,35`** | **`+82,6`** | `+19,9` | **`+62,7`** | **`+2,04`** | `+52,0` | `-13,7 %` | `+49,8 / +109,6` |
| `USA30+VXD` | US spot | `38` | `68,4 %` | `2,00` | `+93,9` | `-3,5` | `+97,4` | `+1,44` | `-8,7` | `-9,1 %` | `+205,3 / +36,0` |
| `RTY_FUT+RVX` | US fut | `42` | `64,3 %` | `1,64` | `+78,2` | `-0,9` | `+79,1` | `+1,17` | `-18,4` | `-11,8 %` | `+139,3 / +44,2` |
| `EMD_FUT+RVX` | US fut | `66` | `56,1 %` | `1,48` | `+60,2` | `+9,8` | `+50,3` | `+0,84` | `-26,2` | `-18,7 %` | `+38,4 / +79,4` |
| `XAGUSD+GVZ` | Metal | `66` | `60,6 %` | `1,40` | `+82,3` | `+14,9` | `+67,4` | `+0,71` | `-34,5` | `-28,2 %` | `+5,0 / +155,0` |
| `FRAIDXEUR+VIX` | Global | `45` | `62,2 %` | `1,30` | `+26,1` | `-7,8` | `+33,9` | `+0,90` | `-27,5` | `-12,0 %` | `-40,1 / +78,9` |
| `EUSIDXEUR+VIX` | Global | `41` | `63,4 %` | `1,21` | `+19,5` | `+1,7` | `+17,8` | `+0,42` | `-39,4` | `-18,4 %` | `+28,1 / +12,7` |
| `JPNIDXJPY+VIX` | Global | `45` | `60,0 %` | `1,09` | `+11,9` | `+28,4` | `-16,5` | `-0,31` | `-49,8` | `-20,9 %` | `+73,9 / -29,4` |

*(Resumen `UNSEEN S1`: **`8/8` positivos netos** y **`7/8` exceso positivo** sobre incondicional.)*

## 3. Bloque 3 — `CBOE SKEW` (`NO_REPETIR`)
- Standalone (`ES` y `XAUUSD`, `SKEW > 140`, `Z > +1,5`, `Z < -1,5`, `h = 1/5/10d`): **`17/18`** celdas con exceso negativo (`t_ex` entre `-1,30` y `+0,10`). Mejor `SKEW_Z_GT_15 ES h=5d`: `EX +3,0 pb (t_ex +0,10)`.
- Filtro diagnóstico sobre `S3_ES`: `SKEW_Z > 0` (`n=74, PF 2,43, +38,2 pb, DD -6,4 %`) vs `SKEW_Z <= 0` (`n=56, PF 1,68, +38,2 pb, DD -11,7 %`). Misma media neta; no justifica agregar un parámetro extra.
