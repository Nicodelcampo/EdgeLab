# Tablero del Sistema de 4 Compuertas — EdgeLab (2026-12-03 01:15:36)

Generado automáticamente por `tools/embudo_sistema.py` (sólo datos de desarrollo `DESC`, sin tocar `REP` ni `HOLDOUT`).

## Estado Global del Embudo
- **Semáforo Compuerta 4 (`confirmar`):** `EN_CONSTRUCCION` (objetivo mínimo `N_eff >= 6.0` con `rho = 0.25`; ideal operación amplia `K = 15–30`, `N_eff >= 8–10`)
- **Núcleo actual (`C1 + C2 + SQX V4`):** `K = 12` → `N_eff(rho=0.10) = 5.71` | `N_eff(rho=0.25) = 3.20`
- **Kaggle:** `C1=0`, `C2=1`, `C3=2` sobre `8` módulos.
- **Fábrica SQX:** `11` aprobadas V4 (`10/10` placebos, `pctl >= 0.90`, `t >= 1.0`), `4` viables `t >= 1.0` pendientes de placebo (p.ej. `T5 J01`).

## Compuerta 2–3: Candidatas SQX (Viables V1+V2, `t >= 1.0`)
| estrategia | fam | inst | ops | t | semillas | pctl_placebo | estado |
|---|---|---|---|---|---|---|---|
| F15__USDJPY__e0300 | F15 | USDJPY | 468 | +2.73 | 10 | 1.00 | `APROBADA_V4` |
| J01__USDJPY__e0300 | J01 | USDJPY | 468 | +2.56 | 0 | — | `PEND_PLACEBO` |
| F02__NQ__k0.0 | F02 | NQ | 1936 | +2.40 | 10 | 1.00 | `APROBADA_V4` |
| F19__NQ__k1.5_sentidorev | F19 | NQ | 666 | +2.32 | 10 | 1.00 | `APROBADA_V4` |
| J01__USDJPY__e0100 | J01 | USDJPY | 468 | +2.19 | 0 | — | `PEND_PLACEBO` |
| F02__RTY__k0.0 | F02 | RTY | 1131 | +1.76 | 10 | 1.00 | `APROBADA_V4` |
| K01__NQ__u0.20_s0.75 | K01 | NQ | 1074 | +1.45 | 0 | — | `PEND_PLACEBO` |
| F02__NQ__k0.5 | F02 | NQ | 675 | +1.40 | 10 | 0.90 | `APROBADA_V4` |
| F15__USDJPY__e0700 | F15 | USDJPY | 579 | +1.35 | 10 | 1.00 | `APROBADA_V4` |
| H04__NQ__L10-21-42-63 | H04 | NQ | 316 | +1.28 | 10 | 0.90 | `APROBADA_V4` |
| H04__ES__L10-21-42-63 | H04 | ES | 321 | +1.27 | 10 | 0.80 | `BORDE_V4` |
| F02__RTY__k0.5 | F02 | RTY | 401 | +1.24 | 10 | 1.00 | `APROBADA_V4` |
| F19__YM__k2.0_sentidorev | F19 | YM | 203 | +1.23 | 10 | 1.00 | `APROBADA_V4` |
| F19__NQ__k2.0_sentidorev | F19 | NQ | 199 | +1.21 | 10 | 0.80 | `BORDE_V4` |
| F02__ES__k0.5 | F02 | ES | 677 | +1.19 | 10 | 0.80 | `BORDE_V4` |
| H04__RTY__L10-21-42-63 | H04 | RTY | 139 | +1.12 | 10 | 0.90 | `APROBADA_V4` |
| F19__ES__k2.0_sentidorev | F19 | ES | 214 | +1.11 | 10 | 0.80 | `BORDE_V4` |
| F03__RTY__sentidorev_u0.2 | F03 | RTY | 289 | +1.09 | 10 | 1.00 | `APROBADA_V4` |
| J06__ES__u0.75 | J06 | ES | 194 | +1.07 | 0 | — | `PEND_PLACEBO` |

## Compuerta 2–3: Candidatas Kaggle (`C1 / C2 / C3`)
| banda | módulo | corte | definición + filtro | n | ops/mes | t obs | t adj | fricción R |
|---|---|---|---|---|---|---|---|---|
| `C2` | ORB-V2-MC | M1NT8:6E/DESC | V2_NOISE_STRUCT + vwapD_lejos_hacia | 94 | 0.5 (BAJA) | +2.49 | +1.50 | 0.034 |
| `C3` | ORB-V3-MEC | M1NT8:CL/DESC | OR30_CONSOL + vwapD_hacia | 76 | 0.4 (BAJA) | +2.36 | +1.25 | 0.030 |
| `C3` | CAMPANA-EMA-POC | M1NT8:NQ/DESC | CAMP_EMA_CRUCE + vwapNY_lejos | 92 | 0.5 (BAJA) | +2.31 | +1.37 | 0.041 |
