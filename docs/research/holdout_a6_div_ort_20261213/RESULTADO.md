# Resultado Lectura Única A6-2 `HOLDOUT A5` — `DIVERSIFICACION_ORT_20261213` (`5` celdas BH)

Estado: RESULTADO HOLDOUT A5 (primera lectura informativa A6-2). Pre-registro: `PREREGISTRO.md`. Tiempo: `20.2s`.
Gobernanza: `TERMINAL >= 2026-10-01` 100% SELLADO; apertura registrada en `HOLDOUT_VENTANAS.jsonl` antes de calcular P&L.

## 1. Desempeño individual de las `5` celdas congeladas en `HOLDOUT A5`

| Celda | `n` (`m`) | `ops/m` | Noches | Noc/`1R` | Bruto `R` | **Neto `R`** | Adv `R` | `R/mes` | **`Sharpe` (`IC90`)** | `p_boot` (`q_BH`) | Placebo momento |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|
| **FTQ_VIX__GC** | 17 (57) | 0.30 | 5.3 | 121x | -0.153 | **-0.181** | -0.191 | -0.054 | **-0.19** (`[-1.08, +0.58]`) | 0.6605 (`0.660`) | pm=-0.025 (p=0.68) |
| **VOLCOMP_M1__DEUIDXEUR** | 96 (33) | 2.91 | 2.9 | 75x | +0.006 | **-0.001** | -0.007 | -0.002 | **-0.00** (`[-0.79, +0.84]`) | 0.4976 (`0.622`) | pm=+0.086 (p=0.77) |
| **VOLCOMP_M1__FRAIDXEUR** | 93 (33) | 2.82 | 2.9 | 77x | +0.027 | **+0.014** | +0.001 | +0.039 | **0.06** (`[-0.85, +1.02]`) | 0.4584 (`0.622`) | pm=+0.105 (p=0.78) |
| **VOLCOMP_M1__JPNIDXJPY** | 88 (33) | 2.67 | 2.9 | 65x | +0.158 | **+0.140** | +0.121 | +0.372 | **0.65** (`[-0.37, +1.64]`) | 0.1344 (`0.475`) | pm=+0.228 (p=0.77) |
| **TT_M1__JPNIDXJPY** | 25 (33) | 0.76 | 2.0 | 71x | +0.145 | **+0.125** | +0.106 | +0.095 | **0.52** (`[-0.40, +2.21]`) | 0.1900 (`0.475`) | pm=+0.256 (p=0.73) |

- **Sub-canasta `VOLCOMP_M1_3` (`DEUIDXEUR + FRAIDXEUR + JPNIDXJPY`, `33` meses `HOLDOUT A5`):** `R/mes = +0.136`, **`Sharpe = 0.25`** (`IC90 [-0.65, +1.23]`), `p_boot = 0.3321`, `52%` meses positivos, `MDD = 10.44 R`.

## 2. Contribución incremental en `HOLDOUT A5` con pesos `1/SD` ex-ante (`DESC+REP`)
Pesos ex-ante `SD(DESC+REP)`: `IBS_US2=0.782`, `TEMPORADA_INTL4=1.658`, `CRIPTO(Lighter)=816.4 bps`, `VOLCOMP_M1_3=1.523`, `FTQ_VIX__GC=1.083`, `TT_M1__JPNIDXJPY=1.284`.

| Cartera `HOLDOUT A5` | Meses | Media `z` | **`Sharpe` (`IC90`)** | `p_boot` | `MDD (z)` | `% meses > 0` | `N_eff` |
|---|---:|---:|---|---:|---:|---:|---:|
| **Base 2P (IBS2 + TEMP_INTL4) [33m]** | 28 | +0.505 | **2.77** (`[+2.10, +3.56]`) | 0.0000 | 0.41 | 79% | 1.84 |
| **Base 2P + VOLCOMP_M1_3 [33m]** | 28 | +0.387 | **2.00** (`[+1.28, +2.87]`) | 0.0011 | 0.86 | 68% | 2.50 |
| **5 Pilares Macro s/Cripto [33m]** | 28 | +0.267 | **1.72** (`[+1.08, +2.49]`) | 0.0050 | 0.59 | 68% | 4.08 |
| **Base 3P (IBS2 + TEMP_INTL4 + CRIPTO) [18m]** | 16 | +0.527 | **3.07** (`[+2.23, +4.27]`) | 0.0002 | 0.41 | 75% | 2.71 |
| **Super-Cartera + VOLCOMP_M1_3 [18m]** | 16 | +0.364 | **2.31** (`[+1.29, +3.77]`) | 0.0029 | 0.56 | 75% | 3.33 |
| **Super-Cartera Completa 6P [18m]** | 16 | +0.287 | **2.19** (`[+1.11, +3.71]`) | 0.0040 | 0.52 | 75% | 4.70 |

Lectura en dos preguntas: celdas con neto>0 y adverso>0 en HOLDOUT A5 `['VOLCOMP_M1__FRAIDXEUR', 'VOLCOMP_M1__JPNIDXJPY', 'TT_M1__JPNIDXJPY']`; `VOLCOMP_M1_3 Sh=0.25 (p=0.3321)`; Super-Cartera 6P (`16m`) `Sh=2.19` vs Base 3P `Sh=3.07`.
Frecuencia: 319 ops evaluadas en HOLDOUT A5 (~9.4 ops/mes en fase M1).
Episodios: Episodios: media -0.181 (n 17); sin los 3 peores meses +0.314; sin los 3 mejores -0.846; peores {'201611': -3.43, '201905': -2.22, '200806': -1.83}; mejores {'202409': 2.47, '202011': 2.72, '202510': 3.57}. (FTQ_VIX__GC); Episodios: media -0.001 (n 96); sin los 3 peores meses +0.118; sin los 3 mejores -0.134; peores {'202406': -4.11, '202012': -3.25, '202404': -3.21}; mejores {'201809': 3.23, '201709': 3.57, '202409': 4.27}. (VOLCOMP_M1__DEUIDXEUR).
