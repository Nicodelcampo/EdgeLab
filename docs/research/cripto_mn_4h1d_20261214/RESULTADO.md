# Resultado: `cripto_mn_4h1d_20261214` (`CRIPTO_MN_4H1D_20261214`)

- **Universo causal:** top-30 líquido por volumen USD 30d entre `221` pares USDT perpetuos PIT (`data/crypto_binance_pit_4h`, `< 2026-10-01`).
- **Exposición:** 100 % dollar-neutral (top-6 largos `+1/12` vs bottom-6 cortos `-1/12`, `1,0x` bruto / `0,0x` neto), rebalanceo diario `00:00 UTC`.
- **Frecuencia:** Frecuencia: 28.77 ops/mes, +0.010 R/mes (+0.000 R/op), t mensual 0.56, 52 % de meses positivos, 40 meses (en `DESC` sobre el factor líder `XS_MOM_7D_SKIP24H`, unidades = retorno neto mensual tras `10 bps`).
- **Lectura en dos preguntas:**
  1. ¿Gana neto en `DESC` bajo `10 bps` fallback tras BH (`q = 0,10`) sobre 3 pruebas? Mejor: `XS_MOM_7D_SKIP24H` con Sharpe `+0.306`, `p_boot = 0.2821`, `q_BH = 0.8463`.
  2. ¿Supera el placebo cross-sectional permutado (`B = 400`) y aporta descorrelación a `CRIPTO_COMBO`? `p_plac = 0.0025`, corr mensual vs `CRIPTO_COMBO = 0.7426`.
- **Episodios:** ver desglose por factor abajo (`HOLDOUT` y `TERMINAL` no tocados).

## Resultados en `DESC` (A5, `< 2026-04-01`)

| Factor | Días | Turnover/día | Sh 0bps (q) | Sh 10bps [IC90] | Sh 40bps | p_boot 10bps | q_BH 10bps | p_plac | Corr M COMBO | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `XS_TAKER_IMBALANCE_24H` | 1151 | 1.23 | +0.674 (q=0.153) | -0.452 [-1.41, +0.32] | -3.565 | 0.7946 | 1.0000 | 0.0125 | 0.3953 | **DESCARTADA_EN_DESC** |
| `XS_SHORT_REVERSAL_VOL_ADJ_24H` | 1151 | 1.55 | -0.740 (q=0.911) | -2.450 [-3.29, -1.77] | -7.489 | 1.0000 | 1.0000 | 0.7880 | -0.0522 | **DESCARTADA_EN_DESC** |
| `XS_MOM_7D_SKIP24H` | 1151 | 0.69 | +0.921 (q=0.126) | +0.306 [-0.42, +1.02] | -1.529 | 0.2821 | 0.8463 | 0.0025 | 0.7426 | **DESCARTADA_EN_DESC** |

## Lectura en `REP`

No se abrió `REP` porque 0/3 factores superaron simultáneamente `BH q <= 0,10` y `p_plac < 0,05` bajo `10 bps` en `DESC`.

## Episodios y retención por factor (`DESC`, `10 bps`)

- `XS_TAKER_IMBALANCE_24H` — Episodios: media -0.000 (n 1151); sin los 3 peores meses +0.000; sin los 3 mejores -0.001; peores {'2026-07': -0.33, '2024-01': -0.19, '2025-02': -0.18}; mejores {'2026-05': 0.15, '2026-03': 0.22, '2021-05': 0.24}.
- `XS_SHORT_REVERSAL_VOL_ADJ_24H` — Episodios: media -0.002 (n 1151); sin los 3 peores meses -0.002; sin los 3 mejores -0.003; peores {'2022-05': -0.33, '2026-05': -0.25, '2021-08': -0.2}; mejores {'2021-01': 0.08, '2023-10': 0.09, '2024-12': 0.1}.
- `XS_MOM_7D_SKIP24H` — Episodios: media +0.000 (n 1151); sin los 3 peores meses +0.001; sin los 3 mejores -0.000; peores {'2024-07': -0.22, '2025-03': -0.18, '2026-07': -0.14}; mejores {'2022-07': 0.17, '2021-11': 0.22, '2024-11': 0.24}.
