# Resultado Lectura Única A6-2 `HOLDOUT A5` — `INTL_MODERNO_IBS_TEMP` (M1 Dukascopy `ask - bid`)

Estado: RESULTADO HOLDOUT A5 (primera lectura informativa A6-2). Pre-registro: `PREREGISTRO.md`. Tiempo: `7.0s`.
Gobernanza: `TERMINAL >= 2026-10-01` 100% SELLADO; apertura registrada en `HOLDOUT_VENTANAS.jsonl` antes de calcular P&L.

| Celda | `n` (`m`) | `ops/m` | Bruto `R` | Neto `R` | Adv 2x `R` | `R/mes` | `Sharpe` (`IC90`) | `p_boot` (`q_BH`) | Placebo / Control |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| **IBS__DEUIDXEUR** | 42 (33) | 1.27 | +0.120 | **+0.115** | +0.109 | +0.146 | **0.66** (`[-0.31, +1.88]`) | 0.1381 (`0.138`) | pm=+0.137 (p=0.56) |
| **TEMPORADA__DEUIDXEUR** **BH** | 50 (33) | 1.52 | +0.276 | **+0.269** | +0.263 | +0.408 | **1.06** (`[+0.13, +2.09]`) | 0.0374 (`0.061`) | ctrl=+0.197, exc=+0.073 (p=0.37) |
| **TEMPORADA__FRAIDXEUR** **BH** | 50 (33) | 1.52 | +0.474 | **+0.460** | +0.447 | +0.697 | **1.53** (`[+0.78, +2.31]`) | 0.0079 (`0.020`) | ctrl=+0.145, exc=+0.315 (p=0.10) |
| **TEMPORADA__JPNIDXJPY** **BH** | 50 (33) | 1.52 | +0.667 | **+0.649** | +0.631 | +0.983 | **1.75** (`[+1.12, +2.51]`) | 0.0022 (`0.011`) | ctrl=+0.303, exc=+0.346 (p=0.11) |
| **TEMPORADA__AUSIDXAUD** **BH** | 50 (33) | 1.52 | +0.300 | **+0.279** | +0.257 | +0.422 | **0.97** (`[-0.07, +2.35]`) | 0.0485 (`0.061`) | ctrl=+0.061, exc=+0.218 (p=0.16) |

- **Canasta `TEMPORADA_INTL4` (`DAX + CAC + Nikkei + ASX`, `33` meses `HOLDOUT A5`):** `R/mes = +0.628`, **`Sharpe = 1.75`** (`IC90 [+1.15, +2.41]`), `p_boot = 0.0032`, `42%` meses positivos, `MDD = 1.43 R`.

Lectura en dos preguntas: `TEMPORADA_INTL4` (`Sh=1.75, p=0.0032`) y `IBS__DEUIDXEUR` (`Neto=+0.115 R, Sh=0.66`).
Frecuencia: 242 ops en 33 meses HOLDOUT (7.33 ops/mes).
Episodios: Episodios: media +0.269 (n 50); sin los 3 peores meses +0.481; sin los 3 mejores +0.113; peores {'202510': -2.67, '201611': -1.81, '202601': -1.77}; mejores {'201607': 2.46, '202604': 2.58, '202011': 3.69}. (TEMPORADA__DEUIDXEUR).
