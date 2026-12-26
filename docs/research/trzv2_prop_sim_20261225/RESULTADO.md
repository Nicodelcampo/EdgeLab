# P0 — Simulación Lucid Flex `50K`: Stack `V2` Anti-Copy vs `Original` (USD reales `MNQ`)

Estado: RESULTADO EXPLORATORIO (estrictamente `DESC` `2020–2026`, `968` sesiones / `46` meses, `< 2026-10-01`).
Reglas Lucid Flex `50K` (`CUENTAS_Y_ROTACION.md`): cuota `USD 97.60`, presupuesto `USD 500` (`1` cuenta + recompras), target eval `USD 3000`, trailing DD `USD 2000` EOD, consistencia `50%` en eval, retiros `50%` hasta `USD 2000` (`90/10`) tras `5` días `>= USD 150`, tope `5` retiros/cuenta. `800` caminos bootstrap por bloques de `5` días hábiles.

## 1. Perfil diario en USD (1 micro `MNQ` por pata, riesgo escalado por `ATR20` diario real)
| Stack | Media USD/día | Desvío USD/día | USD/mes | Peor día USD | Días `< -1.200` | Sharpe anual |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **`TRZ_ORIG`** | +43.10 | 272 | +905 | -732 | 0 | 2.51 |
| **`TRZ_V2`** | +46.58 | 341 | +978 | -1545 | 1 | 2.17 |
| **`TRZV_ORIG`** | +54.88 | 327 | +1152 | -902 | 0 | 2.66 |
| **`TRZV_V2`** | +59.97 | 429 | +1259 | -1642 | 1 | 2.22 |
| **`CORE_TRZVS_V2`** | +78.46 | 547 | +1648 | -1642 | 2 | 2.28 |
| **`T_V2_solo`** | +16.87 | 178 | +354 | -458 | 0 | 1.50 |
| **`T_ORIG_solo`** | +18.81 | 206 | +395 | -448 | 0 | 1.45 |

## 2. Rotación Lucid Flex `50K` (`USD 500` presupuesto, `12 m` y `24 m`)
| Stack | `12m` **MITAD** neto (med., `P_perder`) | `12m` **ENTERA** (`P_perder`) | `12m` **1/4** (`P_perder`) | `12m` **CERO** (`P_perder`) | `24m` **MITAD** (`P_perder`) | 1er cobro (`MITAD`) |
| :--- | :---: | :---: | :---: | :---: | :---: | ---: |
| **`TRZ_ORIG`** | **+1459** (+1201, 0.28) | +3512 (0.04) | +712 (0.46) | +165 (0.67) | +3406 (0.10) | mes 5.6 |
| **`TRZ_V2`** | **+1560** (+768, 0.37) | +4021 (0.07) | +585 (0.59) | +92 (0.75) | +3697 (0.19) | mes 6.3 |
| **`TRZV_ORIG`** | **+2064** (+1910, 0.21) | +4937 (0.03) | +1023 (0.39) | +303 (0.61) | +4579 (0.10) | mes 4.9 |
| **`TRZV_V2`** | **+1888** (+883, 0.35) | +5111 (0.05) | +787 (0.58) | +136 (0.77) | +4165 (0.27) | mes 5.6 |
| **`CORE_TRZVS_V2`** | **+2311** (+1041, 0.39) | +6514 (0.06) | +976 (0.62) | +191 (0.79) | +4631 (0.38) | mes 4.5 |
| **`T_V2_solo`** | **+290** (-98, 0.65) | +875 (0.40) | +96 (0.75) | -44 (0.84) | +1269 (0.32) | mes 8.3 |
| **`T_ORIG_solo`** | **+459** (-98, 0.53) | +1134 (0.28) | +194 (0.66) | +1 (0.77) | +1284 (0.26) | mes 7.5 |

## 3. Gobernanza (K55 / K56 / v7)
- Diagnóstico de grilla: no aplica — evaluación operativa fija sobre los stacks congelados de Ronda 2 (sin búsqueda ni selección de parámetros).
- **`TRZ_V2` (USD):** Frecuencia: 15.61 ops/mes, +727.069 R/mes (+46.581 R/op), t mensual 3.32, 65 % de meses positivos, 46 meses
- **`TRZ_V2` (USD):** Episodios: media +46.581 (n 718); sin los 3 peores meses +55.184; sin los 3 mejores +29.250; peores {'202201': -1312.85, '202603': -981.55, '202310': -957.71}; mejores {'202503': 3988.76, '202205': 4718.83, '202504': 5286.53}.
- **`TRZV_V2` (USD):** Frecuencia: 15.61 ops/mes, +936.032 R/mes (+59.969 R/op), t mensual 3.33, 70 % de meses positivos, 46 meses
- **`TRZV_V2` (USD):** Episodios: media +59.969 (n 718); sin los 3 peores meses +70.235; sin los 3 mejores +38.124; peores {'202201': -2336.63, '202111': -1558.19, '202003': -1229.23}; mejores {'202503': 5426.77, '202205': 5904.55, '202504': 6373.91}.

## 4. Nota de lectura honesta
- La columna **MITAD** es la referencia de decisión (el intradía suele perder ~50% fuera de muestra). Las colas intradía y el deslizamiento real deben validarse con `nt8/strategies/EdgeLabTRZV2_AntiCopy.cs` durante 20 ruedas en demo antes de comprar evaluaciones.
