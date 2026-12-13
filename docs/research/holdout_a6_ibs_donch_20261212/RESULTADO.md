# Resultado Lectura Única A6-2 `HOLDOUT A5` — `IBS (YM, RTY, EMD)` y `DONCH-GC`

Estado: RESULTADO HOLDOUT A5 (primera lectura informativa A6-2). Pre-registro: `PREREGISTRO.md`. Script: `tools/evaluar_holdout_a6_ibs_donch.py`. Tiempo: `29.5s`.
Gobernanza: `TERMINAL >= 2026-10-01` 100% SELLADO; `ES`/`NQ` excluidos de IBS; aperturas registradas en `HOLDOUT_VENTANAS.jsonl` antes de calcular P&L.

| Celda | `n` (`meses`) | `ops/mes` | Bruto `R` | Neto `R` | Adv `R` | `R/mes` | `Sharpe` (`IC90`) | `p_boot` (`q_BH`) | `2018+` | Placebos (`pm` / `pd`) | Lectura (`P1 / P2 -> dec`) |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---|
| **IBS__YM** | 92 (63) | 1.46 | +0.243 | **+0.219** | +0.209 | +0.319 | **1.04** (`[+0.25, +2.29]`) | 0.004 (`0.015`) | +0.463 (n=36) | +0.118 (p=0.08)  | NO_CONCLUYENTE / ACIERTO -> **FORWARD** |
| **IBS__RTY** | 38 (29) | 1.31 | +0.250 | **+0.237** | +0.231 | +0.310 | **1.38** (`[+0.61, +2.20]`) | 0.017 (`0.033`) | +0.258 (n=37) | +0.098 (p=0.13)  | GANA / EXPOSICION -> **ACEPTA** |
| **IBS__EMD** | 89 (63) | 1.41 | +0.123 | **+0.101** | +0.091 | +0.143 | **0.41** (`[-0.25, +1.38]`) | 0.169 (`0.225`) | +0.243 (n=38) | +0.111 (p=0.56)  | NO_CONCLUYENTE / EXPOSICION -> **FIN** |
| **DONCH-GC** | 171 (90) | 1.90 | +0.037 | **-0.046** | -0.074 | -0.088 | **-0.24** (`[-0.75, +0.35]`) | 0.759 (`0.759`) | -0.047 (n=81) | -0.091 (p=0.30) / p=0.21 | NO_CONCLUYENTE / EXPOSICION -> **FIN** |

- **Canasta mensual `IBS` (`YM + RTY + EMD`, 63 meses `HOLDOUT A5`):** `R/mes = +0.202`, **`Sharpe = 0.90`** (`IC90 [+0.15, +2.03]`), `p_boot = 0.013`, `71%` meses positivos.

Lectura en dos preguntas: IBS__YM: NO_CONCLUYENTE / ACIERTO -> FORWARD; IBS__RTY: GANA / EXPOSICION -> ACEPTA; IBS__EMD: NO_CONCLUYENTE / EXPOSICION -> FIN; DONCH-GC: NO_CONCLUYENTE / EXPOSICION -> FIN
Frecuencia: 4.33 ops/mes, +0.335 R/mes (+0.077 R/op), t mensual 1.47, 51 % de meses positivos, 90 meses
Episodios: media +0.077 (n 390); sin los 3 peores meses +0.128; sin los 3 mejores +0.036; peores {'201109': -7.43, '200806': -4.71, '201407': -4.39}; mejores {'201804': 4.88, '202510': 5.03, '202512': 7.16}.