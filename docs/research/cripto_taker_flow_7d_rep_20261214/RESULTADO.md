# Lectura Única `REP` A5: `XS_TAKER_FLOW_7D_DB`

Estado: MEDIDO EN `REP` (`HOLDOUT A5` y `TERMINAL >= 2026-10-01` intactos sin abrir).
Pre-registro: `docs/research/cripto_taker_flow_7d_rep_20261214/PREREGISTRO.md`.

Frecuencia: 30.00 ops/mes, +0.031 R/mes (+0.001 R/op), t mensual 1.10, 58 % de meses positivos, 12 meses

## Lectura en dos preguntas

Lectura en dos preguntas:
- **Pregunta 1 (neto en `REP` `0/10/40 bps`):** `360` días (`12` meses), turnover `0.160/día`; `0 bps` (`Lighter Post-Only`) = `Sh +1.278` (`IC90 [-0.189, 3.198]`, `+42.88%/a`, `p_boot = 0.0921`); `10 bps` (`fallback`) = `Sh +1.101` (`IC90 [-0.402, 2.997]`, `+37.11%/a`, `p_boot = 0.1266`, `MDD = 23.89%`); `40 bps` = `Sh +0.580` (`+19.81%/a`) -> **CONFIRMADA_REP_SOLO_0BPS**.
- **Pregunta 2 (placebo con banda muerta `B=400` y aporte a `CRIPTO_COMBO`):** `p_plac = 0.0200` (media placebo `-1.510`), corr diaria/mensual vs `CRIPTO_COMBO` = `0.4611 / 0.2769`. En `12` meses `REP`: `CRIPTO_COMBO` solo `Sh = 1.652` -> combo `50/50` con `TAKER_7D_DB`: `10 bps Sh = 1.723` (`ΔSh = +0.071`), `0 bps Sh = 1.833` (`ΔSh = +0.181`).

## Episodios (`REP`, `10 bps`)

Episodios: media +0.001 (n 360); sin los 3 peores meses +0.002; sin los 3 mejores -0.000; peores {'2026-06': -0.15, '2025-05': -0.06, '2023-11': -0.04}; mejores {'2024-03': 0.12, '2026-08': 0.14, '2021-04': 0.2}.
