# Resultado REP: `binarias_flujos_alta_frecuencia_20261231` (`M2_WMR_DAILY_PREFIX`)

Estado: `RESULTADO_REP` — **Veredicto preregistrado: `CONFIRMA_REP` (`PISTA_VIVA`)**
Fecha: `2026-12-31`
Partición evaluada: **SOLO `A5 == "REP"`** (`< 2026-09-30T22:00:00Z`; `DESC` únicamente para calentamiento causal `shift(1)` del umbral rodante `p75`). **Cero `HOLDOUT` A5, cero `HOLDOUT_SELLADO` (`>= 2026-10-01`).**
Ejecución: Colab (`edgelab-wmrrep`, `410,5 s`, `0` sesiones residuales) — [colab_wmr_daily_prefix_rep.py](colab_wmr_daily_prefix_rep.py) · [RESULTADO_REP.json](RESULTADO_REP.json) · [PREREGISTRO_REP.md](PREREGISTRO_REP.md).

---

## 1. Evaluación contra la regla congelada

| Criterio preregistrado | Umbral | Resultado `REP` (`BASKET_L60_H300_FADE`) | Estado |
|---|---:|---:|---|
| `EV_80` (`tie = refund`) | `>= +6,0 %` | **`+9,90 %`** (`n = 408`, `242` días) | **PASA** |
| `t_cl_ev80` (1 cola, por día) | `>= +1,65` (`p <= 0,05`) | **`+2,387`** (`p = 0,00849`) | **PASA** |
| Pares con `EV_80 > 0` | `>= 4/5` | **`5/5`** (`+4,81 %` a `+13,68 %`) | **PASA** |
| Brecha `WR_FADE − WR_PLC14UK` | `>= +6,0 pp` | **`+7,34 pp`** (`60,78 % − 53,44 %`) | **PASA** |

**Veredicto estricto:** **`CONFIRMA_REP`** (`PISTA_VIVA`). No se abre `HOLDOUT` A5 hasta autorización explícita de Nico.

---

## 2. Resultado primario por par (`L60`, `H300`, `16:01:00 → 16:06:00 UK`, `FADE_PREFIX`)

| Celda | `n` (`días`) | `W/L/T` | `WR` | `p_BE` (`ref` / `lose`) | `EV_75` | `EV_80` (`t_cl`) | `EV_85` | `EV_90` (`t_cl`) | Spot `raw` | Spot `$5/L` | Spot `cons` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`BASKET_L60_H300_FADE`** | `408 (242)` | `248/158/2` | **`60,78 %`** | **`63,71 %`** / `64,52 %` | **`+6,86 %`** | **`+9,90 %` (`+2,39`)** | **`+12,94 %`** | **`+15,98 %` (`+3,42`, `p=0,0003`)** | `+0,21 bp` | `-0,25 bp` | `-0,73 bp` |
| `USDJPY` | `120 (120)` | `74/45/1` | `61,67 %` | `60,81 %` / `62,16 %` | `+8,75 %` | `+11,83 %` (`+1,49`) | `+14,92 %` | `+18,00 %` (`+2,14`, `p=0,016`) | `+0,38 bp` | `-0,07 bp` | `-0,51 bp` |
| `EURUSD` | `104 (104)` | `60/43/1` | `57,69 %` | `71,67 %` / `73,33 %` | `+1,92 %` | `+4,81 %` (`+0,55`) | `+7,69 %` | `+10,58 %` (`+1,15`) | `+0,09 bp` | `-0,36 bp` | `-0,84 bp` |
| `EURGBP` | `40 (40)` | `25/15/0` | `62,50 %` | `60,00 %` / `60,00 %` | `+9,38 %` | `+12,50 %` (`+0,90`) | `+15,62 %` | `+18,75 %` (`+1,27`) | `-0,49 bp` | `-0,94 bp` | `-1,19 bp` |
| `GBPJPY` | `38 (38)` | `24/14/0` | `63,16 %` | `58,33 %` / `58,33 %` | `+10,53 %` | `+13,68 %` (`+0,96`) | `+16,84 %` | `+20,00 %` (`+1,33`) | `-0,04 bp` | `-0,49 bp` | `-1,46 bp` |
| `GBPUSD` | `106 (106)` | `65/41/0` | `61,32 %` | `63,08 %` / `63,08 %` | `+7,31 %` | `+10,38 %` (`+1,21`) | `+13,44 %` | `+16,51 %` (`+1,83`, `p=0,034`) | `+0,47 bp` | `+0,02 bp` | `-0,44 bp` |

- Penalización `tie = loss` en canasta: `EV_80 = +9,41 %`, `EV_90 = +15,49 %` (sólo `0,49 %` empates).
- **Retención respecto de `DESC`:** `WR 62,6 % → 60,78 %` (`-1,8 pp`), `EV_80 +13,2 % → +9,90 %` (`75 %` retención).
- **Spot FX lineal:** **NO operable** (`raw +0,21 bp`, `$5/L -0,25 bp`, `cons -0,73 bp`, `spr_in 0,49 bp` + `spr_out 0,56 bp`). Es estrictamente una estrategia de **binarias `5 min`**.

---

## 3. Controles y diagnósticos (canasta `5` pares)

| Celda | `n (días)` | `WR` | `p_BE_ref` | `EV_80` (`t_cl`) | `EV_90` (`t_cl`) | Spot `raw` | Lectura |
|---|---:|---:|---:|---:|---:|---:|---|
| **`FADE L60 H300` (primaria)** | `408 (242)` | **`60,78 %`** | **`63,71 %`** | **`+9,90 %` (`+2,39`)** | **`+15,98 %` (`+3,42`)** | `+0,21 bp` | Edge concentrado en `16:01→16:06 UK` |
| `WEAK <= p75` (`L60 H300`) | `1.181 (438)` | `55,04 %` | `80,62 %` | `-0,34 %` (`+1,45`) | `+5,17 %` (`+3,12`) | `-0,05 bp` | Confirma que el filtro causal `> p75` aporta `+5,7 pp` |
| `PLC14UK` (`14:01→14:06 UK`) | `378 (222)` | `53,44 %` | `86,63 %` | `-3,54 %` (`-1,16`) | `+1,80 %` (`-0,19`) | `-0,43 bp` | Placebo muerto (`-7,34 pp` debajo del fix) |
| `FADE L60 H900` (`15 min`, Deriv) | `408 (242)` | `55,88 %` | `78,95 %` | `+0,59 %` (`+0,37`) | `+6,18 %` (`+1,37`) | `-0,04 bp` | Se diluye a `15 min` (no sirve en Deriv) |
| `FADE L5 H300` (`5 s` lat.) | `408 (242)` | `56,37 %` | `77,39 %` | `+1,47 %` (`+0,70`) | `+7,11 %` (`+1,70`) | `-0,28 bp` | Esperar `60 s` post-fix (`16:01`) es clave |

---

## 4. Desglose anual en `REP` (`BASKET_L60_H300_FADE`)

| Año | `n (días)` | `W/L/T` | `WR` | `EV_80` | `t_cl_ev80` | Spot `raw` |
|---|---:|---:|---:|---:|---:|---:|
| `2016` | `13 (13)` | `11/2/0` | `84,62 %` | `+52,31 %` | `+2,79` | `+2,85 bp` |
| `2017` | `9 (9)` | `6/3/0` | `66,67 %` | `+20,00 %` | `+0,67` | `-0,41 bp` |
| `2018` | `27 (20)` | `20/7/0` | `74,07 %` | `+33,33 %` | `+1,71` | `+1,56 bp` |
| `2019` | `49 (32)` | `22/26/1` | `44,90 %` | `-17,14 %` | `-1,01` | `-1,55 bp` |
| `2020` | `36 (22)` | `16/19/1` | `44,44 %` | `-17,22 %` | `-0,79` | `-0,34 bp` |
| `2021` | `32 (22)` | `16/16/0` | `50,00 %` | `-10,00 %` | `-0,34` | `-0,49 bp` |
| `2022` | `43 (29)` | `31/12/0` | `72,09 %` | `+29,77 %` | `+1,68` | `+2,67 bp` |
| `2023` | `54 (29)` | `31/23/0` | `57,41 %` | `+3,33 %` | `+0,61` | `-0,22 bp` |
| `2024` | `58 (26)` | `36/22/0` | `62,07 %` | `+11,72 %` | `+0,45` | `+0,07 bp` |
| `2025` | `40 (20)` | `26/14/0` | `65,00 %` | `+17,00 %` | `+1,85` | `-1,28 bp` |
| `2026` | `47 (20)` | `33/14/0` | `70,21 %` | `+26,38 %` | `+2,05` | `+1,20 bp` |

- **`8/11` años positivos** en `EV_80`, incluyendo **`5/5` consecutivos en `2022–2026`**.
- **Riesgo de régimen real:** bloque negativo de **3 años consecutivos (`2019–2021`, `WR 44–50 %`)**, consistente con `WMR_1600UK EOM` — conviene tener en cuenta varianza prolongada al dimensionar stake (ej. Fracción de Kelly muy conservadora `<= 1 %`).

---

## 5. Viabilidad de broker y payout a las `16:01 → 16:06 UK`

La ventana **`16:01 → 16:06 UK`** (`11:01 ET` / `13:01 ART` en invierno, `12:01 ART` en verano) **NO** es sesión asiática delgada: cae en pleno **solape Londres–Nueva York** (pico de liquidez FX global). Además, en `REP` el breakeven de la canasta bajó a **`p_BE = 63,71 %`** (`58,3 %–63,1 %` en `4/5` pares; `71,67 %` en `EURUSD`), por lo que **incluso un payout real de `75 %` deja `EV = +6,86 %`**.

| Plataforma | ¿Operable `5 m` FX real desde AR? | Payout típico en solape LDN–NY | Riesgo operativo clave |
|---|---|---|---|
| **Quotex** (FX real, NO OTC) | **Sí** (`5+ min`) | `80–92 %` (captura de Nico mostró `EUR/GBP` y `GBP/USD` a **`90 %`** en `5+ min`) | Offshore; puede recortar payout dinámicamente o limitar cuentas ganadoras repetitivas a hora fija |
| **Pocket Option** (FX real, NO OTC) | **Sí** (`5 min`) | `80–92 %` en majors durante solape | Offshore; riesgo de recorte de payout por par/hora, spread/feed propio vs Dukascopy y retiro |
| **IQ Option** (`Binary`, NO `Digital`) | **Sí** (`5 min`) | `78–88 %` en majors (`EURUSD`, `GBPUSD`, `USDJPY`, `EURGBP`) | Usar **Binary** (`tie = refund`), evitar **Digital** (`tie = loss`) y monitorear bloqueo de botón en minuto exacto |
| **Deriv** (`Rise/Fall`) | **NO** | — | `min_dur = 15 m` en FX real (`BROKER_AUDIT_LIVE.json`); a `15 m` (`H900`) `REP` cae a `WR 55,88 %` (`EV_80 = +0,59 %`, sin edge) |
| **Nadex / CME Event Contracts** | **NO** | — | No ofrecen binarias FX `5 m` del fix desde Argentina |
| **Spot FX prop / CFD lineal** | **NO** | — | `raw +0,21 bp`, `$5/L -0,25 bp`, `cons -0,73 bp` (el spread consume la reversión) |

**Recomendación práctica de ejecución antes de dinero real:**
1. Registrar manualmente durante `10` sesiones a las `16:00:30–16:01:00 UK` el payout real `5 min` no-OTC en Quotex / Pocket Option / IQ Option **y** verificar si el feed del broker marca el mismo lado que Dukascopy en el cierre `16:01 → 16:06 UK` (el riesgo real de binarias offshore no es `80 %` vs `90 %` sino **feed drift, payout throttling en hora del fix y riesgo de contraparte/retiro**).
2. No escalar con martingala ni stakes grandes: la racha `2019–2021` demuestra que el mecanismo puede enfriarse `2–3` años.

---

## 6. Próximo paso (requiere autorización de Nico)

- **`HOLDOUT` A5 de `M2_WMR_DAILY_PREFIX` permanece VIRGEN (`0` lecturas).** Si Nico autoriza abrirlo con la misma regla congelada y [encaje.py](../../../edgelab/research/encaje.py) en verde, se corre `PREREGISTRO_HOLDOUT.md` en Colab (~7 min, lectura única).
- **`HOLDOUT_SELLADO` (`>= 2026-10-01`) permanece sellado.**
