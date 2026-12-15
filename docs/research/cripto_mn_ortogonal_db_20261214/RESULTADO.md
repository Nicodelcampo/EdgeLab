# Resultado: `cripto_mn_ortogonal_db_20261214` (`CRIPTO_MN_ORTOGONAL_DB_20261214`)

- **Universo y regla:** top-30 causal (`221` pares USDT PIT `< 2026-10-01`), 100 % dollar-neutral con banda muerta (`top-6 / hold<=12`) y motor auditado sin look-ahead `D+1`.
- **Frecuencia:** Frecuencia: 28.77 ops/mes, +0.015 R/mes (+0.001 R/op), t mensual 1.06, 62 % de meses positivos, 40 meses (líder `XS_TICKET_SIZE_7D_DB` en `DESC`, retorno neto mensual tras `10 bps`).
- **Lectura en dos preguntas:**
  1. ¿Gana neto en `DESC` bajo `10 bps` fallback tras BH (`q = 0,10`) sobre 2 pruebas? Mejor: `XS_TICKET_SIZE_7D_DB` con Sharpe `+0.579`, `p_boot = 0.1396`, `q_BH = 0.2792`, turnover `0.165/día`.
  2. ¿Supera placebo permutado (`B = 400`) y es ortogonal a `CRIPTO_COMBO` / `TAKER_7D`? `p_plac = 0.0025`, corr M = `0.292 / 0.1488`.
- **Episodios:** ver desglose por factor abajo (`HOLDOUT` y `TERMINAL` sellados).

## Resultados en `DESC` (A5, `< 2026-04-01`)

| Factor | Días | Turnover/día | Sh 0bps (q) | Sh 10bps [IC90] | Sh 40bps | p_boot 10bps | q_BH 10bps | p_plac | Corr COMBO / TAKER | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `XS_TICKET_SIZE_7D_DB` | 1151 | 0.165 | +0.769 (q=0.153) | +0.579 [-0.14, +1.36] | +0.016 | 0.1396 | 0.2792 | 0.0025 | 0.292 / 0.1488 | **DESCARTADA_EN_DESC** |
| `XS_NEG_SKEW_14D_DB` | 1151 | 0.185 | -0.994 (q=0.970) | -1.253 [-2.27, -0.41] | -2.028 | 0.9911 | 0.9911 | 0.4863 | -0.4942 / -0.2205 | **DESCARTADA_EN_DESC** |

## Lectura en `REP`

No se abrió `REP` porque 0/2 factores superaron simultáneamente `BH q <= 0,10` y `p_plac < 0,05` bajo `10 bps` en `DESC`.

## Episodios (`DESC`, `10 bps`)

- `XS_TICKET_SIZE_7D_DB` — Episodios: media +0.001 (n 1151); sin los 3 peores meses +0.001; sin los 3 mejores +0.000; peores {'2022-06': -0.18, '2026-07': -0.13, '2022-05': -0.11}; mejores {'2021-03': 0.15, '2024-11': 0.15, '2021-01': 0.21}.
- `XS_NEG_SKEW_14D_DB` — Episodios: media -0.001 (n 1151); sin los 3 peores meses -0.001; sin los 3 mejores -0.001; peores {'2024-10': -0.17, '2021-11': -0.13, '2026-07': -0.13}; mejores {'2026-02': 0.08, '2024-07': 0.09, '2023-08': 0.1}.
