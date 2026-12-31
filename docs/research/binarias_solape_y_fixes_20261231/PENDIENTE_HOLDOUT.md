# Pendiente de decisión — `WMR_1600UK EOM` (`GBPUSD` + `EURUSD`)

Estado: `EJECUTADO` — lectura única de `HOLDOUT` A5 completada el `2026-12-31`; ver [RESULTADO_HOLDOUT.md](RESULTADO_HOLDOUT.md) y [RESULTADO_HOLDOUT.json](RESULTADO_HOLDOUT.json).
Fecha: `2026-12-31`
Evidencia previa: [PREREGISTRO_REP.md](PREREGISTRO_REP.md) · [RESULTADO_REP.md](RESULTADO_REP.md) · [RESULTADO_REP.json](RESULTADO_REP.json).

## 1. Resumen de lo ya medido (`DESC` y `REP` congelado)
- **Regla congelada:** `SHORT_FIX_1600` (`16:01:00 → 16:31:00 Europe/London`, `h = 1800 s`, `lat = 60 s`) en el último día hábil del mes (`EOM`).
- **Réplica en `REP` (`2018–2026-08`, `n = 18` días `EOM`, cero `HOLDOUT`):**
  - Veredicto estricto pre-registrado: **`NO_CONCLUYENTE`** (borde por `n = 18`: `t = +1,53` en `GBPUSD` y `+1,39` en la canasta vs umbral `1,65`).
  - **`GBPUSD`:** `WR = 72,2 %` (`13/18`), `EV_80 = +30,00 %` (`p = 0,0625`), `EV_90 = +37,22 %`, spot neto **`+3,31 bp`** (vs `DESC` `69,5 % / +25,1 %`). `0` años con `0/2` en `2018–2026`.
  - **Canasta `GBPUSD + EURUSD`:** `WR = 66,7 %` (`24/36`), `EV_80 = +20,00 %`, `EV_90 = +26,67 %`, spot neto **`+2,62 bp`** (`t = +1,70`).
  - **Control `lat = 5 s` (`16:00:05 → 16:30:05 UK`):** `BASKET` **`WR = 69,4 %`, `EV_80 = +25,00 %` (`t = +1,78`, `t_cl = +1,94`, `p = 0,0372`), spot neto `+3,11 bp` (`t = +2,10`)**.
  - **Controles negativos limpios:** `NON_EOM` (`n = 702`, `50,7 %`, `EV_80 = -8,58 %`, `-0,55 bp`) y `T-1 EOM` (`n = 36`, `41,7 %`, `EV_80 = -25,00 %`, `-2,12 bp`).

## 2. Prerrequisito operativo antes de abrir `HOLDOUT` A5 (`~27` días `EOM`, `2018–2026-09`)
1. **Binarias:** verificar en cuenta real (Quotex / IQ Option Binary — no Digital / Pocket Option) que el payout `>= 80 %` sigue habilitado entre `15:59` y `16:01 UK` en el último día hábil del mes.
2. **Alternativa Spot FX (sin riesgo de bloqueo de payout):** confirmar si conviene sumarla como pata mensual de bajo costo (`~0,4 bp` spread medio real en `EURUSD/GBPUSD`).

## 3. Sello activo
- **CERO lecturas de `HOLDOUT`** (`a5_meses(y)[m] == "HOLDOUT"` o fechas `>= 2026-10-01`) hasta recibir autorización explícita de Nico.
