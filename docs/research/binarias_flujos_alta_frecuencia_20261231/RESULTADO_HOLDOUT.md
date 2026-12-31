# Resultado HOLDOUT: `binarias_flujos_alta_frecuencia_20261231` (`M2_WMR_DAILY_PREFIX`)

Estado: `RESULTADO_HOLDOUT` — **Veredicto preregistrado: `CONFIRMA_HOLDOUT` (`PISTA_VIVA`)**
Fecha: `2026-12-31`
Partición evaluada: **SOLO `A5 == "HOLDOUT"`** (`< 2026-09-30T22:00:00Z`; `DESC + REP + HOLDOUT` estrictamente previos únicamente para calentamiento causal `shift(1)` del umbral rodante `p75`). **Cero `HOLDOUT_SELLADO` (`>= 2026-10-01`).**
Autorización explícita: Nico (`2026-12-31`, chat: *"autorizo abrir el holdout"*).
Ejecución: Colab (`edgelab-wmrhd`, `374,4 s`, `0` sesiones residuales) — [colab_wmr_daily_prefix_holdout.py](colab_wmr_daily_prefix_holdout.py) · [RESULTADO_HOLDOUT.json](RESULTADO_HOLDOUT.json) · [PREREGISTRO_HOLDOUT.md](PREREGISTRO_HOLDOUT.md).

---

## 1. Evaluación contra la regla congelada

| Criterio preregistrado | Umbral | Resultado `HOLDOUT` (`BASKET_L60_H300_FADE`) | Estado |
|---|---:|---:|---|
| `EV_80` (`tie = refund`) | `>= +6,0 %` | **`+6,29 %`** (`n = 626`, `370` días) | **PASA** |
| `t_cl_ev80` (1 cola, por día) | `>= +1,65` (`p <= 0,05`) | **`+1,886`** (`p = 0,02966`) | **PASA** |
| Pares con `EV_80 > 0` | `>= 4/5` | **`4/5`** (`-4,13 %` a `+15,95 %`) | **PASA** |
| Brecha `WR_FADE − WR_PLC14UK` | `>= +6,0 pp` | **`+6,72 pp`** (`58,79 % − 52,07 %`) | **PASA** |

**Veredicto estricto:** **`CONFIRMA_HOLDOUT`** (`PISTA_VIVA`, **4/4 criterios congelados** cumplidos en lectura única).

---

## 2. Resultado primario por par (`L60`, `H300`, `16:01:00 → 16:06:00 UK`, `FADE_PREFIX`)

| Celda | `n (días)` | `W/L/T` | `WR` | `p_BE` (`ref` / `lose`) | `EV_75` | `EV_80` (`t_cl`) | `EV_85` | `EV_90` (`t_cl`) | Spot `raw` | Spot `$5/L` | Spot `cons` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`BASKET_L60_H300_FADE`** | `626 (370)` | `368/255/3` | **`58,79 %`** | **`69,29 %`** / `70,11 %` | **`+3,35 %`** | **`+6,29 %` (`+1,89`)** | **`+9,23 %`** | **`+12,17 %` (`+3,13`, `p=0,00087`)** | `+0,16 bp` | `-0,29 bp` | `-0,83 bp` |
| `EURUSD` | `153 (153)` | `98/54/1` | **`64,05 %`** | `55,10 %` / `56,12 %` | `+12,75 %` | **`+15,95 %` (`+2,29`)** | `+19,15 %` | **`+22,35 %` (`+3,04`, `p=0,00118`)** | `+0,85 bp` | `+0,40 bp` | `-0,08 bp` |
| `EURGBP` | `65 (65)` | `39/26/0` | **`60,00 %`** | `66,67 %` / `66,67 %` | `+5,00 %` | `+8,00 %` (`+0,73`) | `+11,00 %` | `+14,00 %` (`+1,20`) | `-0,02 bp` | `-0,47 bp` | `-0,82 bp` |
| `USDJPY` | `196 (196)` | `115/80/1` | **`58,67 %`** | `69,57 %` / `70,43 %` | `+3,19 %` | `+6,12 %` (`+0,97`) | `+9,06 %` | **`+11,99 %` (`+1,80`, `p=0,03625`)** | `+0,11 bp` | `-0,34 bp` | `-0,79 bp` |
| `GBPUSD` | `149 (149)` | `83/66/0` | `55,70 %` | `79,52 %` / `79,52 %` | `-2,52 %` | `+0,27 %` (`+0,04`) | `+3,05 %` | `+5,84 %` (`+0,75`) | `-0,13 bp` | `-0,58 bp` | `-1,12 bp` |
| `GBPJPY` | `63 (63)` | `33/29/1` | `52,38 %` | `87,88 %` / `90,91 %` | `-6,75 %` | `-4,13 %` (`-0,36`) | `-1,51 %` | `+1,11 %` (`+0,09`) | `-0,48 bp` | `-0,93 bp` | `-2,07 bp` |

- Penalización `tie = loss` en canasta: `EV_80 = +5,81 %`, `EV_90 = +11,69 %` (sólo `0,48 %` empates).
- **Spot FX lineal:** **NO operable** (`raw +0,16 bp`, `$5/L -0,29 bp`, `cons -0,83 bp`, `spr_in 0,44 bp` + `spr_out 0,49 bp`). Es estrictamente una estrategia de **binarias `5 min`**.

---

## 3. Controles y diagnósticos (canasta `5` pares)

| Celda | `n (días)` | `WR` | `p_BE_ref` | `EV_80` (`t_cl`) | `EV_90` (`t_cl`) | Spot `raw` | Lectura |
|---|---:|---:|---:|---:|---:|---:|---|
| **`FADE L60 H300` (primaria)** | `626 (370)` | **`58,79 %`** | **`69,29 %`** | **`+6,29 %` (`+1,89`)** | **`+12,17 %` (`+3,13`)** | `+0,16 bp` | Edge sostenido en `16:01→16:06 UK` |
| `WEAK <= p75` (`L60 H300`) | `1.726 (654)` | `51,51 %` | `93,14 %` | `-6,77 %` (`-1,83`) | `-1,62 %` (`+0,26`) | `-0,33 bp` | El filtro causal `> p75` aporta `+7,28 pp` |
| `PLC14UK` (`14:01→14:06 UK`) | `603 (338)` | `52,07 %` | `91,40 %` | `-5,94 %` (`-1,81`) | `-0,73 %` (`-0,60`) | `-0,06 bp` | Placebo muerto (`-6,72 pp` debajo del fix) |
| `FADE L60 H900` (`15 min`, Deriv) | `626 (370)` | `55,91 %` | `78,29 %` | `+0,96 %` (`+0,41`) | `+6,55 %` (`+1,65`) | `-0,24 bp` | Se diluye a `15 min` (Deriv sigue sin ser viable) |
| `FADE L5 H300` (`5 s` lat.) | `626 (370)` | `56,87 %` | `75,28 %` | `+2,68 %` (`+0,87`) | `+8,37 %` (`+2,11`) | `-0,10 bp` | Esperar `60 s` post-fix (`16:01`) sigue sumando `+1,92 pp` |

---

## 4. Desglose anual en `HOLDOUT` (`BASKET_L60_H300_FADE`)

| Año | `n (días)` | `W/L/T` | `WR` | `EV_80` | `t_cl_ev80` | Spot `raw` |
|---|---:|---:|---:|---:|---:|---:|
| `2016` | `21 (21)` | `10/11/0` | `47,62 %` | `-14,29 %` | `-0,71` | `-2,05 bp` |
| `2017` | `14 (14)` | `8/6/0` | `57,14 %` | `+2,86 %` | `+0,12` | `+1,52 bp` |
| `2018` | `52 (37)` | `29/23/0` | `55,77 %` | `+0,38 %` | `+0,51` | `+0,08 bp` |
| `2019` | `41 (29)` | `31/10/0` | **`75,61 %`** | **`+36,10 %`** | `+3,49` | `+0,82 bp` |
| `2020` | `56 (37)` | `39/17/0` | **`69,64 %`** | **`+25,36 %`** | `+1,31` | `+0,64 bp` |
| `2021` | `40 (26)` | `30/10/0` | **`75,00 %`** | **`+35,00 %`** | `+2,33` | `+1,54 bp` |
| `2022` | `54 (34)` | `27/27/0` | `50,00 %` | `-10,00 %` | `-0,26` | `-0,41 bp` |
| `2023` | `67 (36)` | `51/16/0` | **`76,12 %`** | **`+37,01 %`** | `+3,08` | `+1,71 bp` |
| `2024` | `94 (43)` | `45/49/0` | `47,87 %` | `-13,83 %` | `-1,22` | `-1,04 bp` |
| `2025` | `92 (50)` | `46/46/0` | `50,00 %` | `-10,00 %` | `-0,80` | `-0,79 bp` |
| `2026` | `95 (43)` | `52/40/3` | `54,74 %` | `+1,68 %` | `+0,27` | `+0,71 bp` |

- **`7/11` años positivos** en `EV_80`.
- **Lectura honesta de la varianza:** los años `2019–2021`, que habían dado negativo en `REP` (`WR 44,4 %–50,0 %`), dieron **`69,6 %–75,6 %` en `HOLDOUT`**; al revés, `2024–2025`, que fueron fuertes en `REP` (`WR 62,1 %–65,0 %`), dieron `47,9 %–50,0 %` en `HOLDOUT`. Esto descarta una "muerte estructural" en `2019–2021` y muestra **alta varianza muestral entre sub-fechas/meses**, motivo de sobra para no sobre-dimensionar stakes (Kelly conservador `<= 1 %`, cero martingala).

---

## 5. Comparativa `DESC → REP → HOLDOUT` (`2.346` operaciones totales)

| Partición | `n` | `WR` | `EV_80` | `EV_90` | Pares `EV_80 > 0` | `t_cl_ev80` |
|---|---:|---:|---:|---:|---:|---:|
| **`DESC` A5** | `1.312` | `62,6 %` | `+13,2 %` | `+19,4 %` | `5/5` | `+7,31` *(sobre `EV_90`)* |
| **`REP` A5** | `408` | `60,78 %` | `+9,90 %` | `+15,98 %` | `5/5` | `+2,387` |
| **`HOLDOUT` A5** | `626` | **`58,79 %`** | **`+6,29 %`** | **`+12,17 %`** | **`4/5`** | **`+1,886`** |

Por par (`EV_80`, `tie = refund`):
- **`EURUSD`:** `DESC +15,8 %` · `REP +4,81 %` · **`HOLDOUT +15,95 %`**
- **`EURGBP`:** `DESC +13,1 %` · `REP +12,50 %` · **`HOLDOUT +8,00 %`**
- **`USDJPY`:** `DESC +19,0 %` · `REP +11,83 %` · **`HOLDOUT +6,12 %`**
- `GBPUSD`: `DESC +4,7 %` · `REP +10,38 %` · `HOLDOUT +0,27 %`
- `GBPJPY`: `DESC +9,4 %` · `REP +13,68 %` · `HOLDOUT -4,13 %`

**Encogimiento esperado y sano:** `WR 62,6 % → 60,78 % → 58,79 %` (`~1,9 pp` por partición), manteniendo **`EV_80 > +6 %` y `EV_90 > +12 %`** en las tres particiones independientes.

---

## 6. Paso siguiente (operación real y límites)

1. **Foco operativo:** priorizar **`EURUSD`, `USDJPY` y `EURGBP`** (`+6,12 %` a `+15,95 %` en `EV_80` en `HOLDOUT`, positivos en las 3 particiones).
2. **Auditoría en vivo antes de arriesgar capital real:** registrar **`10–20` sesiones** a las `16:00:30–16:01:00 UK` en **Quotex / Pocket Option / IQ Option (`Binary`, `tie = refund`, NO `Digital`)** verificando:
   - payout real **`>= 80 %`** en FX real (no OTC) para expiración `5 min`,
   - alineación de cierre del feed del broker vs Dukascopy (`16:01 → 16:06 UK`),
   - ausencia de bloqueo/retraso de strike en el minuto exacto del fix,
   - riesgo de contraparte/retiro y recorte de payout por cuenta ganadora.
3. **Tamaño:** stake conservador **`<= 1 %`**, **sin martingala** (por la varianza mensual/anual observada entre `REP` y `HOLDOUT`).
4. **`HOLDOUT_SELLADO` (`>= 2026-10-01`) permanece sellado (`0` lecturas).**
