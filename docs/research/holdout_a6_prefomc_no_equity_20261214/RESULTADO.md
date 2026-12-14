# Lectura Única `HOLDOUT A5` (`A6-2`): `PRE_FOMC_NO_EQUITY_6`

Estado: MEDIDO EN `HOLDOUT A5` (apertura única A6-2; `TERMINAL >= 2026-10-01` intacto sin abrir).
Pre-registro: `docs/research/holdout_a6_prefomc_no_equity_20261214/PREREGISTRO.md`.

Frecuencia: 240 operaciones en 63 meses `HOLDOUT A5` (3.81 ops/mes, +0.0034 R/mes).

## Lectura en dos preguntas

Lectura en dos preguntas:
- **Pregunta 1 (neto y adverso contra cero):** bruto `+0.0345 R`, neto `+0.0053 R`, adverso `-0.0084 R`, `Sharpe = 0.041` (`IC90 [-0.624, 0.677]`), `p_boot = 0.4528`, positivos **`3/6`** -> **REFUTADO_HOLDOUT_A5**.
- **Pregunta 2 (placebo de momento B=400 y contribución marginal):** placebo `pm = -0.0448 R` (`p_plac = 0.095`). Agregado al **Núcleo 3P** en `18m`: `Sh 2.767 -> 2.461` (`ΔSh = -0.307`), `N_eff 2.7 -> 3.69` (`ΔN_eff = +0.99`), `corr_cola20% IBS = 0.34`.

## Desglose por instrumento

```json
{
  "6B": {
    "n": 42,
    "r_neto": 0.1085,
    "r_adv": 0.091,
    "sh": 0.682
  },
  "6E": {
    "n": 45,
    "r_neto": 0.1073,
    "r_adv": 0.0953,
    "sh": 0.603
  },
  "CL": {
    "n": 36,
    "r_neto": -0.0894,
    "r_adv": -0.0991,
    "sh": -0.482
  },
  "GC": {
    "n": 41,
    "r_neto": 0.0183,
    "r_adv": 0.0092,
    "sh": 0.093
  },
  "HG": {
    "n": 35,
    "r_neto": -0.1507,
    "r_adv": -0.1652,
    "sh": -0.585
  },
  "SI": {
    "n": 41,
    "r_neto": -0.0091,
    "r_adv": -0.028,
    "sh": -0.042
  }
}
```

## Episodios

Episodios: media +0.005 (n 240); sin los 3 peores meses +0.055; sin los 3 mejores -0.061; peores {'201305': -5.47, '201905': -2.79, '202112': -2.66}; mejores {'202406': 4.25, '202011': 5.03, '201209': 5.57}.
