# Resultado — Apertura de P&L de U1-CRUZADO hasta 2026-12-06 (2026-12-07)

Estado: RESULTADO — EF5 (apertura autorizada por Nico en `ACTA_APERTURA_U1_CRUZADO_20261207.md`, kernel `nicolasbuttaro/embudo-u1-cruzado-261206-operar-20261001`, dataset sellado `nicolasbuttaro/edgelab-holdout-sellado`).

## 1. Desempeño por tramo (`U1-CRUZADO`, `E1A/T3/S3`, tope `3x`, fricción `1,5455 pts`)

| Tramo | `n` ops | Sesiones | Total pts NQ | Media pts/op | `WR` | `R_total` (`R_medio`) | `MDD` (pts) | `t_ses` (`t_op`) | `p_boot_ses` | `P(azar)` sign-flip (100k) | `MonitorCandidato` `e_edge` |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| **Completo (`2026-10-01..2026-12-03`)** | **79** | 26 | **+1.295,91** | **+16,40** | 77,2% | **+7,00 R** (`+0,089`) | -495,52 | 2,14 (1,94) | **0,01640** (`1,64%`) | **0,02069** (`2,07%`) | `1,48` (`SIN_DECIDIR`) |
| Confirmación (`>= 2026-10-23`) | 69 | 21 | +1.111,61 | +16,11 | 76,8% | +6,09 R (`+0,088`) | -495,52 | 1,93 (1,74) | 0,02260 (`2,26%`) | 0,03262 (`3,26%`) | — |
| **Solo nuevo no mirado (`>= 2026-10-31`)** | 61 | 18 | **+832,22** | **+13,64** | 75,4% | +4,61 R (`+0,076`) | -495,52 | 1,45 (1,32) | 0,06099 (`6,10%`) | 0,08419 (`8,42%`) | `1,26` (`SIN_DECIDIR`) |

## 2. Desglose mensual y riesgo

| Mes | `n` ops | Total pts NQ | Media pts/op | `R_sum` | `WR` |
|---:|---:|---:|---:|---:|---:|
| `2026-10` | 18 | +463,68 | +25,76 | +2,39 R | 83,3% |
| `2026-11` | 46 | +709,66 | +15,43 | +4,19 R | 76,1% |
| `2026-12` (1–3) | 15 | +122,57 | +8,17 | +0,42 R | 73,3% |

- `IC90` bootstrap sesiones completo: `[+4,34, +28,98] pts/op`; peor op `-251,30 pts`, mejor op `+132,20 pts`.

## 3. Correlación diaria OOS vs `T, R, Z, SOM, Franklin` (`46` sesiones `2026-10-01..2026-12-06`)

- `R`: **`-0,584`** | `SOM`: **`-0,322`** | `T`: **`-0,252`** | `Franklin`: **`-0,230`** | `Z`: **`+0,095`**
- Lectura estructural: `U1-CRUZADO` actúa como pata **contra-cíclica / descorrelacionada** frente al núcleo `T+R+SOM+Franklin`, manteniendo esperanza positiva neta y 3/3 meses positivos en OOS sellado.
