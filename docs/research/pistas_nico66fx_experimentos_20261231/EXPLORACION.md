# Exploración: `pistas_nico66fx_experimentos_20261231`

Estado: `EXPLORACION` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Archivos: [IDEAS.md](IDEAS.md) · [correr_t1_axi_y_t3_maxsl_desc.py](correr_t1_axi_y_t3_maxsl_desc.py) · [RESULTADOS_T1_T3_LOCAL.json](RESULTADOS_T1_T3_LOCAL.json) · [colab_pistas_nico66fx_desc.py](colab_pistas_nico66fx_desc.py) · [RESULTADOS_T2_COLAB.json](RESULTADOS_T2_COLAB.json).

---

## Resumen ejecutivo (3 pistas)

| Pista | Hipótesis (`nico66fx.com`) | Veredicto `DESC` | Implicación práctica |
|---|---|---|---|
| **1. `Axi Select`** | Vehículo sin fee de challenge ni DLL retail mejora EV de las patas limpias | **`PALANCA_DE_DISENO` positiva** | **`AXI_SELECT_ACCEL_100K` duplica `neto12` y `P12` vs `FTMO`** (`PROP_B2_LIMPIA`: `+$5.947`, `P12 88,7 %` vs `+$2.972`, `44,5 %`), sujeto a `Edge Score >= 60/70` y riesgo real `-7 %` en equity espejo propio |
| **2. `DAX XETRA` + `HELIOS H1` (`L/S`)** | Subastas XETRA + reglas H1 `Pullback` / `Range-Exp` / `Close-Fade` en `4/5` mercados `M1` Dukascopy (`bid/ask` real) | **`DESCARTA` (`0/42` sobrevivientes `max_null`)** | `L/S` confirma baja correlación (`-0,07` a `+0,03`), **pero cero edge neto** (`q95=2,957`, mejor `t_cl_bps=+0,889`). No replicar `HELIOS` ni subastas XETRA con estas reglas |
| **3. Tope Max-SL (`RAW NASDAQ`)** | Recortar trades con stop `R_puntos` extremo mejora Sharpe/cola en `ORB_NQ` y `RUPTURA_PREVIA` | **`NO_CONCLUYENTE` / ruido** | `ORB_NQ`: `LOYO +0,140 R` vs `RAW +0,128 R` (`p_placebo >= 0,077`, prop `-$575` vs `-$573`). `RUPTURA_PREVIA`: `LOYO +0,339 R` vs `RAW +0,342 R` (`p_placebo >= 0,341`; `k=1,50` recorta `neto12` prop de `+$741` a `+$232`) |

> **Conclusión sobre `nico66fx.com`:** la ventaja *estructural* observable que sí sobrevive en EdgeLab no es una fórmula secreta de `HELIOS` H1 ni un tope de SL en Nasdaq, sino el **vehículo `Axi Select`** (si se cumple el `Edge Score` y se acepta arriesgar equity espejo propio). `HELIOS` en `4/5` mercados dio cero señal sobre `M1` real.

---

## Pista 1 — `Axi Select` vs `FTMO_DOS_PASOS` (`DESC` A5, `4.000` caminos `--estres-vivo`)

Se agregaron `AXI_SELECT_INCUBATION_20K` (`40 %` reparto, `-7 %` DD máx., `\$0` fee) y `AXI_SELECT_ACCEL_100K` (`50 %` reparto, `-7 %` DD máx., `\$0` fee) a [cuentas_saldo_fijo.json](../../../config/propfirms/cuentas_saldo_fijo.json).

| Canasta (`Sh 1x`) | Plan | `BASE_05X neto12` (`P12`) | `SLIP_X2 neto12` (`evals24`) | `SLIP_LAT neto12` | `meses 1er ret.` | Veredicto estrés |
|---|---|---:|---:|---:|---:|---|
| **`PROP_B2_LIMPIA`** (`+1,954`) | `FTMO_DOS_PASOS` | `+$2.972` (`44,5 %`) | `+$1.425` (`2,23`) | `-$468` | `11,1 m` | `FRAGIL_A_SLIPPAGE` |
| **`PROP_B2_LIMPIA`** (`+1,954`) | `AXI_INCUB_20K` | `+$951` (`88,7 %`) | `+$735` (`3,84`) | `+$385` | `4,8 m` | `ROBUSTA_A_COLAS` |
| **`PROP_B2_LIMPIA`** (`+1,954`) | **`AXI_ACCEL_100K`** | **`+$5.947` (`88,7 %`)** | **`+$4.594` (`3,84`)** | **`+$2.404`** | **`4,8 m`** | **`ROBUSTA_A_COLAS`** |
| `PROP_PROPIAS_NQ` (`+1,694`) | `FTMO_DOS_PASOS` | `+$1.852` (`35,8 %`) | `+$637` (`2,06`) | `-$780` | `12,2 m` | `FRAGIL_A_SLIPPAGE` |
| `PROP_PROPIAS_NQ` (`+1,694`) | **`AXI_ACCEL_100K`** | **`+$4.888` (`84,2 %`)** | **`+$3.679` (`3,55`)** | **`+$1.746`** | **`5,4 m`** | **`ROBUSTA_A_COLAS`** |
| `ORO_MADRUGADA_SOLA` (`+1,052`) | `FTMO_DOS_PASOS` | `-$580` (`0,0 %`) | `-$591` (`1,11`) | `-$687` | `21,6 m` | `ROBUSTA_A_COLAS` |
| `ORO_MADRUGADA_SOLA` (`+1,052`) | `AXI_ACCEL_100K` | `+$107` (`9,8 %`) | `+$50` (`1,33`) | `+$2` | `15,7 m` | `ROBUSTA_A_COLAS` |
| `PRIMA_QQQ_SOLA` (`+0,859`) | `FTMO_DOS_PASOS` | `+$799` (`26,0 %`) | `-$2.144` (`10,37`) | `-$2.934` | `13,0 m` | `VULNERABLE_A_BREACH_NOTICIA` |
| `PRIMA_QQQ_SOLA` (`+0,859`) | `AXI_ACCEL_100K` | `+$4.160` (`77,6 %`) | `+$3.363` (`7,47`) | `+$1.743` | `6,3 m` | `VULNERABLE_A_BREACH_NOTICIA` |
| `SWING_DIVERSIFICADA_LIMPIA` (`+1,125`) | `FTMO_DOS_PASOS` | `+$119` (`16,9 %`) | `-$1.008` (`3,98`) | `-$1.502` | `15,0 m` | `VULNERABLE_A_BREACH_NOTICIA` |
| `SWING_DIVERSIFICADA_LIMPIA` (`+1,125`) | `AXI_ACCEL_100K` | `+$2.877` (`73,6 %`) | `+$2.104` (`5,14`) | `+$969` | `6,9 m` | `VULNERABLE_A_BREACH_NOTICIA` |

- **Salvedades críticas del modelo:** `Axi Select` exige **cuenta real propia espejo** (`\$1.000–\$2.000` en `Seed/Incubation/Acceleration`), por lo que la simulación con `fee = \$0` **NO** contabiliza la pérdida real de `-7 %` sobre ese capital propio en cada cuarentena (`evals24 = 2,73`–`3,84`), ni el filtro propietario `Edge Score >= 60/70` para escalar. Aun así, eliminar la trampa del fee de challenge + DLL retail transforma la relación riesgo/recompensa de `PROP_B2_LIMPIA` (`+$5.947` vs `+$2.972` y sobrevive `SLIP_LAT` en `+$2.404` vs `-$468`).

---

## Pista 2 — `DAX XETRA` + `HELIOS H1` `L/S` (`4/5` mercados `M1` Dukascopy, Colab `49,9 s`)

- **Cobertura `DESC` A5:** `DEUIDXEUR` (`3,26M` velas, `1.593 d`), `BRENT` (`3,37M`, `1.597 d`), `EURUSD` (`3,91M`, `1.610 d`), `GBPJPY` (`3,92M`, `1.610 d`).
  - **Omisión explícita:** `XAUUSD` no apareció en la primera página (22 archivos) de `kaggle datasets files nicolasbuttaro/edgelab-dukascopy-m1-20261222`, por lo que `HELIOS` corrió sobre **4/5 mercados** (suficiente para evaluar la familia; queda como addendum opcional si se desea sumar `XAUUSD` con `--page-size 100` o `edgelab-dukascopy-xauusd-ticks-m1`).
- **Sanidad de reloj `DAX` (`F-DATO-M1DK-RELOJ-DAX-UTC`):** `range_bps_0600_cet = 1,734 bp`, **`range_bps_0900_cet = 8,669 bp`** (`5,0×`), `range_bps_1530_cet = 6,193 bp`. **PASA.**
- **Multiplicidad (`10.000` perms `sign-flip` agrupadas por día, `K = 42` celdas, `1.600` días):** `mean_max = 2,075`, **`q95_max_null = 2,957`**, `q99_max_null = 3,454` → **`0/42` sobrevivientes**.
- **Correlación diaria `Long` vs `Short`:** `PB = -0,074`, `RE12 = -0,010`, `SC_FADE = +0,029`. (Confirma que `L` y `S` están descorrelacionados, pero **ambas patas pierden o empatan**.)

### Mejores celdas primarias (`Top 8` de `42`) y agregados `HELIOS`

| Celda | `n (días)` | `WR` | `gross bp` | `cost bp` | `net bp` | `r_net` | `PF` | `t_cl_bps` (`p`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `T2B_DEUIDXEUR_SC_FADE_LONG` | `453 (417)` | `52,32 %` | `+2,61` | `1,61` | `+1,01` | `-0,017 R` | `1,05` | `+0,889 (0,187)` |
| `T2B_GBPJPY_SC_FADE_LONG` | `457 (426)` | `50,55 %` | `+1,90` | `0,94` | `+0,95` | `+0,010 R` | `1,11` | `+0,886 (0,188)` |
| `T2A_DAX_OPEN_ABS_FADE_TO_1330` | `421 (421)` | `49,41 %` | `+3,73` | `0,95` | `+2,78` | `+0,056 R` | `1,11` | `+0,699 (0,242)` |
| `T2B_EURUSD_SC_FADE_LONG` | `553 (516)` | `53,35 %` | `+0,85` | `0,23` | `+0,62` | `+0,023 R` | `1,10` | `+0,668 (0,252)` |
| `T2A_DAX_XETRA_CLS_FADE_TO_1830` | `411 (411)` | `49,64 %` | `+0,76` | `1,31` | `-0,55` | `-0,011 R` | `0,95` | `-0,301 (0,618)` |
| `T2A_DAX_XETRA_CLS_CONT_TO_2000` | `410 (410)` | `52,20 %` | `+0,83` | `1,31` | `-0,48` | `-0,010 R` | `0,97` | `-0,157 (0,562)` |
| `T2B_HELIOS_5L5S_SC_FADE` | `3.790 (1.462)` | `47,81 %` | `+3,16` | `2,37` | `+0,79` | `-0,024 R` | `1,04` | `+0,175 (0,430)` |
| `T2B_HELIOS_5L5S_PB` | `17.093 (1.600)` | `40,98 %` | `-1,36` | `1,52` | `-2,88` | `-0,061 R` | `0,90` | `-3,727 (1,000)` |
| `T2B_HELIOS_5L5S_RE12` | `7.726 (1.591)` | `33,29 %` | `-1,04` | `1,62` | `-2,66` | `-0,081 R` | `0,86` | `-4,187 (1,000)` |
| `T2B_HELIOS_ALL_5L5S` | `28.609 (1.600)` | `39,81 %` | `-0,67` | `1,66` | `-2,33` | `-0,062 R` | `0,90` | `-4,505 (1,000)` |

- **Controles DAX:** `PLC1500` y `PLC1200` oscilan entre `-4,7 bp` y `+2,8 bp` (`t_cl_bps` máx `+1,067`), indistinguibles de las subastas XETRA (`09:00` y `17:30 CET`).

---

## Pista 3 — Tope de SL máximo (`RAW NASDAQ`) sobre `ORB_NQ` y `RUPTURA_PREVIA`

> **Corrección crítica de auditoría aplicada antes de cerrar:** en los `.csv.gz` de `docs/estrategias/`, la columna `stop` es **booleana (`True`/`False` = si tocó el stop, EX-POST)**, no la distancia del stop en puntos. Se reemplazó por **`R_puntos`** (distancia ex-ante de riesgo en puntos, validada con `assert` no-booleano y `> 0`) y `stop_ratio = R_puntos / rolling_60_median_R_puntos` (`shift(1)` estricto). Nota secundaria: el bloque diagnóstico `por_q_stop_over_u` usó `.iloc[-1]` como corte único; la evaluación causal válida es `por_k_stop_ratio` + `LOYO` + `placebo`.

| Estrategia (`n DESC`) | Variante | `n` (`keep %`) | `R_neto` medio | `Suma R` | `Sh est.` | `diff_r` vs `RAW` (`p_placebo`) | `FTMO BASE / X2` (`neto12`) |
|---|---|---:|---:|---:|---:|---:|---:|
| **`ORB_NQ`** (`729`) | `RAW` | `729 (100 %)` | `+0,1275 R` | `+92,97` | `1,829` | — | `-$573 / -$591` |
| `ORB_NQ` | `k = 1,50` | `599 (82,2 %)` | `+0,1338 R` | `+80,15` | `1,741` | `+0,0063 (0,329)` | `-$578 / -$589` |
| `ORB_NQ` | `k = 1,75` | `659 (90,4 %)` | `+0,1403 R` | `+92,48` | `1,890` | `+0,0128 (0,077)` | — |
| `ORB_NQ` | **`LOYO` OOS** | `659 (90,4 %)` | **`+0,1403 R`** | `+92,48` | **`1,890`** | *(elige `k=1,75` en `9/9` años)* | `-$575 / -$589` |
| **`RUPTURA_PREVIA`** (`410`) | `RAW` | `410 (100 %)` | **`+0,3416 R`** | **`+140,04`** | **`1,498`** | — | **`+$741 / +$231`** |
| `RUPTURA_PREVIA` | `k = 1,50` | `332 (81,0 %)` | `+0,3397 R` | `+112,77` | `1,341` | `-0,0019 (0,509)` | `+$232 / -$134` |
| `RUPTURA_PREVIA` | `k = 1,75` | `361 (88,0 %)` | `+0,3602 R` | `+130,05` | `1,461` | `+0,0187 (0,341)` | — |
| `RUPTURA_PREVIA` | **`LOYO` OOS** | `385 (93,9 %)` | `+0,3387 R` | `+130,39` | `1,443` | *(elige `RAW` en `6/7` años)* | `+$588 / +$109` |

- **Lectura:** en `ORB_NQ` hay un leve guiño en `k = 1,75` (`+0,0128 R`, `p_placebo = 0,077`), pero **no mueve `neto12` en prop** (`-$575` vs `-$573`) ni alcanza significancia al 5 %. En `RUPTURA_PREVIA` **el cap estorba**: `RAW` gana en `6/7` años y en prop `+$741` vs `+$232` (`k=1,50`). No se recomienda agregar cap de `R_puntos` a ninguna de las dos.
