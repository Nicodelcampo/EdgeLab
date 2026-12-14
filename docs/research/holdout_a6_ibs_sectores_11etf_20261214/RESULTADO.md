# Lectura Única `HOLDOUT A5` (`A6-2`): `IBS_U20_SECTORES_11ETF`

Estado: MEDIDO EN `HOLDOUT A5` (apertura única A6-2; `TERMINAL >= 2026-10-01` intacto sellado).
Pre-registro: `docs/research/holdout_a6_ibs_sectores_11etf_20261214/PREREGISTRO.md`.

Frecuencia: 30.58 ops/mes, +4.670 R/mes (+0.153 R/op), t mensual 3.37, 76 % de meses positivos, 66 meses

## Lectura en dos preguntas

Lectura en dos preguntas:
- **Pregunta 1 (neto + K66 + 2/5 bps contra cero):** `2018` ops (`30.58 ops/m`, `66` meses), bruto `+0.1732 R`, neto `+0.1527 R`, adverso `+0.1339 R`, `Sharpe = +1.436` (`IC90 [0.636, 2.775]`, `Sh adv = +1.261`), `p_boot = 0.0000`, activos positivos **`11/11`** (`75.8 %` meses+) -> **CONFIRMADO_HOLDOUT_A5**.
- **Pregunta 2 (placebo de momento B=400 y aporte al Núcleo 3P):** placebo `pm = -0.0013 R` (`p_plac = 0.0025`). En `18m` comunes de `HOLDOUT A5`: Núcleo 3P `Sh = 2.767` -> con `11ETF` como 4ª pata `Sh = 3.327` (`ΔSh = +0.560`, `N_eff 2.7 -> 3.62`); con blend `50/50` dentro del pilar IBS `Sh = 3.119` (`ΔSh = +0.352`); corr mensual/cola20% vs `IBS_US2 = 0.12 / 0.9746`, corr vs `CRIPTO_COMBO = 0.0092`.

## Desglose por ETF en `HOLDOUT A5`

| ETF | Ops | R neto/op | R adv/op | Sharpe |
|---|---:|---:|---:|---:|
| `XLB` | 185 | +0.1647 | +0.1477 | +1.25 |
| `XLE` | 190 | +0.1189 | +0.1058 | +0.79 |
| `XLF` | 182 | +0.1341 | +0.1166 | +0.94 |
| `XLI` | 179 | +0.1189 | +0.1003 | +0.73 |
| `XLK` | 170 | +0.1572 | +0.1401 | +0.85 |
| `XLP` | 182 | +0.1404 | +0.1154 | +0.99 |
| `XLU` | 191 | +0.1692 | +0.1495 | +1.07 |
| `XLV` | 174 | +0.1494 | +0.1279 | +1.09 |
| `XLY` | 192 | +0.1556 | +0.1377 | +1.09 |
| `EFA` | 184 | +0.2102 | +0.1879 | +1.24 |
| `EEM` | 189 | +0.1606 | +0.1429 | +0.85 |

## Episodios

Episodios: media +0.153 (n 2018); sin los 3 peores meses +0.200; sin los 3 mejores +0.118; peores {'201109': -56.62, '202204': -8.99, '202107': -8.39}; mejores {'202601': 19.86, '202004': 32.25, '201006': 32.65}.
