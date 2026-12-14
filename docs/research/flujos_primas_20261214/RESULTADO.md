# Resultado: `flujos_primas_20261214` (`FLUJOS_PRIMAS_20261214`)

- **Datos y costos:** M1 NT8 causal (`< 2026-10-01`, K68 `roll_nt8` estricto) con fricción canónica `edgelab.costos` (`base` y `adverso`). `HOLDOUT` y `TERMINAL` no tocados.
- **Frecuencia:** Frecuencia: 1.06 ops/mes, +0.130 R/mes (+0.123 R/op), t mensual 0.98, 16 % de meses positivos, 144 meses (en `DESC` sobre la hipótesis líder `QUARTER_END_STOCK_BOND_REBAL`).
- **Lectura en dos preguntas:**
  1. ¿Gana neto en `DESC` tras costos `base`/`adverso` y BH (`q = 0,10`) sobre 3 pruebas? Mejor: `QUARTER_END_STOCK_BOND_REBAL` con Sharpe `+0.282`, `R neto = +0.1232`, `p_boot = 0.1630`, `q_BH = 0.4890`.
  2. ¿Supera su placebo de momento/signo permutado (`B = 400`) y diversifica al Núcleo? `p_plac = 0.0299`, corr vs `IBS_ES_YM` = `-0.0293`, corr vs `CRIPTO_COMBO` = `-0.0606`.
- **Episodios:** ver desglose por estrategia abajo (`HOLDOUT` y `TERMINAL` sellados).

## Resultados en `DESC` (A5)

| Estrategia | Ops (Meses) | R neto/op | R adv/op | Sharpe [IC90] | Sharpe adv | p_boot | q_BH | p_plac | Corr IBS / CRIPTO | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `QUARTER_END_STOCK_BOND_REBAL` | 152 (144m) | +0.1232 | +0.0913 | +0.282 [-0.17, +0.68] | +0.209 | 0.1630 | 0.4890 | 0.0299 | -0.0293 / -0.0606 | **DESCARTADA_EN_DESC** |
| `NON_EQUITY_TSMOM_9FUT` | 1032 (131m) | +0.0361 | +0.0290 | +0.017 [-0.50, +0.52] | -0.000 | 0.4732 | 0.7098 | 0.4339 | 0.0187 / -0.0403 | **DESCARTADA_EN_DESC** |
| `TURN_OF_QUARTER_NON_EQUITY` | 208 (144m) | -0.3492 | -0.3721 | -0.438 [-0.87, +0.06] | -0.474 | 0.9344 | 0.9344 | 1.0000 | 0.0504 / 0.0033 | **DESCARTADA_EN_DESC** |

## Lectura en `REP`

No se abrió `REP` porque 0/3 estrategias superaron simultáneamente `BH q <= 0,10` y `p_plac < 0,05` en `DESC`.

## Episodios (`DESC`, costo `base`)

- `QUARTER_END_STOCK_BOND_REBAL` — Episodios: media +0.123 (n 152); sin los 3 peores meses +0.231; sin los 3 mejores -0.003; peores {'201412': -4.83, '201706': -4.48, '202503': -4.36}; mejores {'201506': 4.89, '202206': 5.06, '201106': 9.2}.
- `NON_EQUITY_TSMOM_9FUT` — Episodios: media +0.036 (n 1032); sin los 3 peores meses +0.122; sin los 3 mejores -0.040; peores {'202603': -31.7, '201205': -28.55, '202008': -25.41}; mejores {'201511': 21.45, '201008': 23.32, '202003': 32.94}.
- `TURN_OF_QUARTER_NON_EQUITY` — Episodios: media -0.349 (n 208); sin los 3 peores meses -0.177; sin los 3 mejores -0.528; peores {'202310': -16.33, '201610': -12.81, '201707': -11.49}; mejores {'201307': 5.46, '201801': 6.3, '201207': 11.68}.
