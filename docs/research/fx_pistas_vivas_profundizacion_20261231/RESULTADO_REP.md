# Resultado lectura única congelada `REP` — `A1_DN_EURJPY_GBPJPY` (`08:00 UTC`, `K33_1X`)

Estado: `RESULTADO_REP` (una única lectura de `REP` autorizada por Nico el `2026-12-31`; **cero `HOLDOUT`**).
Pre-registro: [PREREGISTRO_REP.md](PREREGISTRO_REP.md) (commit `fc1c93d53`, antes de correr en Colab).
Resultados crudos: [RESULTADO_REP.json](RESULTADO_REP.json) (`10,776 B`, `150.2 s` en Colab CPU, `0` sesiones activas, `199.85 CU`).
Código congelado: [colab_fx_dn_eurjpy_gbpjpy_rep.py](colab_fx_dn_eurjpy_gbpjpy_rep.py).

---

## 1. Veredicto contra la regla pre-registrada

**Veredicto: `NO_CONCLUYENTE` (`EN_SEGUIMIENTO`).** *(No cumple `CONFIRMA`: `net_REP +0,36 < +5,0 pb`, `t_REP +0,05 < 1,65`, `net_K33_2X -4,07 <= 0`, `WR 52,9 % < 55 %`. Tampoco cae en `DESCARTA` literal porque `+0,36 > 0`, aunque en la práctica quedó plano neto de `K33_1X`.)*

**Recomendación:** **NO gastar `HOLDOUT`**. La fuerte caída frente a `DESC` (`+12,31 pb → +0,36 pb`, `3 %` de retención) más la mala racha `2022–2026` en `REP` (`4 / 5` operaciones perdedoras) desaconsejan promover esta regla sin un cambio estructural serio.

---

## 2. Tabla resumen (`REP` A5 `< 2026-09-30T22:00:00Z`, cero `HOLDOUT`)

| Endpoint | `n` | `WR` | `PF` | `gross` (pb) | `swap` (pb) | **`net` (pb)** | `t_net` | `p` (1 cola) | `MDE80` (pb) | `ex5` (pb) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`PRIMARY_08UTC_K33_1X`** | **`17`** | **`52,9 %`** | **`1,03`** | **`+7,20`** | **`+4,43`** | **`+0,36`** | **`+0,05`** | **`0,4807`** | **`18,74`** | **`-15,39`** |
| `SECONDARY_08UTC_K33_2X` | `17` | `47,1 %` | `0,75` | `+7,20` | `+8,87` | `-4,07` | `-0,50` | `0,6928` | `20,12` | `-20,71` |
| `SECONDARY_08UTC_SWAP_0` | `17` | `52,9 %` | `1,51` | `+7,20` | `0,00` | `+4,80` | `+0,68` | `0,2481` | `17,56` | `-10,07` |
| `SENS_BOTH_IN_REP_08UTC_K33_1X` | `13` | `53,9 %` | `0,99` | `+6,00` | `+3,80` | `-0,20` | `-0,02` | `0,5090` | `22,40` | `-20,73` |
| `SECONDARY_00UTC_K33_1X` | `17` | `58,8 %` | `1,31` | `+10,91` | `+4,31` | `+4,20` | `+0,50` | `0,3102` | `21,11` | `-11,37` |
| `SECONDARY_00UTC_K33_2X` | `17` | `52,9 %` | `0,99` | `+10,91` | `+8,62` | `-0,11` | `-0,01` | `0,5049` | `22,07` | `-16,47` |

- **Desglose por lado (`PRIMARY_08UTC_K33_1X`):**
  - `LONG_EJ_SHORT_GJ`: `n=7, WR 85,7 %, net=+14,07 pb (t=+1,61, gross=+18,72, swap=+2,26, hold=3,6 d)`.
  - `SHORT_EJ_LONG_GJ`: `n=10, WR 30,0 %, net=-9,23 pb (t=-0,88, gross=-0,87, swap=+5,96, hold=6,7 d)`.
- **Desglose por año (`PRIMARY_08UTC_K33_1X`):**
  - `2016`: `n=2, +28,23` | `2017`: `n=2, -16,32` | `2018`: `n=2, +15,80` | `2019`: `n=2, +6,78` | `2020`: `n=2, +5,28` | `2021`: `n=2, +3,32`
  - `2022`: `n=1, -10,53` | `2024`: `n=2, -0,94` | `2025`: `n=1, -37,60` | `2026`: `n=1, -29,98`.
  *(Nota: el deterioro se concentra en `2022–2026`, aunque `n=17` tiene `MDE80 = 18,74 pb` y no permite distinguir formalmente un edge pequeño de cero.)*

---

## 3. Spreads reales por hora de `EURJPY` (`s1`, `25` meses `DESC` `2023–2026-07`)

Medición complementaria **sólo sobre días `DESC`** del nuevo dataset privado `nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231`:

| Ventana | Meses `DESC` | Mediana spread (pb) | Media (pb) | `p90` (pb) | `2×` aprox. (pb) |
|---|---:|---:|---:|---:|---:|
| `00:00 UTC` | `25` | `0,801` | `0,784` | `0,975` | `1,603` |
| `08:00 UTC` | `25` | `0,669` | `0,641` | `0,818` | `1,337` |
| `13:00 UTC` | `25` | `0,629` | `0,607` | `0,762` | `1,259` |
| **`16:00 UK`** | `25` | **`0,587`** | `0,560` | `0,690` | **`1,175`** |

- El costo supuesto `RT = 2,40 pb` en `K33` para `EURJPY` es **conservador** frente al spread puro de Dukascopy (`1,18–1,60 pb` + comisión ECN `~0,6 pb` → `~1,8–2,2 pb` total). *(Incluso bajando el RT `0,4 pb`, el primario en `REP` apenas subiría a `~+0,76 pb`, lejos de `CONFIRMA`.)*

---

## 4. Próximos pasos sugeridos
- **No abrir `HOLDOUT`** en `A1_DN_EURJPY_GBPJPY`.
- En FX/binarias, la única pista con señal `DESC` aún sin lectura `REP` es **`WMR_1600UK EOM`** (`GBPUSD` + `EURUSD` último día hábil del mes).
