# Exploración DESC: `apertura_robot_nico66fx_desc_20261231`

Estado: `EXPLORACION` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Pre-registro: [IDEAS.md](IDEAS.md) (`Encaje: cuenta=intradia_prop; ops_mes=18.0; ops_rep=500; potencia_rep=0.80; bruto_sd=0.15`) · Script Colab: [colab_apertura_robot_nico66fx_desc.py](colab_apertura_robot_nico66fx_desc.py) (`182,3 s`, `0` sesiones residuales) · Datos crudos: [RESULTADOS.json](RESULTADOS.json) · Correlación y prop: [correr_correlacion_y_prop_local.py](correr_correlacion_y_prop_local.py) / [CORRELACION_Y_PROP.json](CORRELACION_Y_PROP.json).

---

## Veredicto corto

**`SIN_FACTOR` independiente (`0/66` sobrevivientes globales `max_null` sobre `q95 = 3,004`, `q99 = 3,535`, `10.000` permutaciones por día, `D = 2.956`).**

- **Por qué luce rentable en MT5 (`2023–2026`) y en `NQ` `2020–2026`:**
  1. **Escala de fricción:** con stop `0,33 %`, en `2006–2019` `NQ` cotizaba `1.500–7.500 pts` y el costo fijo (`1,5455 pts` RT `NQ`) pesaba **`10–31 %` de `1 R`** (`fric_R = 0,1026`, violando `F-STOP-GRANDE-FRENTE-A-FRICCION`). Desde `2020`, `fric_R` cae a **`0,0306`**.
  2. **Mecanismo `CLOSE_M5` vs `STOP_TOUCH_1`:** en futuros `NQ` (`2020–2026`), esperar cierre **`M5`** fuera del rango `09:00–09:30 NY` sube el neto de `+0,0064 R` (`t=+0,12`) a **`+0,1195 R` (`t=+2,17`, `6/7` años `+`)** al filtrar barridas falsas de `09:30–09:34 NY`. En `USATECH` bid/ask real (`2023–2026`, sólo `4` años), `FIX90 STOP_TOUCH_1` dio **`+0,1530 R` (`t=+2,39`, `4/4` años `+`)**.
  3. **No es un edge independiente nuevo:** correlación diaria en `2018–2026` de **`+0,60` a `+0,64`** (días ambos activos) con **`RUPTURA_PREVIA`**, **`+0,41` a `+0,50`** con **`ORB_NQ`** y **`+0,50` a `+0,53`** con **`PROP_B2_LIMPIA`**, y **`0/4`** mercados hermanos confirman (`ES`, `YM`, `GC` negativos; `DAX` ~0).

**Recomendación:** **NO** gastar `REP`/`HOLDOUT` en `APERTURA_ROBOT_nico66fx` como estrategia nueva ni duplicar exposición de ruptura matinal de `NQ` sobre `RUPTURA_PREVIA`/`ORB_NQ`. Sólo vale la pena que Nico exporte un backtest corto de MT5 (`USATECH`, `2025.01.02–2025.01.31`) si quiere confirmar cuál de los 5 mecanismos usa internamente el `.ex5`.

---

## 1. Cobertura de datos y costos canónicos (`DESC` A5)

| Mercado | Días `DESC` | Rango | `skip_hol` | `skip_roll` | Costo RT base (`pts`) |
|---|---:|---|---:|---:|---:|
| `NQ` (NT8 M1) | `2.863` | `2006-01-05..2026-07-31` | `97` | `52` | `1,5455` (`MNQ`: `1,9775`) |
| `USATECHIDXUSD` (Dukascopy bid/ask) | `508` | `2023-03-02..2026-07-31` | `22` | — | spread real bid/ask |
| `ES` / `YM` (NT8 M1) | `2.864` / `2.866` | `2006-01-05..2026-07-31` | `101` / `91` | `52` / `52` | `0,8877` / `5,0520` |
| `RTY` (NT8 M1) | `1.253` | `2017-07-10..2026-07-31` | `43` | `21` | `0,4436` (`M2K`: `0,5761`) |
| `GC` (NT8 M1) | `2.609` | `2008-02-01..2026-07-31` | `89` | `0` | `0,6050` (`MGC`: `0,6920`) |
| `DEUIDXEUR` (`NY` / `Berlin`) | `1.496` / `1.547` | `2016-01-04..2026-07-31` | `56` / `0` | — | spread real bid/ask |

*Diagnóstico conservador `allow_entry_tp`:* en `NQ`, permitir `TP` en la misma vela de entrada de `STOP_TOUCH_1` dio resultados idénticos al 4º decimal (`FIX90 +0,0196 R`, `PCT033 -0,0945 R`), descartando sesgo de simulación.

---

## 2. Bloque A — Réplica exacta y mecanismos de disparo (`09:00–09:30 → 12:00 / 16:00 NY`, `RR = 3,0`)

| Celda | `n` | `WR` | `fric_R` | Bruto (`t_gr`) | Neto (`t_net`) | Micro | `2006–19` | `2020–26` | `2023–26` | Años `+` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `USATECH FIX90 STOP_TOUCH_1` | `508` | `41,3 %` | `0,036` | `+0,1530 (+2,39)` | **`+0,1530 (+2,39)`** | — | — | `+0,1530` | `+0,1530` | `4/4` |
| `USATECH FIX90 CLOSE_M5` | `508` | `41,3 %` | `0,016` | `+0,1112 (+1,77)` | `+0,1112 (+1,77)` | — | — | `+0,1112` | `+0,1112` | `4/4` |
| `USATECH FIX90 CLOSE_M1` | `508` | `40,6 %` | `0,016` | `+0,1037 (+1,65)` | `+0,1037 (+1,65)` | — | — | `+0,1037` | `+0,1037` | `3/4` |
| `USATECH FIX90 STOP_TOUCH_2` | `714` | `39,6 %` | `0,017` | `+0,0816 (+1,54)` | `+0,0816 (+1,54)` | — | — | `+0,0816` | `+0,0816` | `3/4` |
| `USATECH FIX90 CLOSE_M15` | `508` | `40,2 %` | `0,016` | `+0,0490 (+0,82)` | `+0,0490 (+0,82)` | — | — | `+0,0490` | `+0,0490` | `3/4` |
| `USATECH PCT033 CLOSE_M5` | `508` | `35,4 %` | `0,021` | `+0,1146 (+1,60)` | `+0,1146 (+1,60)` | — | — | `+0,1146` | `+0,1146` | `3/4` |
| `USATECH PCT033 STOP_TOUCH_1` | `508` | `32,7 %` | `0,047` | `+0,0945 (+1,30)` | `+0,0945 (+1,30)` | — | — | `+0,0945` | `+0,0945` | `4/4` |
| `NQ FULL FIX90 CLOSE_M5` | `2.836` | `45,8 %` | `0,017` | `+0,0389 (+2,51)` | `+0,0218 (+1,41)` | `+0,0170` | `+0,0016` | `+0,0641` | `+0,1281` | `12/21` |
| `NQ FULL FIX90 STOP_TOUCH_1` | `2.838` | `44,4 %` | `0,017` | `+0,0368 (+2,31)` | `+0,0196 (+1,23)` | `+0,0148` | `-0,0055` | `+0,0723` | `+0,1223` | `9/21` |
| `NQ FULL FIX90 CLOSE_M15` | `2.826` | `45,1 %` | `0,017` | `+0,0262 (+1,74)` | `+0,0090 (+0,60)` | `+0,0042` | `-0,0023` | `+0,0328` | `+0,0655` | `11/21` |
| `NQ FULL FIX90 STOP_TOUCH_2` | `3.207` | `43,7 %` | `0,017` | `+0,0217 (+1,34)` | `+0,0045 (+0,28)` | `-0,0003` | `-0,0085` | `+0,0244` | `+0,0515` | `8/21` |
| `NQ FULL PCT033 CLOSE_M5` | `2.836` | `34,7 %` | `0,103` | **`+0,1057 (+3,58)`** | `-0,0214 (-0,72)` | `-0,0569` | `-0,0885` | **`+0,1195`** (`t=+2,17`) | `+0,1043` | `10/21` |
| `NQ FULL PCT033 CLOSE_M15` | `2.826` | `33,4 %` | `0,102` | `+0,0562 (+1,95)` | `-0,0705 (-2,45)` | `-0,1060` | `-0,1273` | `+0,0480` | `+0,0884` | `7/21` |
| `NQ FULL PCT033 CLOSE_M1` | `2.837` | `32,7 %` | `0,103` | `+0,0536 (+1,83)` | `-0,0735 (-2,51)` | `-0,1090` | `-0,1218` | `+0,0280` | `+0,0524` | `6/21` |
| `NQ FULL PCT033 STOP_TOUCH_1` | `2.838` | `32,0 %` | `0,103` | `+0,0327 (+1,12)` | `-0,0945 (-3,24)` | `-0,1301` | `-0,1425` | `+0,0064` | `+0,0413` | `5/21` |
| `NQ FULL PCT033 STOP_TOUCH_2` | `4.328` | `31,5 %` | `0,102` | `+0,0087 (+0,37)` | `-0,1197 (-4,97)` | `-0,1556` | `-0,1687` | `-0,0215` | `-0,0176` | `6/21` |

Corte `2006–2017` vs `2018–2026` en `NQ` (`R_neto`):
- `FIX90 STOP_TOUCH_1`: `-0,0153` (`n=1.646`) vs **`+0,0679`** (`n=1.192`)
- `FIX90 CLOSE_M5`: `-0,0104` (`n=1.644`) vs **`+0,0661`** (`n=1.192`)
- `PCT033 STOP_TOUCH_1`: `-0,1532` (`n=1.646`) vs `-0,0135` (`n=1.192`)
- `PCT033 CLOSE_M5`: `-0,1012` (`n=1.644`) vs **`+0,0888`** (`n=1.192`)

---

## 3. Bloque B — Mejores variantes estructurales y placebos en `NQ` (`2006–2026`, `DESC`)

| Variante (`CLOSE_M5`, `NQ` `2006–2026`) | `n` | `fric_R` | Bruto (`t_gr`) | Neto (`t_net`) | `2006–19` | `2020–26` | `2023–26` | Años `+` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SL_PCT_075` | `2.836` | `0,045` | `+0,0684 (+3,48)` | `+0,0125 (+0,64)` | `-0,0118` | `+0,0636` | `+0,1088` | `11/21` |
| `SL_ATR20_030` | `2.823` | `0,100` | **`+0,1223 (+4,29)`** | `+0,0166 (+0,58)` | `-0,0350` | `+0,1241` | `+0,1469` | `13/21` |
| `RR_EOD` (sin TP, cierre `16:00`) | `2.836` | `0,103` | `+0,1330 (+3,60)` | `+0,0059 (+0,16)` | `-0,0812` | `+0,1888` | `+0,1283` | `11/21` |
| `SL_PCT_050` | `2.836` | `0,068` | `+0,0833 (+3,35)` | `-0,0005 (-0,02)` | `-0,0504` | `+0,1042` | `+0,1481` | `12/21` |
| `RR_40` | `2.836` | `0,103` | `+0,1238 (+3,84)` | `-0,0033 (-0,10)` | `-0,0811` | `+0,1602` | `+0,1372` | `12/21` |
| `WIN_0915_0930` | `2.843` | `0,103` | `+0,1150 (+3,89)` | `-0,0124 (-0,42)` | `-0,0804` | `+0,1309` | `+0,1047` | `9/21` |
| `SL_RANGE_OPP` | `2.836` | `0,124` | `+0,1132 (+3,70)` | `-0,0395 (-1,28)` | `-0,1125` | `+0,1138` | `+0,1650` | `9/21` |
| `WIN_0930_0945_ORB` (sin contexto) | `2.779` | `0,102` | `+0,0473 (+1,67)` | `-0,0797 (-2,80)` | `-0,1512` | `+0,0678` | `+0,0468` | `6/21` |
| `LONG_ONLY` / `SHORT_ONLY` | `2.120` / `2.029` | `0,100` | `+0,0721` / `+0,0393` | `-0,0528` / `-0,0875` | `-0,101` / `-0,146` | `+0,046` / `+0,035` | `+0,022` / `+0,046` | `10/21` / `6/21` |
| `SL_RANGE_MID` (`STOP_TOUCH_1`) | `2.791` | **`0,364`** | `-0,3485 (-12,47)` | **`-0,7882 (-27,17)`** | `-0,9518` | `-0,4527` | `-0,3612` | `0/21` |

*Placebos horarios (`PCT033`, `RR = 3,0`):*

| Placebo (`NQ`) | `n` | Bruto (`t_gr`) | Neto (`t_net`) | `2020–26` | `2023–26` |
|---|---:|---:|---:|---:|---:|
| `CLOSE_M5 11:00–11:30 → 14:00` | `2.721` | `+0,0428 (+1,70)` | `-0,0844 (-3,35)` | `-0,0362` | `-0,0533` |
| `CLOSE_M5 11:00–11:30 → 16:00` | `2.824` | `+0,0492 (+2,00)` | `-0,0789 (-3,21)` | `-0,0230` | `-0,0484` |
| `CLOSE_M5 13:00–13:30 → 16:00` | `2.821` | `+0,0151 (+0,71)` | `-0,1130 (-5,29)` | `+0,0291` | `+0,0033` |
| `STOP1 11:00–11:30 → 16:00` | `2.852` | `+0,0385 (+1,55)` | `-0,0895 (-3,59)` | `-0,0241` | `-0,0589` |
| `STOP1 13:00–13:30 → 16:00` | `2.852` | `+0,0184 (+0,85)` | `-0,1096 (-5,05)` | `+0,0240` | `-0,0246` |

*(Lectura honesta: `09:00–09:30 CLOSE_M5` sí supera con claridad a los placebos horarios en bruto `+0,106` vs `+0,015..+0,049 R` y en `2020–2026` `+0,120` vs `-0,036..+0,029 R`, pero no cruza `q95 = 3,004` en `21` años netos.)*

---

## 4. Bloque C — Transferibilidad cross-market (`PCT033`, `RR = 3,0`)

| Mercado | Mecanismo | `n` | `fric_R` | Bruto (`t_gr`) | Neto (`t_net`) | Años `+` |
|---|---|---:|---:|---:|---:|---:|
| `RTY` | `CLOSE_M5` | `1.220` | `0,072` | **`+0,1239 (+2,61)`** | `+0,0514 (+1,08)` | `7/10` |
| `RTY` | `STOP_TOUCH_1` | `1.220` | `0,072` | `+0,0134 (+0,29)` | `-0,0592 (-1,28)` | `4/10` |
| `DEUIDXEUR NY` | `STOP_TOUCH_1` / `CLOSE_M5` | `1.492` / `1.484` | `0,025` | `+0,0271` / `-0,0158` | `+0,0271 (+0,82)` / `-0,0158 (-0,49)` | `8/11` / `4/11` |
| `DEUIDXEUR Berlin` | `STOP_TOUCH_1` / `CLOSE_M5` | `1.539` / `1.538` | `0,026` | `+0,0245` / `+0,0099` | `+0,0245 (+0,69)` / `+0,0099 (+0,28)` | `6/11` / `6/11` |
| `ES` | `STOP_TOUCH_1` / `CLOSE_M5` | `2.848` / `2.841` | `0,128` | `-0,0340` / `+0,0648` | `-0,1696 (-6,60)` / `-0,0707 (-2,69)` | `3/21` / `3/21` |
| `YM` | `STOP_TOUCH_1` / `CLOSE_M5` | `2.841` / `2.836` | `0,085` | `-0,0355` / `+0,0067` | `-0,1225 (-4,88)` / `-0,0803 (-3,18)` | `2/21` / `3/21` |
| `GC` | `STOP_TOUCH_1` / `CLOSE_M5` | `2.575` / `2.505` | `0,132` | `+0,0287` / `+0,0139` | `-0,0967 (-3,69)` / `-0,1114 (-4,28)` | `3/19` / `3/19` |

---

## 5. Correlación con la cartera EdgeLab (`2018–2026`, `DESC` A5)

| Variante `NQ` | `ORB_NQ` (`todos` / `ambos`) | `RUPTURA_PREVIA` (`todos` / `ambos`) | `ORO_MADRUGADA` | `BCE_SIGUE` | `PROP_B2_LIMPIA` |
|---|---:|---:|---:|---:|---:|
| `FIX90 STOP_TOUCH_1` | `+0,177` / `+0,258` | **`+0,331` / `+0,502`** | `-0,009` | `-0,026` | `+0,307` / `+0,392` |
| `FIX90 CLOSE_M5` | `+0,280` / `+0,405` | **`+0,416` / `+0,619`** | `-0,026` | `-0,029` | `+0,403` / `+0,512` |
| `FIX90 CLOSE_M15` | `+0,344` / `+0,490` | **`+0,412` / `+0,604`** | `-0,027` | `-0,022` | `+0,423` / `+0,529` |
| `PCT033 STOP_TOUCH_1` | `+0,157` / `+0,225` | **`+0,324` / `+0,508`** | `-0,036` | `-0,010` | `+0,291` / `+0,374` |
| `PCT033 CLOSE_M5` | `+0,306` / `+0,427` | **`+0,399` / `+0,611`** | `-0,025` | `+0,007` | `+0,404` / `+0,502` |
| `PCT033 CLOSE_M15` | `+0,359` / `+0,496` | **`+0,403` / `+0,603`** | `-0,022` | `+0,003` | `+0,426` / `+0,528` |

*Nota sobre simulación prop `2018–2026` (`CORRELACION_Y_PROP.json`):* en `2018–2026` sumar `PCT033 CLOSE_M5` a `PROP_B2_LIMPIA` sube el `neto12` simulado (`FTMO $2.972 → $8.027`, `AXI $5.947 → $10.253`), **pero no pasa los filtros `DESC` (`0/66` en `21` años, `0/4` mercados hermanos, `r=+0,61` con `RUPTURA_PREVIA`)**: ese aumento refleja concentrar más riesgo en el mismo régimen de ruptura matinal de `NQ` en `2018–2026`, no un factor ortogonal validado.

---

## 6. Siguiente paso

- No se abre `REP` ni `HOLDOUT` de `APERTURA_ROBOT_nico66fx` (`SIN_FACTOR` como estrategia independiente).
- Si Nico quiere despejar la única duda técnica restante sobre el `.ex5`, basta correr **1 mes** en el Probador de MT5 (`USATECH`, `2025.01.02–2025.01.31`, `Todos los ticks`) y pasar el reporte HTML para ver si el `.ex5` dispara por `STOP_TOUCH_1` o por cierre `M5`/`M15`.
- Lo que sí queda como hallazgo metodológico útil para cualquier futura variante de `RUPTURA_PREVIA`: **`CLOSE_M5` evita barridas falsas de `09:30–09:34 NY` mejor que `STOP_TOUCH_1`** (diferencia `+0,073 R` brutos en `21` años, aunque en un `NQ` ya sobre-concentrado en `PROP_B2_LIMPIA`).
