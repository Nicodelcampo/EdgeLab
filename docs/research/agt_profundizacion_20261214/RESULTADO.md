# Resultado: `agt_profundizacion_20261214` (`AGT_PROFUNDIZACION_20261214`, 3 pruebas BH)

Estado: MEDIDO EN DESC (`REP` leído únicamente en pruebas aprobadas por BH + placebo en `DESC`; `HOLDOUT` y `TERMINAL >= 2026-10-01` intactos sin abrir).
Pre-registro: `docs/research/agt_profundizacion_20261214/PREREGISTRO.md` (commit aislado previo).

Frecuencia: Trial 1 IBS sizing `809` ops; Trial 2 Cripto 4H `749` ops (`18.73 ops/m`); Trial 3 No-Equity LAT 5d `507` ops (`3.52 ops/m`).

## Lectura en dos preguntas (Pregunta 1: neto / BH q=0,10 | Pregunta 2: nulo / placebo)

Lectura en dos preguntas:
- **Trial 1 (`IBS_SIZING_CONTINUO_VM_SHAPE` — tilt 0.5x/1.0x/1.25x):** Base `Sh=0.894` (`Ret/MDD=5.129`) -> Tilt `Sh=0.941` (`Ret/MDD=6.001`), `ΔSh=+0.047`, `ΔRet/MDD=+0.872`, `p_null=0.227`, `q_BH=0.3405`, `va_a_rep=False`.
- **Trial 2 (`CRIPTO_4H_BREAKOUT_CH_DN` — 15 majors BTC-neutral):** `n=749` (`18.73 ops/m`), `r_0bps=+0.0085 R` (`Sh=0.126`), `r_10bps=-0.0552 R` (`Sh=-0.818`, `p_boot=0.9367`), `r_40bps=-0.2460 R` | Placebo `pm=-0.0410` (`p_plac=0.6575`), `q_BH=0.9367`, `va_a_rep=False`.
- **Trial 3 (`NO_EQUITY_LAT_SWING_5D` — GC/CL/6E/6B/HG/SI 5d):** `n=507` (`3.52 ops/m`), neto `+0.1304 R`, adverso `+0.1216 R`, `Sh=0.672`, `p_boot=0.011` | Placebo `pm=+0.0427` (`p_plac=0.0425`), `q_BH=0.0330`, `va_a_rep=True`.

## Réplica condicional en `REP` (reglas congeladas aprobadas en `DESC`)

{
  "trial3_rep": {
    "n": 111,
    "ops_mes": 2.64,
    "r_neto": 0.1995,
    "r_adv": 0.1915,
    "m": {
      "n_meses": 42,
      "r_mes": 0.5272,
      "r_tot": 22.144,
      "sh": 0.653,
      "ic90": [
        -0.262,
        1.29
      ],
      "p_boot": 0.1123,
      "mdd": 11.712,
      "ret_mdd": 1.891
    },
    "pm": 0.31,
    "p_plac": 0.675,
    "ep_linea": "Episodios: media +0.199 (n 111); sin los 3 peores meses +0.318; sin los 3 mejores -0.039; peores {'201508': -3.33, '201111': -2.59, '201001': -2.5}; mejores {'201404': 7.37, '200908': 8.07, '201010': 10.61}.",
    "por_activo": {
      "('r_neto', 'count')": {
        "6B": 12,
        "6E": 15,
        "CL": 29,
        "GC": 21,
        "HG": 21,
        "SI": 13
      },
      "('r_neto', 'mean')": {
        "6B": 0.2316,
        "6E": 0.2885,
        "CL": 0.0263,
        "GC": 0.7619,
        "HG": -0.0722,
        "SI": -0.0161
      },
      "('r_adv', 'count')": {
        "6B": 12,
        "6E": 15,
        "CL": 29,
        "GC": 21,
        "HG": 21,
        "SI": 13
      },
      "('r_adv', 'mean')": {
        "6B": 0.22,
        "6E": 0.2819,
        "CL": 0.02,
        "GC": 0.7551,
        "HG": -0.0816,
        "SI": -0.0259
      }
    }
  }
}

## Episodios (mensual neto)

- Trial 2 Cripto 4H: Episodios: media -0.055 (n 749); sin los 3 peores meses -0.024; sin los 3 mejores -0.099; peores {'202504': -12.63, '202310': -6.67, '202308': -5.68}; mejores {'202401': 7.34, '202402': 8.5, '202206': 8.92}.
- Trial 3 No-Equity LAT 5d: Episodios: media +0.130 (n 507); sin los 3 peores meses +0.154; sin los 3 mejores +0.079; peores {'201911': -4.12, '201207': -3.11, '200708': -3.05}; mejores {'202202': 8.4, '202511': 8.59, '201303': 9.59}.
