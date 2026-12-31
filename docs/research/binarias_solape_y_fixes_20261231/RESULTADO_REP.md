# Resultado `REP` congelado — `WMR_1600UK EOM` (`GBPUSD` + `EURUSD`)

Estado: `RESULTADO_REP` (lectura única `A5 == "REP"`, `2018-01-01 .. 2026-09-30`, `time_utc_ns < 2026-09-30T22:00:00Z`; **cero `HOLDOUT`**).
Pre-registro: [PREREGISTRO_REP.md](PREREGISTRO_REP.md) (commit `73e00e43e`).
Script reproducible: [colab_wmr1600_eom_rep.py](colab_wmr1600_eom_rep.py) · Artefacto crudo: [RESULTADO_REP.json](RESULTADO_REP.json).

## 1. Veredicto pre-registrado: **`NO_CONCLUYENTE`** (borde de significancia por `n = 18` días)

Bajo la regla congelada **antes** de leer `REP` (`EV_80 >= +10 %`, `t_ev80 >= 1,65`, brecha `EOM − NON_EOM >= +10 pp`), ninguna de las dos primarias `lat = 60 s` cruzó `t >= 1,65` por muy poco (`t = +1,534`, `p = 0,0625` en `GBPUSD`; `t = +1,394`, `p = 0,0816` en la canasta `GBPUSD + EURUSD`), por lo que la etiqueta estricta es **`NO_CONCLUYENTE` / `EN_SEGUIMIENTO`** (no se mueve el arco).

Sin embargo, a diferencia de `A1_DN_EURJPY_GBPJPY` (`3 %` de retención en `REP`), **`WMR_1600UK EOM` replicó más del 100 % de su magnitud `DESC` fuera de muestra** en ambos pares, en binarias **y** en spot lineal neto de `bid/ask` real, con ambos controles limpios en terreno negativo:

| Celda (`REP`, `2018–2026-08`) | `n` (días) | `WR` | `EV_80` | `t_ev80` (`t_cl`) | `p (1 cola)` | `EV_90` | Spot neto (`bp`) | Spread in/out (`bp`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`GBPUSD EOM 16:01→16:31` (primaria)** | `18 (18)` | **`72,2 %`** | **`+30,00 %`** | `+1,53` (`+1,53`) | `0,0625` | `+37,22 %` | **`+3,31`** (`t=+1,42`) | `0,56 / 0,66` |
| `EURUSD EOM 16:01→16:31` | `18 (18)` | `61,1 %` | `+10,00 %` | `+0,47` (`+0,47`) | `0,3192` | `+16,11 %` | `+1,93` (`t=+0,93`) | `0,22 / 0,31` |
| **`BASKET GBP+EUR EOM 16:01→16:31` (primaria fam.)** | `36 (18)` | **`66,7 %`** | **`+20,00 %`** | `+1,39` (`+1,23`) | `0,0816` | `+26,67 %` | **`+2,62`** (`t=+1,70`) | `0,39 / 0,49` |
| *Control:* `GBPUSD NON_EOM 16:01→16:31` | `351 (351)` | `50,7 %` | `-8,43 %` | `-1,76` (`-1,76`) | `0,9604` | `-3,36 %` | `-0,77` | `0,59 / 0,68` |
| *Control:* `EURUSD NON_EOM 16:01→16:31` | `351 (351)` | `50,7 %` | `-8,72 %` | `-1,81` (`-1,81`) | `0,9650` | `-3,65 %` | `-0,33` | `0,26 / 0,28` |
| *Control:* `BASKET NON_EOM 16:01→16:31` | `702 (351)` | `50,7 %` | `-8,58 %` | `-2,52` (`-2,09`) | `0,9942` | `-3,50 %` | `-0,55` | `0,42 / 0,48` |
| *Control:* `GBPUSD T-1 EOM 16:01→16:31` | `18 (18)` | `44,4 %` | `-20,00 %` | `-0,92` (`-0,92`) | `0,8217` | `-15,56 %` | `-1,94` | `0,66 / 0,65` |
| *Control:* `EURUSD T-1 EOM 16:01→16:31` | `18 (18)` | `38,9 %` | `-30,00 %` | `-1,41` (`-1,41`) | `0,9207` | `-26,11 %` | `-2,31` | `0,25 / 0,30` |
| *Control:* `BASKET T-1 EOM 16:01→16:31` | `36 (18)` | `41,7 %` | `-25,00 %` | `-1,67` (`-1,20`) | `0,9522` | `-20,83 %` | `-2,12` | `0,45 / 0,47` |
| *Info (`lat=5s`):* `GBPUSD EOM 16:00:05→16:30:05` | `18 (18)` | `72,2 %` | `+30,00 %` | `+1,53` (`+1,53`) | `0,0625` | `+37,22 %` | `+4,20` (`t=+1,72`) | `0,55 / 0,69` |
| *Info (`lat=5s`):* `EURUSD EOM 16:00:05→16:30:05` | `18 (18)` | `66,7 %` | `+20,00 %` | `+0,97` (`+0,97`) | `0,1656` | `+26,67 %` | `+2,02` (`t=+1,19`) | `0,26 / 0,31` |
| *Info (`lat=5s`):* `BASKET EOM 16:00:05→16:30:05` | `36 (18)` | `69,4 %` | **`+25,00 %`** | **`+1,78`** (`+1,94`) | **`0,0372`** | `+31,94 %` | **`+3,11`** (`t=+2,10`) | `0,40 / 0,50` |

## 2. Comparación `DESC` vs `REP` y consistencia anual (`GBPUSD`)
- **`GBPUSD EOM 16:01→16:31`:** `DESC` `WR = 69,5 %`, `EV_80 = +25,1 %` → **`REP` `WR = 72,2 %` (`13/18`), `EV_80 = +30,0 %`, brecha vs `NON_EOM` = `+21,5 pp`**.
- **`BASKET GBP+EUR EOM 16:01→16:31`:** `DESC` `WR = 65,8 %`, `EV_80 = +18,5 %` → **`REP` `WR = 66,7 %` (`24/36`), `EV_80 = +20,0 %`, brecha vs `NON_EOM` = `+16,0 pp`**.
- **Consistencia anual en `GBPUSD` (`2` eventos `REP` por año, `2018–2026`):** `0` años con `0/2` (`2018–2020`, `2023`, `2025` fueron `1/2`; `2021`, `2022`, `2024`, `2026` fueron `2/2`). En la canasta `BASKET`, `2021` y `2024` fueron `4/4`, `2019`, `2022` y `2026` `3/4`, `2018`, `2020` y `2023` `2/4`, y `2025` `1/4`.

## 3. Recomendación (sin abrir `HOLDOUT`)
- **`WMR_1600UK EOM` sí amerita evaluar si abrir el `HOLDOUT` congelado A5** (`~27` días `EOM` adicionales `2018–2026-09`), **una vez** que se verifique en cuenta real de Quotex / IQ Option (Binary) / Pocket Option que el payout `>= 80 %` se mantiene abierto a las `15:59–16:01 UK` en último día hábil del mes (o bien operarlo en **spot FX** con spread `~0,3–0,7 bp`, donde ya mostró `+2,62 bp` neto / `+3,11 bp` a `lat = 5 s` en `REP`).
- **Pendiente de decisión explícita de Nico** antes de leer `HOLDOUT`. No se tocó ni un tick de `HOLDOUT`.
