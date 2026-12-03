# Exploración — edgelab.research.impulso_esfuerzo_picos (NO confirma nada)

Generado por `edgelab/research/analizar_tabla.py`. Una celda por debajo del percentil 95 del nulo de la búsqueda no se distingue
del azar; las de fricción > 0.08 R no son elegibles. Lo que se congele se prueba en datos no mirados (`congelar`).

## todos — 31556 eventos, 66 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.05, p95 2.90.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | path_bajo | 32 | +0.237 | +0.185 | +1.09 | 3 | 0.144 | 0.047 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | velas_altas | 31 | +0.240 | +0.190 | +1.08 | 3 | 0.150 | 0.047 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_contra | 271 | +0.072 | +0.021 | +0.44 | 3 | 0.339 | 0.046 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_media | 111 | +0.090 | +0.039 | +0.41 | 3 | 0.327 | 0.047 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_lejos | 405 | +0.073 | +0.022 | +0.40 | 3 | 0.329 | 0.047 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vol_alto | 249 | +0.065 | +0.016 | +0.28 | 3 | 0.368 | 0.046 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_media | 5102 | +0.051 | +0.002 | +0.17 | 3 | 0.435 | 0.044 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos | 331 | +0.047 | -0.003 | -0.06 | 3 | 0.509 | 0.046 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwap_ambos_contra | 219 | +0.035 | -0.017 | -0.30 | 2 | 0.608 | 0.047 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos_hacia | 72 | -0.006 | -0.053 | -0.53 | 2 | 0.703 | 0.044 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos | 348 | +0.023 | -0.028 | -0.54 | 2 | 0.705 | 0.047 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_hacia | 589 | +0.030 | -0.021 | -0.59 | 2 | 0.728 | 0.047 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_contra | 732 | +0.027 | -0.023 | -0.68 | 3 | 0.779 | 0.046 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | dist_media | 111 | -0.017 | -0.068 | -0.79 | 3 | 0.772 | 0.048 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_hacia | 414 | +0.019 | -0.032 | -0.84 | 1 | 0.815 | 0.046 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwap_ambos_contra | 537 | +0.013 | -0.038 | -0.86 | 2 | 0.843 | 0.046 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | path_alto | 361 | +0.009 | -0.041 | -0.92 | 2 | 0.823 | 0.047 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos_hacia | 46 | -0.076 | -0.123 | -0.97 | 1 | 0.825 | 0.047 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos | 4593 | +0.034 | -0.015 | -1.04 | 1 | 0.880 | 0.044 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_lejos | 348 | +0.001 | -0.050 | -1.06 | 1 | 0.857 | 0.047 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwap_ambos_hacia | 537 | +0.011 | -0.040 | -1.10 | 2 | 0.876 | 0.047 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vol_alto | 249 | -0.018 | -0.066 | -1.12 | 1 | 0.881 | 0.046 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | path_alto | 361 | -0.002 | -0.052 | -1.17 | 2 | 0.881 | 0.047 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwap_ambos_contra | 2487 | +0.024 | -0.023 | -1.17 | 2 | 0.903 | 0.042 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_contra | 589 | -0.000 | -0.050 | -1.20 | 1 | 0.913 | 0.046 | no |

Real − control (misma ejecución, R neto): IMP_ESF_ALTO_CONT vs IMP_ESF_ALTO_REV P_obj_stop_fin_t: +0.022; REV_ESF_ALTO_CONT vs REV_ESF_ALTO_FADE P_obj_stop_fin_t: -0.004

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| REV_ESF_ALTO_FADE | path_bajo | +1.09 | +0.08 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| IMP_ESF_ALTO_CONT | velas_altas | +1.08 | +0.07 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_FADE | vwapNY_contra | +0.43 | -0.58 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_CONT | dist_media | +0.41 | -0.60 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| IMP_ESF_ALTO_CONT | dist_lejos | +0.40 | -0.61 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:6E/DESC — 9025 eventos, 58 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.03, p95 3.01.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_contra | 98 | +0.161 | +0.117 | +1.33 | 5 | 0.094 | 0.042 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_lejos | 105 | +0.186 | +0.140 | +1.20 | 3 | 0.112 | 0.044 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwap_ambos_contra | 81 | +0.130 | +0.086 | +0.95 | 3 | 0.177 | 0.041 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_lejos | 120 | +0.109 | +0.066 | +0.90 | 2 | 0.193 | 0.043 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_lejos_hacia | 98 | +0.077 | +0.033 | +0.43 | 3 | 0.349 | 0.044 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwap_ambos_contra | 149 | +0.065 | +0.022 | +0.29 | 3 | 0.400 | 0.043 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | dist_media | 39 | +0.082 | +0.038 | +0.28 | 3 | 0.401 | 0.044 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | path_alto | 104 | +0.062 | +0.020 | +0.24 | 4 | 0.406 | 0.042 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_media | 39 | +0.074 | +0.031 | +0.19 | 2 | 0.437 | 0.043 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_contra | 206 | +0.049 | +0.007 | +0.13 | 3 | 0.441 | 0.043 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_contra | 2043 | +0.044 | +0.002 | +0.11 | 3 | 0.460 | 0.042 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_contra | 166 | +0.048 | +0.005 | +0.06 | 3 | 0.491 | 0.043 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_contra | 138 | +0.045 | +0.003 | +0.04 | 2 | 0.481 | 0.041 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwap_ambos_contra | 1863 | +0.043 | +0.000 | +0.01 | 3 | 0.507 | 0.042 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_media | 1418 | +0.043 | +0.000 | +0.00 | 3 | 0.509 | 0.042 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | velas_altas | 293 | +0.041 | -0.002 | -0.03 | 2 | 0.538 | 0.043 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_lejos | 97 | +0.038 | -0.006 | -0.09 | 3 | 0.520 | 0.043 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | todos | 304 | +0.038 | -0.005 | -0.11 | 2 | 0.534 | 0.043 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos | 1047 | +0.040 | -0.004 | -0.16 | 2 | 0.557 | 0.043 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_hacia | 166 | +0.032 | -0.011 | -0.18 | 3 | 0.564 | 0.044 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vol_alto | 82 | +0.025 | -0.017 | -0.18 | 3 | 0.580 | 0.043 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vol_alto | 82 | +0.008 | -0.034 | -0.43 | 1 | 0.647 | 0.043 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos_hacia | 135 | +0.011 | -0.033 | -0.48 | 1 | 0.700 | 0.043 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos | 97 | +0.002 | -0.041 | -0.51 | 2 | 0.700 | 0.043 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_lejos_hacia | 67 | -0.017 | -0.062 | -0.64 | 2 | 0.744 | 0.045 | no |

Real − control (misma ejecución, R neto): IMP_ESF_ALTO_CONT vs IMP_ESF_ALTO_REV P_obj_stop_fin_t: +0.045; REV_ESF_ALTO_CONT vs REV_ESF_ALTO_FADE P_obj_stop_fin_t: -0.034

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| REV_ESF_ALTO_FADE | vwapNY_contra | +1.33 | +0.33 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| IMP_ESF_ALTO_CONT | dist_lejos | +1.20 | +0.21 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_FADE | vwap_ambos_contra | +0.95 | -0.04 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_FADE | vwapNY_lejos | +0.90 | -0.10 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_FADE | vwapNY_lejos_hacia | +0.43 | -0.56 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:CL/DESC — 5845 eventos, 54 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.97, p95 2.92.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vol_alto | 31 | +0.207 | +0.173 | +1.20 | 3 | 0.126 | 0.034 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_lejos | 41 | +0.185 | +0.152 | +0.96 | 4 | 0.183 | 0.035 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_hacia | 59 | +0.109 | +0.075 | +0.85 | 3 | 0.221 | 0.033 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwap_ambos_contra | 436 | +0.063 | +0.029 | +0.85 | 3 | 0.208 | 0.033 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_contra | 106 | +0.072 | +0.037 | +0.64 | 4 | 0.259 | 0.034 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_hacia | 92 | +0.076 | +0.040 | +0.60 | 3 | 0.273 | 0.035 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwapNY_contra | 1012 | +0.045 | +0.011 | +0.50 | 4 | 0.314 | 0.032 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwapNY_lejos | 549 | +0.049 | +0.015 | +0.49 | 4 | 0.305 | 0.032 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_contra | 45 | +0.070 | +0.036 | +0.31 | 2 | 0.397 | 0.034 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos | 40 | +0.058 | +0.026 | +0.21 | 3 | 0.434 | 0.033 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwap_ambos_hacia | 81 | +0.049 | +0.014 | +0.19 | 3 | 0.424 | 0.035 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | path_alto | 54 | +0.039 | +0.003 | +0.03 | 2 | 0.481 | 0.034 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwapD_contra | 606 | +0.035 | +0.001 | +0.03 | 3 | 0.510 | 0.033 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_media | 919 | +0.033 | -0.001 | -0.05 | 2 | 0.518 | 0.033 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | velas_altas | 149 | +0.027 | -0.007 | -0.15 | 2 | 0.571 | 0.034 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | path_alto | 54 | +0.022 | -0.014 | -0.17 | 2 | 0.571 | 0.034 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_lejos | 40 | +0.004 | -0.028 | -0.18 | 1 | 0.540 | 0.034 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwap_ambos_contra | 34 | +0.006 | -0.028 | -0.19 | 2 | 0.556 | 0.035 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | todos | 151 | +0.023 | -0.012 | -0.24 | 1 | 0.596 | 0.034 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos | 41 | -0.022 | -0.054 | -0.45 | 2 | 0.663 | 0.035 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwap_ambos_contra | 81 | +0.001 | -0.035 | -0.50 | 2 | 0.688 | 0.035 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwap_ambos_hacia | 34 | -0.034 | -0.068 | -0.62 | 1 | 0.737 | 0.035 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | dist_lejos | 75 | -0.017 | -0.053 | -0.65 | 3 | 0.733 | 0.034 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwapNY_lejos_hacia | 305 | +0.007 | -0.027 | -0.73 | 2 | 0.778 | 0.032 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_lejos_hacia | 33 | -0.080 | -0.114 | -0.78 | 2 | 0.782 | 0.034 | no |

Real − control (misma ejecución, R neto): REV_ESF_ALTO_CONT vs REV_ESF_ALTO_FADE P_obj_stop_fin_t: +0.033; IMP_ESF_ALTO_CONT vs IMP_ESF_ALTO_REV P_obj_stop_fin_t: -0.020

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| REV_ESF_ALTO_FADE | vol_alto | +1.20 | +0.21 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_FADE | vwapD_lejos | +0.96 | -0.03 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_CONT | vwapD_hacia | +0.85 | -0.14 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| IMP_ESF_ALTO_REV | vwap_ambos_contra | +0.85 | -0.14 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_CONT | vwapNY_contra | +0.64 | -0.35 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:ES/DESC — 5024 eventos, 54 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.91, p95 2.85.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos | 48 | +0.170 | +0.102 | +0.68 | 4 | 0.249 | 0.071 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vol_alto | 34 | +0.164 | +0.108 | +0.54 | 3 | 0.286 | 0.050 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_hacia | 57 | +0.106 | +0.039 | +0.32 | 2 | 0.362 | 0.070 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_media | 826 | +0.075 | +0.010 | +0.29 | 3 | 0.398 | 0.061 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos | 48 | +0.104 | +0.038 | +0.25 | 2 | 0.404 | 0.070 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_contra | 114 | +0.064 | +0.003 | +0.03 | 2 | 0.506 | 0.054 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_hacia | 89 | +0.030 | -0.035 | -0.34 | 2 | 0.629 | 0.058 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | velas_altas | 143 | +0.035 | -0.031 | -0.37 | 3 | 0.639 | 0.062 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | path_alto | 58 | +0.009 | -0.055 | -0.40 | 2 | 0.661 | 0.065 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | todos | 146 | +0.032 | -0.033 | -0.40 | 2 | 0.661 | 0.061 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | dist_lejos | 60 | -0.008 | -0.075 | -0.46 | 2 | 0.666 | 0.063 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwap_ambos_hacia | 86 | +0.013 | -0.050 | -0.50 | 2 | 0.684 | 0.057 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_contra | 32 | +0.002 | -0.079 | -0.54 | 3 | 0.707 | 0.076 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_lejos_hacia | 46 | -0.025 | -0.092 | -0.60 | 2 | 0.731 | 0.069 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwap_ambos_contra | 86 | -0.009 | -0.072 | -0.66 | 1 | 0.754 | 0.055 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_contra | 89 | -0.015 | -0.079 | -0.74 | 1 | 0.773 | 0.058 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_lejos | 48 | -0.050 | -0.117 | -0.78 | 2 | 0.776 | 0.070 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwapD_lejos | 680 | +0.037 | -0.029 | -0.83 | 2 | 0.810 | 0.063 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_lejos | 60 | -0.036 | -0.104 | -0.83 | 1 | 0.781 | 0.066 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_hacia | 114 | -0.013 | -0.075 | -0.85 | 1 | 0.807 | 0.054 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos_hacia | 96 | -0.041 | -0.100 | -0.87 | 1 | 0.799 | 0.054 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | velas_altas | 143 | -0.001 | -0.067 | -0.90 | 1 | 0.806 | 0.067 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos_hacia | 84 | -0.044 | -0.103 | -0.90 | 2 | 0.813 | 0.049 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vol_alto | 34 | -0.138 | -0.192 | -0.97 | 3 | 0.843 | 0.047 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | todos | 146 | -0.010 | -0.076 | -1.01 | 1 | 0.847 | 0.064 | no |

Real − control (misma ejecución, R neto): REV_ESF_ALTO_CONT vs REV_ESF_ALTO_FADE P_obj_stop_fin_t: +0.043; IMP_ESF_ALTO_CONT vs IMP_ESF_ALTO_REV P_obj_stop_fin_t: +0.040

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| REV_ESF_ALTO_CONT | vwapNY_lejos | +0.68 | -0.31 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_FADE | vol_alto | +0.54 | -0.45 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_CONT | vwapD_hacia | +0.32 | -0.67 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| IMP_ESF_ALTO_CONT | dist_media | +0.29 | -0.70 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_CONT | vwapD_lejos | +0.25 | -0.74 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:GC/DESC — 6255 eventos, 57 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.89, p95 2.90.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_lejos | 100 | +0.158 | +0.100 | +1.05 | 3 | 0.145 | 0.056 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos | 1257 | +0.077 | +0.018 | +0.71 | 3 | 0.252 | 0.056 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwap_ambos_contra | 1433 | +0.064 | +0.004 | +0.17 | 2 | 0.429 | 0.056 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_media | 1049 | +0.056 | -0.004 | -0.13 | 3 | 0.543 | 0.056 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_contra | 67 | +0.040 | -0.019 | -0.22 | 3 | 0.601 | 0.059 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos | 896 | +0.049 | -0.010 | -0.36 | 2 | 0.626 | 0.056 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwap_ambos_hacia | 49 | +0.020 | -0.039 | -0.39 | 2 | 0.659 | 0.059 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_contra | 2201 | +0.051 | -0.008 | -0.40 | 4 | 0.640 | 0.056 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vol_alto | 63 | +0.020 | -0.042 | -0.41 | 2 | 0.671 | 0.060 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_hacia | 150 | +0.037 | -0.025 | -0.42 | 2 | 0.642 | 0.057 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | velas_altas | 241 | +0.042 | -0.020 | -0.45 | 2 | 0.659 | 0.059 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_contra | 96 | +0.032 | -0.032 | -0.47 | 2 | 0.661 | 0.062 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_contra | 1638 | +0.049 | -0.011 | -0.48 | 1 | 0.679 | 0.056 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwap_ambos_contra | 49 | +0.004 | -0.055 | -0.54 | 2 | 0.692 | 0.059 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_hacia | 179 | +0.033 | -0.031 | -0.58 | 1 | 0.722 | 0.059 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwap_ambos_hacia | 132 | +0.023 | -0.039 | -0.60 | 1 | 0.723 | 0.057 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | todos | 246 | +0.035 | -0.028 | -0.62 | 2 | 0.724 | 0.059 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | path_alto | 91 | +0.009 | -0.053 | -0.68 | 1 | 0.734 | 0.060 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos | 100 | +0.009 | -0.055 | -0.72 | 2 | 0.773 | 0.059 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwap_ambos_contra | 428 | +0.026 | -0.033 | -0.80 | 2 | 0.777 | 0.055 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwapD_contra | 633 | +0.033 | -0.026 | -0.83 | 1 | 0.792 | 0.056 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_hacia | 67 | -0.011 | -0.070 | -0.84 | 1 | 0.790 | 0.059 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_hacia | 96 | +0.006 | -0.058 | -0.84 | 1 | 0.813 | 0.062 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos | 100 | -0.021 | -0.084 | -1.20 | 2 | 0.892 | 0.058 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos_hacia | 426 | +0.008 | -0.049 | -1.43 | 0 | 0.924 | 0.053 | no |

Real − control (misma ejecución, R neto): IMP_ESF_ALTO_CONT vs IMP_ESF_ALTO_REV P_obj_stop_fin_t: +0.050; REV_ESF_ALTO_CONT vs REV_ESF_ALTO_FADE P_obj_stop_fin_t: -0.067

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| IMP_ESF_ALTO_CONT | dist_lejos | +1.05 | +0.05 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| IMP_ESF_ALTO_CONT | vwapD_lejos | +0.71 | -0.28 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| IMP_ESF_ALTO_CONT | vwap_ambos_contra | +0.17 | -0.82 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| IMP_ESF_ALTO_CONT | dist_media | -0.13 | -1.12 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_FADE | vwapNY_contra | -0.22 | -1.22 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:NQ/DESC — 5407 eventos, 54 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.88, p95 2.82.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos | 45 | +0.299 | +0.259 | +1.27 | 3 | 0.112 | 0.027 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vol_alto | 39 | +0.184 | +0.139 | +0.82 | 4 | 0.211 | 0.042 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos | 40 | +0.183 | +0.145 | +0.75 | 3 | 0.221 | 0.034 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos_hacia | 106 | +0.102 | +0.061 | +0.64 | 2 | 0.269 | 0.034 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_media | 890 | +0.056 | +0.009 | +0.28 | 3 | 0.411 | 0.044 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | velas_altas | 153 | +0.052 | +0.004 | +0.05 | 1 | 0.471 | 0.047 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwap_ambos_contra | 89 | +0.052 | +0.006 | +0.05 | 2 | 0.499 | 0.044 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_contra | 92 | +0.051 | +0.006 | +0.05 | 2 | 0.487 | 0.043 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | path_alto | 54 | +0.048 | +0.006 | +0.04 | 2 | 0.487 | 0.029 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vol_alto | 39 | +0.049 | +0.004 | +0.02 | 3 | 0.503 | 0.042 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | todos | 156 | +0.039 | -0.009 | -0.11 | 1 | 0.539 | 0.046 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos_hacia | 104 | +0.029 | -0.012 | -0.13 | 2 | 0.580 | 0.035 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | dist_lejos | 65 | +0.025 | -0.022 | -0.16 | 2 | 0.567 | 0.039 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_lejos | 684 | +0.035 | -0.009 | -0.22 | 2 | 0.590 | 0.036 | no |
| IMP_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_lejos | 485 | +0.034 | -0.012 | -0.25 | 2 | 0.601 | 0.040 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_lejos_hacia | 40 | -0.004 | -0.043 | -0.26 | 2 | 0.616 | 0.034 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapNY_lejos | 40 | -0.004 | -0.043 | -0.26 | 2 | 0.616 | 0.034 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapD_hacia | 64 | +0.020 | -0.030 | -0.27 | 1 | 0.603 | 0.056 | no |
| REV_ESF_ALTO_CONT | P_obj_stop_fin_t | vwapNY_contra | 127 | +0.013 | -0.034 | -0.37 | 1 | 0.648 | 0.046 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwapNY_contra | 675 | +0.028 | -0.013 | -0.39 | 1 | 0.647 | 0.036 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | path_alto | 54 | -0.032 | -0.074 | -0.56 | 2 | 0.726 | 0.030 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | vwap_ambos_contra | 479 | +0.017 | -0.024 | -0.58 | 1 | 0.733 | 0.036 | no |
| IMP_ESF_ALTO_REV | P_obj_stop_fin_t | dist_lejos | 65 | -0.044 | -0.090 | -0.67 | 2 | 0.750 | 0.038 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwap_ambos_hacia | 89 | -0.029 | -0.075 | -0.75 | 2 | 0.763 | 0.044 | no |
| REV_ESF_ALTO_FADE | P_obj_stop_fin_t | vwapD_hacia | 92 | -0.031 | -0.077 | -0.77 | 1 | 0.770 | 0.043 | no |

Real − control (misma ejecución, R neto): REV_ESF_ALTO_CONT vs REV_ESF_ALTO_FADE P_obj_stop_fin_t: +0.071; IMP_ESF_ALTO_CONT vs IMP_ESF_ALTO_REV P_obj_stop_fin_t: -0.021

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| REV_ESF_ALTO_CONT | vwapD_lejos | +1.27 | +0.28 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_FADE | vol_alto | +0.81 | -0.17 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_ESF_ALTO_CONT | vwapNY_lejos | +0.75 | -0.24 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| IMP_ESF_ALTO_CONT | vwapD_lejos_hacia | +0.64 | -0.35 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| IMP_ESF_ALTO_CONT | dist_media | +0.28 | -0.71 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

