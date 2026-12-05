# Exploración — edgelab.research.orb_v3_mecanica (NO confirma nada)

Generado por `edgelab/research/analizar_tabla.py`. Una celda por debajo del percentil 95 del nulo de la búsqueda no se distingue
del azar; las de fricción > 0.08 R no son elegibles. Lo que se congele se prueba en datos no mirados (`congelar`).

## todos — 112366 eventos, 155 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.24, p95 3.15.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| OR30_CONSOL | P_obj_stop_fin_t | vwap_ambos_hacia | 119 | +0.117 | +0.073 | +1.12 | 3 | 0.136 | 0.040 | no |
| OR30_CONSOL | P_obj_stop_fin_t | vwapD_hacia | 284 | +0.088 | +0.045 | +1.12 | 2 | 0.125 | 0.037 | no |
| OR30_CONSOL | P_obj_stop_fin_t | prev_range | 2250 | +0.057 | +0.013 | +0.84 | 3 | 0.199 | 0.039 | no |
| OR30_RETRO | P_obj_stop_fin_t | vwapNY_lejos_hacia | 374 | +0.068 | +0.026 | +0.63 | 3 | 0.270 | 0.039 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | vwapD_lejos_hacia | 35 | +0.114 | +0.067 | +0.60 | 2 | 0.273 | 0.047 | no |
| OR15_CONSOL | P_obj_stop_fin_t | vwapNY_lejos_hacia | 71 | +0.073 | +0.035 | +0.38 | 3 | 0.346 | 0.036 | no |
| OR30_CONSOL | P_obj_stop_fin_t | vwapNY_lejos_hacia | 42 | +0.079 | +0.045 | +0.38 | 1 | 0.376 | 0.029 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_inside | 901 | +0.048 | +0.005 | +0.19 | 3 | 0.401 | 0.038 | no |
| OR30_CONSOL | P_obj_stop_fin_t | vwapNY_hacia | 394 | +0.047 | +0.007 | +0.18 | 4 | 0.436 | 0.038 | no |
| OR15_CONSOL | P_obj_stop_fin_t | vwap_ambos_hacia | 219 | +0.051 | +0.005 | +0.09 | 2 | 0.491 | 0.041 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_range | 2337 | +0.043 | -0.001 | -0.08 | 3 | 0.534 | 0.040 | no |
| OR15_CONSOL | P_obj_stop_fin_t | mecha_grande | 460 | +0.037 | -0.003 | -0.08 | 2 | 0.532 | 0.035 | no |
| OR15_M5_DIR | P_obj_stop_fin_t | prev_range | 4757 | +0.044 | -0.001 | -0.10 | 3 | 0.549 | 0.041 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | prev_range | 4807 | +0.043 | -0.002 | -0.21 | 2 | 0.572 | 0.041 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | prev_range | 4762 | +0.042 | -0.003 | -0.26 | 2 | 0.614 | 0.041 | no |
| OR30_RETRO | P_obj_stop_fin_t | prev_range | 4555 | +0.041 | -0.004 | -0.36 | 2 | 0.644 | 0.040 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_range | 1724 | +0.041 | -0.010 | -0.44 | 3 | 0.674 | 0.047 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vwapD_lejos_hacia | 80 | -0.011 | -0.056 | -0.48 | 2 | 0.687 | 0.042 | no |
| OR15_RETRO | P_obj_stop_fin_t | prev_range | 4597 | +0.040 | -0.006 | -0.48 | 1 | 0.679 | 0.041 | no |
| OR30_RETRO | P_obj_stop_fin_t | vwapNY_hacia | 1762 | +0.032 | -0.009 | -0.50 | 3 | 0.689 | 0.039 | no |
| OR15_RETRO | P_obj_stop_fin_t | mecha_grande | 3142 | +0.037 | -0.008 | -0.55 | 2 | 0.730 | 0.039 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | vwapNY_lejos_hacia | 314 | +0.011 | -0.029 | -0.61 | 2 | 0.725 | 0.038 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vwap_ambos_hacia | 396 | +0.016 | -0.029 | -0.66 | 2 | 0.761 | 0.040 | no |
| OR15_RETRO | P_obj_stop_fin_t | vwapNY_lejos_hacia | 724 | +0.017 | -0.022 | -0.72 | 2 | 0.765 | 0.035 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | vwapNY_lejos_hacia | 665 | +0.012 | -0.027 | -0.84 | 2 | 0.815 | 0.036 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| OR30_CONSOL | vwap_ambos_hacia | +1.12 | +0.01 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_CONSOL | vwapD_hacia | +1.12 | +0.01 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_CONSOL | prev_range | +0.84 | -0.27 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_RETRO | vwapNY_lejos_hacia | +0.63 | -0.48 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_M5_DIR | vwapD_lejos_hacia | +0.60 | -0.51 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:6E/DESC — 23845 eventos, 148 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.15, p95 3.08.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| OR30_CONSOL | P_obj_stop_fin_t | prev_inside | 203 | +0.131 | +0.093 | +1.55 | 4 | 0.063 | 0.035 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_inside | 203 | +0.109 | +0.073 | +1.28 | 4 | 0.082 | 0.033 | no |
| OR30_RETRO | P_obj_stop_fin_t | prev_inside | 439 | +0.087 | +0.049 | +1.24 | 4 | 0.109 | 0.036 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | prev_inside | 445 | +0.086 | +0.049 | +1.23 | 3 | 0.105 | 0.035 | no |
| OR15_RETRO | P_obj_stop_fin_t | vwap_ambos_hacia | 488 | +0.082 | +0.045 | +1.18 | 3 | 0.115 | 0.036 | no |
| OR15_CONSOL | P_obj_stop_fin_t | vwap_ambos_hacia | 71 | +0.125 | +0.090 | +0.94 | 4 | 0.186 | 0.029 | no |
| OR15_RETRO | P_obj_stop_fin_t | vwapD_hacia | 589 | +0.068 | +0.031 | +0.91 | 3 | 0.192 | 0.036 | no |
| OR15_CONSOL | P_obj_stop_fin_t | vwapD_hacia | 88 | +0.115 | +0.080 | +0.90 | 3 | 0.199 | 0.033 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vwapD_hacia | 32 | +0.182 | +0.144 | +0.83 | 2 | 0.198 | 0.038 | no |
| OR15_CONSOL | P_obj_stop_fin_t | vwapNY_lejos_hacia | 53 | +0.124 | +0.091 | +0.82 | 3 | 0.222 | 0.028 | no |
| OR30_RETRO | P_obj_stop_fin_t | mecha_grande | 728 | +0.061 | +0.023 | +0.73 | 3 | 0.230 | 0.037 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_range | 74 | +0.099 | +0.061 | +0.60 | 4 | 0.274 | 0.037 | no |
| OR30_CONSOL | P_obj_stop_fin_t | mecha_grande | 90 | +0.085 | +0.044 | +0.58 | 4 | 0.277 | 0.043 | no |
| OR15_M5_DIR | P_obj_stop_fin_t | vela_grande | 454 | +0.062 | +0.023 | +0.54 | 4 | 0.306 | 0.039 | no |
| OR15_RETRO | P_obj_stop_fin_t | mecha_grande | 714 | +0.052 | +0.013 | +0.43 | 3 | 0.358 | 0.038 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | prev_compresion | 1126 | +0.048 | +0.010 | +0.40 | 3 | 0.337 | 0.037 | no |
| OR30_RETRO | P_obj_stop_fin_t | prev_compresion | 1107 | +0.048 | +0.010 | +0.40 | 3 | 0.351 | 0.038 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | prev_range | 1024 | +0.048 | +0.009 | +0.35 | 3 | 0.368 | 0.038 | no |
| OR30_RETRO | P_obj_stop_fin_t | vwapNY_lejos_hacia | 206 | +0.054 | +0.019 | +0.30 | 2 | 0.379 | 0.032 | no |
| OR30_CONSOL | P_obj_stop_fin_t | mecha_chica | 1297 | +0.044 | +0.006 | +0.28 | 3 | 0.379 | 0.037 | no |
| OR30_CONSOL | P_obj_stop_fin_t | vwap_ambos_hacia | 36 | +0.070 | +0.038 | +0.27 | 2 | 0.391 | 0.028 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | vela_grande | 511 | +0.048 | +0.009 | +0.25 | 3 | 0.403 | 0.039 | no |
| OR15_RETRO | P_obj_stop_fin_t | vwapNY_lejos_hacia | 314 | +0.047 | +0.011 | +0.22 | 2 | 0.401 | 0.033 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | prev_compresion | 1155 | +0.043 | +0.005 | +0.20 | 2 | 0.410 | 0.038 | no |
| OR15_M5_DIR | P_obj_stop_fin_t | prev_range | 1030 | +0.044 | +0.005 | +0.19 | 2 | 0.430 | 0.038 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| OR30_CONSOL | prev_inside | +1.55 | +0.44 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR15_CONSOL | prev_inside | +1.28 | +0.18 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_RETRO | prev_inside | +1.24 | +0.14 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_M5_DIR | prev_inside | +1.23 | +0.13 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR15_RETRO | vwap_ambos_hacia | +1.18 | +0.07 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:CL/DESC — 21892 eventos, 144 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.21, p95 3.15.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| OR30_CONSOL | P_obj_stop_fin_t | vwapD_hacia | 76 | +0.208 | +0.178 | +2.36 | 4 | 0.011 | 0.030 | no |
| OR30_CONSOL | P_obj_stop_fin_t | prev_range | 439 | +0.090 | +0.060 | +1.88 | 5 | 0.029 | 0.028 | no |
| OR15_CONSOL | P_obj_stop_fin_t | vela_grande | 695 | +0.080 | +0.048 | +1.72 | 5 | 0.054 | 0.030 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_range | 453 | +0.083 | +0.053 | +1.66 | 4 | 0.053 | 0.029 | no |
| OR30_RETRO | P_obj_stop_fin_t | vwapNY_hacia | 252 | +0.099 | +0.069 | +1.46 | 3 | 0.066 | 0.029 | no |
| OR30_CONSOL | P_obj_stop_fin_t | vwapNY_hacia | 38 | +0.213 | +0.179 | +1.44 | 3 | 0.079 | 0.034 | no |
| OR30_CONSOL | P_obj_stop_fin_t | mecha_chica | 1232 | +0.052 | +0.022 | +1.12 | 5 | 0.127 | 0.029 | no |
| OR15_CONSOL | P_obj_stop_fin_t | vwapD_lejos | 1103 | +0.051 | +0.021 | +1.01 | 4 | 0.148 | 0.029 | no |
| OR15_CONSOL | P_obj_stop_fin_t | mecha_chica | 1255 | +0.050 | +0.020 | +1.00 | 4 | 0.150 | 0.029 | no |
| OR30_CONSOL | P_obj_stop_fin_t | vwapD_lejos | 1149 | +0.049 | +0.020 | +0.98 | 3 | 0.171 | 0.029 | no |
| OR30_CONSOL | P_obj_stop_fin_t | vela_grande | 730 | +0.055 | +0.024 | +0.90 | 3 | 0.183 | 0.030 | no |
| OR30_RETRO | P_obj_stop_fin_t | vela_grande | 483 | +0.061 | +0.031 | +0.81 | 3 | 0.216 | 0.029 | no |
| OR15_CONSOL | P_obj_stop_fin_t | vwapD_hacia | 103 | +0.087 | +0.057 | +0.79 | 3 | 0.204 | 0.029 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | vela_grande | 1455 | +0.046 | +0.015 | +0.72 | 3 | 0.242 | 0.030 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | vwapNY_hacia | 52 | +0.099 | +0.072 | +0.71 | 4 | 0.236 | 0.026 | no |
| OR30_RETRO | P_obj_stop_fin_t | vwap_ambos_hacia | 42 | +0.117 | +0.089 | +0.67 | 3 | 0.260 | 0.027 | no |
| OR30_CONSOL | P_obj_stop_fin_t | todos | 1479 | +0.042 | +0.012 | +0.66 | 3 | 0.246 | 0.029 | no |
| OR15_CONSOL | P_obj_stop_fin_t | vwapNY_lejos | 1338 | +0.042 | +0.012 | +0.64 | 3 | 0.251 | 0.029 | no |
| OR30_CONSOL | P_obj_stop_fin_t | prev_compresion | 598 | +0.046 | +0.017 | +0.63 | 2 | 0.265 | 0.028 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_compresion | 614 | +0.044 | +0.014 | +0.52 | 2 | 0.298 | 0.029 | no |
| OR30_CONSOL | P_obj_stop_fin_t | vwapNY_contra | 1441 | +0.037 | +0.007 | +0.40 | 3 | 0.334 | 0.029 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | prev_trend | 1024 | +0.037 | +0.007 | +0.31 | 2 | 0.370 | 0.029 | no |
| OR15_CONSOL | P_obj_stop_fin_t | todos | 1525 | +0.035 | +0.005 | +0.29 | 4 | 0.396 | 0.029 | no |
| OR30_RETRO | P_obj_stop_fin_t | mecha_grande | 592 | +0.039 | +0.009 | +0.29 | 4 | 0.396 | 0.029 | no |
| OR30_RETRO | P_obj_stop_fin_t | prev_trend | 1002 | +0.036 | +0.006 | +0.28 | 3 | 0.392 | 0.029 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| OR30_CONSOL | vwapD_hacia | +2.36 | +1.25 | `C3` | 0.25 | `CONDICIONAL_DECORR_C3` | +0.06 / +0.18 |
| OR30_CONSOL | prev_range | +1.88 | +0.77 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR15_CONSOL | vela_grande | +1.72 | +0.62 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR15_CONSOL | prev_range | +1.66 | +0.55 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_RETRO | vwapNY_hacia | +1.46 | +0.35 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:ES/DESC — 22404 eventos, 129 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.05, p95 2.92.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| OR30_M5_DIR | P_obj_stop_fin_t | prev_range | 928 | +0.085 | +0.024 | +0.93 | 3 | 0.169 | 0.063 | no |
| OR30_CONSOL | P_obj_stop_fin_t | prev_range | 455 | +0.088 | +0.029 | +0.86 | 3 | 0.198 | 0.059 | no |
| OR30_RETRO | P_obj_stop_fin_t | prev_range | 904 | +0.082 | +0.020 | +0.78 | 2 | 0.214 | 0.064 | no |
| OR15_M5_DIR | P_obj_stop_fin_t | prev_range | 906 | +0.081 | +0.019 | +0.72 | 3 | 0.239 | 0.063 | no |
| OR15_RETRO | P_obj_stop_fin_t | prev_range | 888 | +0.074 | +0.011 | +0.43 | 1 | 0.352 | 0.064 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vela_grande | 238 | +0.079 | +0.007 | +0.11 | 3 | 0.480 | 0.075 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | prev_range | 913 | +0.062 | +0.001 | +0.02 | 2 | 0.493 | 0.063 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vwapD_hacia | 264 | +0.043 | -0.015 | -0.24 | 3 | 0.612 | 0.058 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_expansion | 345 | +0.046 | -0.015 | -0.25 | 2 | 0.598 | 0.061 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_inside | 162 | +0.047 | -0.014 | -0.27 | 3 | 0.615 | 0.061 | no |
| OR30_RETRO | P_obj_stop_fin_t | vwapD_hacia | 74 | +0.028 | -0.022 | -0.29 | 3 | 0.619 | 0.040 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vwapD_lejos | 767 | +0.059 | -0.011 | -0.33 | 1 | 0.623 | 0.073 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_cierre_ext | 810 | +0.054 | -0.012 | -0.37 | 2 | 0.649 | 0.068 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_range | 448 | +0.050 | -0.020 | -0.46 | 1 | 0.686 | 0.073 | no |
| OR15_RETRO | P_obj_stop_fin_t | prev_expansion | 497 | +0.039 | -0.020 | -0.46 | 3 | 0.671 | 0.057 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_range | 458 | +0.043 | -0.018 | -0.51 | 2 | 0.681 | 0.059 | no |
| OR15_CONSOL | P_obj_stop_fin_t | mecha_grande | 113 | +0.014 | -0.039 | -0.55 | 2 | 0.707 | 0.041 | no |
| OR30_CONSOL | P_obj_stop_fin_t | mecha_grande | 124 | +0.013 | -0.042 | -0.69 | 2 | 0.759 | 0.047 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | prev_expansion | 501 | +0.023 | -0.035 | -0.83 | 1 | 0.793 | 0.057 | no |
| OR15_M5_DIR | P_obj_stop_fin_t | prev_expansion | 495 | +0.019 | -0.040 | -0.92 | 2 | 0.822 | 0.056 | no |
| OR15_RETRO | P_obj_stop_fin_t | mecha_grande | 687 | +0.032 | -0.028 | -0.97 | 1 | 0.816 | 0.060 | no |
| OR30_RETRO | P_obj_stop_fin_t | prev_expansion | 502 | +0.019 | -0.039 | -0.99 | 0 | 0.842 | 0.057 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_trend | 475 | +0.022 | -0.043 | -1.00 | 1 | 0.833 | 0.067 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | vwapD_hacia | 67 | -0.026 | -0.071 | -1.00 | 2 | 0.852 | 0.033 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | mecha_grande | 289 | +0.000 | -0.060 | -1.19 | 2 | 0.887 | 0.061 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| OR30_M5_DIR | prev_range | +0.93 | -0.16 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_CONSOL | prev_range | +0.86 | -0.23 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_RETRO | prev_range | +0.78 | -0.31 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR15_M5_DIR | prev_range | +0.72 | -0.37 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR15_RETRO | prev_range | +0.43 | -0.66 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:GC/DESC — 21666 eventos, 152 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.15, p95 3.16.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| OR30_CONSOL | P_obj_stop_fin_t | vwapD_hacia | 107 | +0.124 | +0.070 | +1.13 | 4 | 0.136 | 0.051 | no |
| OR30_CONSOL | P_obj_stop_fin_t | vwapNY_hacia | 72 | +0.110 | +0.061 | +0.90 | 4 | 0.172 | 0.045 | no |
| OR30_CONSOL | P_obj_stop_fin_t | prev_inside | 188 | +0.072 | +0.023 | +0.46 | 3 | 0.324 | 0.047 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | vwapNY_lejos_hacia | 94 | +0.082 | +0.029 | +0.39 | 3 | 0.349 | 0.049 | no |
| OR30_RETRO | P_obj_stop_fin_t | vwapNY_lejos_hacia | 150 | +0.074 | +0.020 | +0.39 | 3 | 0.345 | 0.051 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_inside | 161 | +0.077 | +0.018 | +0.23 | 3 | 0.409 | 0.055 | no |
| OR15_CONSOL | P_obj_stop_fin_t | mecha_grande | 72 | +0.067 | +0.020 | +0.23 | 3 | 0.411 | 0.043 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_inside | 193 | +0.058 | +0.006 | +0.12 | 3 | 0.447 | 0.048 | no |
| OR15_RETRO | P_obj_stop_fin_t | mecha_grande | 572 | +0.048 | -0.005 | -0.17 | 3 | 0.576 | 0.050 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | vwapD_lejos_hacia | 46 | +0.042 | -0.016 | -0.18 | 2 | 0.570 | 0.057 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | mecha_grande | 229 | +0.041 | -0.012 | -0.25 | 2 | 0.599 | 0.050 | no |
| OR15_RETRO | P_obj_stop_fin_t | vela_grande | 504 | +0.040 | -0.012 | -0.35 | 3 | 0.627 | 0.050 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_range | 335 | +0.031 | -0.028 | -0.59 | 2 | 0.724 | 0.055 | no |
| OR15_CONSOL | P_obj_stop_fin_t | vwapNY_lejos | 951 | +0.038 | -0.014 | -0.60 | 3 | 0.711 | 0.047 | no |
| OR30_CONSOL | P_obj_stop_fin_t | mecha_grande | 63 | -0.011 | -0.058 | -0.60 | 1 | 0.720 | 0.044 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_cierre_ext | 675 | +0.033 | -0.018 | -0.65 | 2 | 0.730 | 0.047 | no |
| OR15_M5_DIR | P_obj_stop_fin_t | vwapD_lejos_hacia | 57 | -0.002 | -0.058 | -0.67 | 3 | 0.750 | 0.053 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_trend | 430 | +0.028 | -0.023 | -0.68 | 2 | 0.747 | 0.048 | no |
| OR30_RETRO | P_obj_stop_fin_t | vela_grande | 556 | +0.030 | -0.022 | -0.71 | 1 | 0.755 | 0.048 | no |
| OR15_RETRO | P_obj_stop_fin_t | vwapNY_lejos_hacia | 188 | +0.014 | -0.040 | -0.76 | 1 | 0.774 | 0.051 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vwap_ambos_hacia | 208 | +0.011 | -0.047 | -0.81 | 1 | 0.797 | 0.054 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vwapD_hacia | 244 | +0.015 | -0.043 | -0.82 | 2 | 0.785 | 0.054 | no |
| OR30_CONSOL | P_obj_stop_fin_t | prev_expansion | 193 | +0.008 | -0.043 | -0.82 | 3 | 0.788 | 0.047 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | prev_inside | 445 | +0.024 | -0.030 | -0.89 | 1 | 0.802 | 0.049 | no |
| OR30_CONSOL | P_obj_stop_fin_t | prev_compresion | 625 | +0.028 | -0.021 | -0.89 | 1 | 0.818 | 0.046 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| OR30_CONSOL | vwapD_hacia | +1.13 | +0.02 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_CONSOL | vwapNY_hacia | +0.90 | -0.21 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_CONSOL | prev_inside | +0.46 | -0.65 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_M5_DIR | vwapNY_lejos_hacia | +0.39 | -0.72 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_RETRO | vwapNY_lejos_hacia | +0.39 | -0.72 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:NQ/DESC — 22559 eventos, 127 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.03, p95 3.08.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| OR15_CONSOL | P_obj_stop_fin_t | vwapNY_hacia | 36 | +0.184 | +0.146 | +1.30 | 5 | 0.087 | 0.040 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | prev_range | 902 | +0.074 | +0.030 | +1.16 | 3 | 0.107 | 0.043 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_range | 473 | +0.074 | +0.033 | +1.05 | 3 | 0.147 | 0.039 | no |
| OR15_CONSOL | P_obj_stop_fin_t | mecha_grande | 119 | +0.081 | +0.051 | +0.93 | 3 | 0.176 | 0.014 | no |
| OR15_M5_DIR | P_obj_stop_fin_t | prev_range | 913 | +0.065 | +0.021 | +0.82 | 3 | 0.208 | 0.043 | no |
| OR30_M5_DIR | P_obj_stop_fin_t | prev_range | 914 | +0.060 | +0.016 | +0.70 | 3 | 0.241 | 0.043 | no |
| OR30_CONSOL | P_obj_stop_fin_t | prev_range | 448 | +0.062 | +0.021 | +0.70 | 3 | 0.243 | 0.037 | no |
| OR15_RETRO | P_obj_stop_fin_t | prev_range | 863 | +0.056 | +0.012 | +0.46 | 2 | 0.326 | 0.043 | no |
| OR30_RETRO | P_obj_stop_fin_t | prev_range | 844 | +0.052 | +0.009 | +0.38 | 2 | 0.345 | 0.042 | no |
| OR30_RETRO | P_obj_stop_fin_t | vwapD_hacia | 44 | +0.059 | +0.038 | +0.37 | 3 | 0.357 | 0.012 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_range | 532 | +0.048 | +0.001 | +0.02 | 2 | 0.491 | 0.047 | no |
| OR_MEZCLA_DIA | P_obj_stop_fin_t | vwapD_hacia | 98 | +0.017 | -0.008 | -0.11 | 2 | 0.540 | 0.013 | no |
| OR15_RETRO | P_obj_stop_fin_t | vwapD_hacia | 96 | +0.011 | -0.011 | -0.16 | 3 | 0.543 | 0.012 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vwapD_lejos | 1016 | +0.038 | -0.008 | -0.28 | 1 | 0.609 | 0.044 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vela_grande | 280 | +0.024 | -0.024 | -0.41 | 1 | 0.666 | 0.047 | no |
| OR15_CONSOL | P_obj_stop_fin_t | prev_inside | 171 | +0.015 | -0.025 | -0.49 | 2 | 0.683 | 0.037 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_inside | 188 | +0.002 | -0.042 | -0.65 | 3 | 0.729 | 0.043 | no |
| OR15_M5_DIR | P_obj_stop_fin_t | vwapD_hacia | 112 | -0.024 | -0.049 | -0.70 | 1 | 0.767 | 0.014 | no |
| OR15_RETRO | P_obj_stop_fin_t | mecha_grande | 561 | +0.017 | -0.024 | -0.78 | 2 | 0.784 | 0.037 | no |
| OR15_M5_DIR | P_obj_stop_fin_t | vela_grande | 1605 | +0.024 | -0.019 | -0.89 | 2 | 0.811 | 0.040 | no |
| OR15_RETRO | P_obj_stop_fin_t | vela_grande | 677 | +0.013 | -0.031 | -0.92 | 2 | 0.812 | 0.042 | no |
| OR15_M5_DIR | P_obj_stop_fin_t | prev_expansion | 483 | +0.004 | -0.038 | -0.93 | 1 | 0.819 | 0.037 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | vwapD_hacia | 236 | -0.027 | -0.059 | -0.94 | 2 | 0.831 | 0.021 | no |
| OR5_M1_DIR | P_obj_stop_fin_t | prev_expansion | 380 | -0.008 | -0.049 | -0.95 | 2 | 0.839 | 0.037 | no |
| OR30_CONSOL | P_obj_stop_fin_t | mecha_chica | 1233 | +0.021 | -0.018 | -0.95 | 3 | 0.836 | 0.036 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| OR15_CONSOL | vwapNY_hacia | +1.30 | +0.21 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR_MEZCLA_DIA | prev_range | +1.16 | +0.07 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR15_CONSOL | prev_range | +1.05 | -0.04 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR15_CONSOL | mecha_grande | +0.93 | -0.16 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR15_M5_DIR | prev_range | +0.82 | -0.27 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

