# Resultado: `cripto_mn_baja_rotacion_20261214` (`CRIPTO_MN_BAJA_ROTACION_20261214`)

- **Universo y regla:** top-30 líquido causal (`221` pares USDT PIT `< 2026-10-01`), **100 % dollar-neutral** con banda muerta de ranking (`entrada top-6 / retención <= 12`).
- **Frecuencia:** Frecuencia: 28.77 ops/mes, +0.034 R/mes (+0.001 R/op), t mensual 1.70, 55 % de meses positivos, 40 meses (líder `XS_TAKER_FLOW_7D_DB` en `DESC`, retorno neto mensual tras `10 bps`).
- **Lectura en dos preguntas:**
  1. ¿Gana neto en `DESC` bajo `10 bps` fallback tras BH (`q = 0,10`) sobre 3 pruebas? Mejor: `XS_TAKER_FLOW_7D_DB` con Sharpe `+0.933`, `p_boot = 0.0450`, `q_BH = 0.1350`, turnover `0.161/día`.
  2. ¿Supera placebo permutado con banda muerta (`B = 400`) y aporta descorrelación a `CRIPTO_COMBO`? `p_plac = 0.0025`, corr mensual = `0.4466`.
- **Episodios:** ver desglose por factor abajo (`HOLDOUT` y `TERMINAL` sellados).

## Resultados en `DESC` (A5, `< 2026-04-01`)

| Factor | Días | Turnover/día | Sh 0bps (q) | Sh 10bps [IC90] | Sh 40bps | p_boot 10bps | q_BH 10bps | p_plac | Corr M COMBO | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `XS_TAKER_FLOW_7D_DB` | 1151 | 0.161 | +1.061 (q=0.081) | +0.933 [+0.22, +1.62] | +0.550 | 0.0450 | 0.1350 | 0.0025 | 0.4466 | **DESCARTADA_EN_DESC** |
| `XS_MOM_14D_SKIP24H_DB` | 1151 | 0.206 | +0.871 (q=0.081) | +0.685 [-0.13, +1.57] | +0.127 | 0.1012 | 0.1518 | 0.0025 | 0.7127 | **DESCARTADA_EN_DESC** |
| `XS_LOW_DOWNSIDE_VOL_20D_DB` | 1151 | 0.065 | +0.538 (q=0.158) | +0.485 [-0.28, +1.21] | +0.327 | 0.1840 | 0.1840 | 0.0025 | 0.0857 | **DESCARTADA_EN_DESC** |

## Lectura en `REP`

No se abrió `REP` porque 0/3 factores superaron simultáneamente `BH q <= 0,10` y `p_plac < 0,05` bajo `10 bps` en `DESC`.

## Episodios (`DESC`, `10 bps`)

- `XS_TAKER_FLOW_7D_DB` — Episodios: media +0.001 (n 1151); sin los 3 peores meses +0.002; sin los 3 mejores +0.000; peores {'2022-05': -0.2, '2021-01': -0.18, '2026-07': -0.12}; mejores {'2026-05': 0.26, '2026-02': 0.28, '2026-03': 0.41}.
- `XS_MOM_14D_SKIP24H_DB` — Episodios: media +0.001 (n 1151); sin los 3 peores meses +0.001; sin los 3 mejores +0.000; peores {'2022-05': -0.28, '2025-03': -0.17, '2021-06': -0.16}; mejores {'2025-04': 0.15, '2024-12': 0.18, '2026-03': 0.34}.
- `XS_LOW_DOWNSIDE_VOL_20D_DB` — Episodios: media +0.001 (n 1151); sin los 3 peores meses +0.001; sin los 3 mejores -0.000; peores {'2025-04': -0.28, '2023-10': -0.13, '2022-06': -0.12}; mejores {'2024-12': 0.24, '2024-11': 0.31, '2026-07': 0.39}.
