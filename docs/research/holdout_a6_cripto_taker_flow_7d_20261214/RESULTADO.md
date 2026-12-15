# Lectura Única `HOLDOUT A5` (`A6-2`): `XS_TAKER_FLOW_7D_DB`

Estado: MEDIDO EN `HOLDOUT A5` (apertura única A6-2 con motor causal auditado; `TERMINAL >= 2026-10-01` intacto sellado).
Pre-registro: `docs/research/holdout_a6_cripto_taker_flow_7d_20261214/PREREGISTRO.md`.

Frecuencia: 30.25 ops/mes, +0.032 R/mes (+0.001 R/op), t mensual 1.13, 70 % de meses positivos, 20 meses

## Lectura en dos preguntas

Lectura en dos preguntas:
- **Pregunta 1 (neto en `HOLDOUT A5` `0/10/40 bps`):** `605` días (`20` meses), turnover `0.160/día`; `0 bps` (`Lighter Post-Only`) = `Sh +1.013` (`IC90 [0.104, 2.24]`, `+43.62%/a`, `p_boot = 0.0928`); `10 bps` (`fallback`) = `Sh +0.878` (`IC90 [-0.058, 2.067]`, `+37.82%/a`, `p_boot = 0.1271`, `MDD = 36.28%`); `40 bps` = `Sh +0.474` (`+20.42%/a`) -> **CONFIRMADO_HOLDOUT_SOLO_0BPS**.
- **Pregunta 2 (placebo con banda muerta `B=400` y aporte a `CRIPTO_COMBO` / Núcleo 3P):** `p_plac = 0.0025` (media placebo `-1.213`), corr mensual vs `CRIPTO_COMBO = 0.2832`. En `18m` de `HOLDOUT A5`: `CRIPTO_COMBO` solo `Sh = 1.607` -> blend `50/50` con `TAKER_7D_DB`: `10 bps Sh = 1.363` (`ΔSh = -0.244`), `0 bps Sh = 1.447` (`ΔSh = -0.160`); en el **Núcleo**: `3P = 2.767` -> blend pilar cripto `= 3.118` / 4ª pata `= 2.925` (`N_eff 2.7 -> 3.3`).

## Episodios (`HOLDOUT A5`, `10 bps`)

Episodios: media +0.001 (n 605); sin los 3 peores meses +0.002; sin los 3 mejores -0.000; peores {'2025-10': -0.19, '2021-02': -0.16, '2026-01': -0.13}; mejores {'2020-11': 0.2, '2026-09': 0.21, '2025-09': 0.36}.
