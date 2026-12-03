# Exploración — edgelab.research.campana_ema_poc (NO confirma nada)

Generado por `edgelab/research/analizar_tabla.py`. Una celda por debajo del percentil 95 del nulo de la búsqueda no se distingue
del azar; las de fricción > 0.08 R no son elegibles. Lo que se congele se prueba en datos no mirados (`congelar`).

## todos — 5163 eventos, 44 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.69, p95 3.00.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_contra | 293 | +0.086 | +0.040 | +1.10 | 4 | 0.118 | 0.039 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_contra | 330 | +0.080 | +0.035 | +1.00 | 4 | 0.142 | 0.039 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | pico_rel_chico | 93 | +0.070 | +0.021 | +0.34 | 4 | 0.369 | 0.044 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_lejos | 279 | +0.054 | +0.010 | +0.29 | 3 | 0.395 | 0.040 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_lejos | 479 | +0.051 | +0.004 | +0.17 | 3 | 0.420 | 0.042 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | rebote_fuerte | 93 | +0.061 | +0.010 | +0.13 | 3 | 0.450 | 0.048 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwap_ambos_hacia | 165 | +0.052 | +0.001 | +0.01 | 2 | 0.500 | 0.044 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_lejos_hacia | 41 | +0.055 | -0.004 | -0.03 | 2 | 0.515 | 0.049 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_hacia | 206 | +0.047 | -0.004 | -0.08 | 1 | 0.546 | 0.045 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_hacia | 243 | +0.044 | -0.004 | -0.09 | 2 | 0.517 | 0.043 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwap_ambos_contra | 480 | +0.044 | -0.004 | -0.14 | 3 | 0.539 | 0.041 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_lejos_hacia | 40 | +0.038 | -0.016 | -0.16 | 2 | 0.569 | 0.047 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | rebote_fuerte | 137 | +0.039 | -0.011 | -0.19 | 2 | 0.586 | 0.048 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapNY_lejos | 610 | +0.036 | -0.011 | -0.49 | 2 | 0.713 | 0.042 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwap_ambos_contra | 612 | +0.034 | -0.014 | -0.55 | 2 | 0.701 | 0.041 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | rebote_fuerte | 317 | +0.028 | -0.021 | -0.58 | 2 | 0.722 | 0.042 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_contra | 528 | +0.030 | -0.017 | -0.64 | 3 | 0.732 | 0.041 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_hacia | 213 | +0.015 | -0.034 | -0.72 | 2 | 0.778 | 0.042 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | pico_rel_chico | 203 | +0.014 | -0.031 | -0.80 | 1 | 0.788 | 0.041 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapNY_contra | 819 | +0.030 | -0.017 | -0.80 | 3 | 0.817 | 0.043 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | todos | 794 | +0.028 | -0.018 | -0.81 | 1 | 0.802 | 0.042 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_lejos | 117 | +0.002 | -0.050 | -0.83 | 1 | 0.807 | 0.047 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapD_contra | 658 | +0.024 | -0.023 | -0.94 | 2 | 0.859 | 0.041 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_comprimidas | 754 | +0.025 | -0.021 | -0.94 | 2 | 0.838 | 0.042 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_contra | 551 | +0.021 | -0.025 | -0.94 | 2 | 0.843 | 0.041 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| CAMP_EMA20_50 | vwap_ambos_contra | +1.10 | +0.14 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA20_50 | vwapD_contra | +1.00 | +0.03 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA20_50 | pico_rel_chico | +0.34 | -0.62 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA20_50 | vwapNY_lejos | +0.29 | -0.68 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA9_21 | vwapNY_lejos | +0.17 | -0.80 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:6E/DESC — 1476 eventos, 41 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.53, p95 2.68.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | pico_rel_chico | 41 | +0.076 | +0.032 | +0.42 | 3 | 0.357 | 0.045 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_lejos | 165 | +0.047 | +0.006 | +0.14 | 3 | 0.446 | 0.042 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwap_ambos_hacia | 38 | +0.020 | -0.021 | -0.20 | 2 | 0.579 | 0.041 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_lejos | 118 | +0.029 | -0.012 | -0.25 | 1 | 0.587 | 0.042 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_hacia | 83 | +0.010 | -0.032 | -0.43 | 3 | 0.661 | 0.042 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_hacia | 51 | +0.000 | -0.043 | -0.50 | 2 | 0.690 | 0.045 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_hacia | 136 | +0.013 | -0.030 | -0.67 | 2 | 0.736 | 0.042 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | pico_rel_chico | 30 | -0.027 | -0.074 | -0.76 | 2 | 0.769 | 0.044 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | rebote_fuerte | 73 | -0.018 | -0.060 | -0.89 | 2 | 0.802 | 0.041 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_hacia | 81 | -0.032 | -0.072 | -0.92 | 2 | 0.816 | 0.040 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_contra | 107 | -0.018 | -0.057 | -1.00 | 1 | 0.843 | 0.037 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_lejos | 43 | -0.053 | -0.100 | -1.03 | 2 | 0.830 | 0.047 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapNY_hacia | 70 | -0.065 | -0.105 | -1.20 | 2 | 0.879 | 0.041 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_lejos | 73 | -0.041 | -0.085 | -1.24 | 3 | 0.880 | 0.044 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_contra | 75 | -0.037 | -0.076 | -1.29 | 2 | 0.894 | 0.035 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapD_lejos | 79 | -0.053 | -0.094 | -1.40 | 2 | 0.934 | 0.040 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapNY_lejos | 181 | -0.010 | -0.051 | -1.40 | 2 | 0.919 | 0.041 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapD_hacia | 101 | -0.036 | -0.079 | -1.52 | 1 | 0.937 | 0.043 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwap_ambos_contra | 122 | -0.038 | -0.078 | -1.70 | 1 | 0.954 | 0.038 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_contra | 220 | -0.016 | -0.058 | -1.77 | 1 | 0.961 | 0.041 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | rebote_fuerte | 38 | -0.104 | -0.148 | -1.78 | 1 | 0.970 | 0.046 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwap_ambos_contra | 142 | -0.038 | -0.079 | -1.87 | 1 | 0.963 | 0.040 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_hacia | 152 | -0.040 | -0.083 | -1.88 | 1 | 0.971 | 0.042 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_alineadas_poc | 82 | -0.082 | -0.121 | -1.88 | 1 | 0.969 | 0.035 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | todos | 301 | -0.021 | -0.062 | -1.93 | 1 | 0.976 | 0.041 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| CAMP_EMA_CRUCE | pico_rel_chico | +0.42 | -0.54 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA9_21 | vwapNY_lejos | +0.14 | -0.81 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA9_21 | vwap_ambos_hacia | -0.20 | -1.16 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA20_50 | vwapNY_lejos | -0.25 | -1.20 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA20_50 | vwapNY_hacia | -0.43 | -1.38 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:CL/DESC — 1005 eventos, 37 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.44, p95 2.51.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapD_hacia | 62 | +0.070 | +0.036 | +0.58 | 3 | 0.281 | 0.034 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwap_ambos_hacia | 32 | +0.058 | +0.025 | +0.30 | 2 | 0.399 | 0.033 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_hacia | 70 | +0.041 | +0.007 | +0.11 | 4 | 0.447 | 0.033 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_hacia | 35 | +0.032 | -0.001 | -0.01 | 2 | 0.480 | 0.033 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_contra | 63 | +0.031 | -0.001 | -0.02 | 2 | 0.490 | 0.031 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_hacia | 41 | +0.028 | -0.005 | -0.07 | 2 | 0.541 | 0.033 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_alineadas_poc | 133 | +0.030 | -0.004 | -0.11 | 1 | 0.544 | 0.033 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwap_ambos_contra | 91 | +0.029 | -0.005 | -0.12 | 3 | 0.556 | 0.033 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | todos | 164 | +0.029 | -0.005 | -0.13 | 2 | 0.565 | 0.033 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_comprimidas | 164 | +0.029 | -0.005 | -0.13 | 2 | 0.565 | 0.033 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_contra | 129 | +0.028 | -0.006 | -0.14 | 2 | 0.562 | 0.033 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_pendiente_poc | 154 | +0.028 | -0.005 | -0.14 | 2 | 0.547 | 0.033 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_pendiente_poc | 147 | +0.025 | -0.008 | -0.21 | 2 | 0.583 | 0.032 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_contra | 66 | +0.019 | -0.013 | -0.28 | 2 | 0.614 | 0.031 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_contra | 94 | +0.020 | -0.013 | -0.33 | 2 | 0.649 | 0.033 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_hacia | 44 | +0.011 | -0.023 | -0.34 | 2 | 0.640 | 0.033 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_contra | 112 | +0.015 | -0.019 | -0.45 | 2 | 0.672 | 0.032 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_comprimidas | 151 | +0.017 | -0.016 | -0.45 | 2 | 0.680 | 0.032 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_hacia | 90 | +0.009 | -0.025 | -0.49 | 1 | 0.699 | 0.034 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | todos | 156 | +0.013 | -0.020 | -0.57 | 1 | 0.716 | 0.033 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_alineadas_poc | 44 | -0.005 | -0.037 | -0.61 | 1 | 0.728 | 0.031 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | rebote_fuerte | 66 | -0.004 | -0.038 | -0.65 | 3 | 0.748 | 0.033 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_lejos | 39 | -0.015 | -0.050 | -0.77 | 2 | 0.767 | 0.037 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_lejos | 82 | -0.012 | -0.046 | -0.94 | 1 | 0.828 | 0.034 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapNY_contra | 161 | -0.003 | -0.036 | -1.00 | 2 | 0.838 | 0.033 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| CAMP_EMA_CRUCE | vwapD_hacia | +0.58 | -0.36 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA9_21 | vwap_ambos_hacia | +0.29 | -0.65 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA9_21 | vwapD_hacia | +0.11 | -0.83 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA9_21 | vwapNY_hacia | -0.01 | -0.95 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA20_50 | vwap_ambos_contra | -0.01 | -0.96 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:ES/DESC — 837 eventos, 39 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.38, p95 2.52.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_contra | 58 | +0.146 | +0.085 | +0.89 | 3 | 0.186 | 0.053 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_contra | 58 | +0.146 | +0.085 | +0.89 | 3 | 0.186 | 0.053 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_contra | 74 | +0.081 | +0.020 | +0.23 | 2 | 0.417 | 0.056 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_hacia | 39 | +0.086 | +0.011 | +0.09 | 2 | 0.444 | 0.065 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwap_ambos_hacia | 39 | +0.086 | +0.011 | +0.09 | 2 | 0.444 | 0.065 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | todos | 120 | +0.070 | +0.005 | +0.07 | 2 | 0.501 | 0.060 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_hacia | 46 | +0.052 | -0.019 | -0.19 | 2 | 0.555 | 0.064 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_hacia | 46 | +0.052 | -0.019 | -0.19 | 2 | 0.555 | 0.064 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_comprimidas | 109 | +0.051 | -0.013 | -0.20 | 2 | 0.586 | 0.058 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_hacia | 52 | +0.046 | -0.024 | -0.24 | 1 | 0.586 | 0.065 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_pendiente_poc | 108 | +0.048 | -0.017 | -0.25 | 2 | 0.595 | 0.059 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapNY_contra | 135 | +0.032 | -0.030 | -0.51 | 3 | 0.676 | 0.058 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapD_hacia | 33 | +0.013 | -0.062 | -0.52 | 3 | 0.692 | 0.069 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_contra | 88 | +0.020 | -0.047 | -0.63 | 3 | 0.736 | 0.067 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwap_ambos_contra | 88 | +0.020 | -0.047 | -0.63 | 3 | 0.736 | 0.067 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_pendiente_poc | 129 | +0.028 | -0.040 | -0.63 | 2 | 0.733 | 0.067 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | todos | 140 | +0.029 | -0.038 | -0.64 | 2 | 0.735 | 0.066 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_comprimidas | 139 | +0.028 | -0.039 | -0.65 | 2 | 0.740 | 0.065 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_lejos | 64 | +0.005 | -0.055 | -0.70 | 2 | 0.757 | 0.057 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_lejos | 50 | +0.007 | -0.065 | -0.70 | 2 | 0.753 | 0.069 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwap_ambos_contra | 120 | +0.015 | -0.046 | -0.74 | 3 | 0.778 | 0.058 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_hacia | 62 | -0.001 | -0.070 | -0.76 | 2 | 0.754 | 0.065 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_contra | 101 | +0.008 | -0.057 | -0.82 | 2 | 0.790 | 0.067 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapD_contra | 121 | +0.007 | -0.054 | -0.87 | 2 | 0.808 | 0.058 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_alineadas_poc | 92 | +0.001 | -0.063 | -0.93 | 1 | 0.817 | 0.062 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| CAMP_EMA20_50 | vwap_ambos_contra | +0.89 | -0.06 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA20_50 | vwapD_contra | +0.89 | -0.06 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA20_50 | vwapNY_contra | +0.23 | -0.72 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA9_21 | vwapNY_hacia | +0.10 | -0.85 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA9_21 | vwap_ambos_hacia | +0.10 | -0.85 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:GC/DESC — 935 eventos, 35 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.25, p95 2.41.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_contra | 41 | +0.131 | +0.073 | +0.82 | 4 | 0.216 | 0.054 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_contra | 42 | +0.121 | +0.063 | +0.72 | 4 | 0.243 | 0.054 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwap_ambos_contra | 104 | +0.094 | +0.033 | +0.69 | 4 | 0.253 | 0.058 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapD_contra | 105 | +0.091 | +0.030 | +0.62 | 4 | 0.271 | 0.058 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_lejos | 58 | +0.099 | +0.041 | +0.56 | 2 | 0.293 | 0.055 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | rebote_fuerte | 49 | +0.099 | +0.039 | +0.46 | 2 | 0.331 | 0.057 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapNY_lejos | 126 | +0.076 | +0.015 | +0.34 | 2 | 0.374 | 0.057 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwap_ambos_contra | 81 | +0.074 | +0.014 | +0.26 | 4 | 0.400 | 0.057 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_contra | 82 | +0.069 | +0.009 | +0.18 | 3 | 0.440 | 0.056 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_alineadas_poc | 133 | +0.063 | +0.003 | +0.07 | 2 | 0.477 | 0.056 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_lejos | 103 | +0.049 | -0.010 | -0.21 | 2 | 0.581 | 0.055 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapNY_contra | 158 | +0.048 | -0.013 | -0.33 | 3 | 0.630 | 0.057 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | todos | 165 | +0.045 | -0.015 | -0.41 | 2 | 0.653 | 0.057 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | emas_pendiente_poc | 165 | +0.045 | -0.015 | -0.41 | 2 | 0.653 | 0.057 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | emas_alineadas_poc | 165 | +0.045 | -0.015 | -0.41 | 2 | 0.653 | 0.057 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | emas_comprimidas | 165 | +0.045 | -0.015 | -0.41 | 2 | 0.653 | 0.057 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_alineadas_poc | 35 | +0.036 | -0.028 | -0.43 | 2 | 0.661 | 0.057 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_lejos | 31 | -0.002 | -0.063 | -0.69 | 2 | 0.761 | 0.055 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_pendiente_poc | 120 | +0.019 | -0.041 | -0.86 | 1 | 0.808 | 0.057 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_contra | 109 | +0.017 | -0.042 | -0.87 | 1 | 0.820 | 0.056 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_contra | 144 | +0.022 | -0.038 | -0.99 | 1 | 0.839 | 0.056 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_comprimidas | 129 | +0.009 | -0.050 | -1.16 | 1 | 0.883 | 0.057 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | todos | 134 | -0.002 | -0.061 | -1.39 | 1 | 0.915 | 0.056 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_pendiente_poc | 152 | +0.001 | -0.058 | -1.48 | 1 | 0.930 | 0.055 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_comprimidas | 161 | +0.005 | -0.055 | -1.49 | 1 | 0.932 | 0.057 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| CAMP_EMA20_50 | vwap_ambos_contra | +0.82 | -0.11 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA20_50 | vwapD_contra | +0.72 | -0.21 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA_CRUCE | vwap_ambos_contra | +0.69 | -0.24 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA_CRUCE | vwapD_contra | +0.62 | -0.32 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA20_50 | vwapNY_lejos | +0.56 | -0.38 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:NQ/DESC — 910 eventos, 37 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.51, p95 2.77.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapNY_lejos | 92 | +0.197 | +0.153 | +2.31 | 5 | 0.013 | 0.041 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapD_contra | 57 | +0.238 | +0.193 | +1.87 | 4 | 0.027 | 0.040 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapD_contra | 129 | +0.153 | +0.109 | +1.86 | 5 | 0.029 | 0.039 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwap_ambos_contra | 129 | +0.153 | +0.109 | +1.86 | 5 | 0.029 | 0.039 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | vwapNY_contra | 148 | +0.146 | +0.102 | +1.79 | 5 | 0.032 | 0.038 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_comprimidas | 111 | +0.169 | +0.125 | +1.78 | 5 | 0.042 | 0.036 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | todos | 125 | +0.163 | +0.119 | +1.76 | 5 | 0.043 | 0.040 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_contra | 56 | +0.217 | +0.172 | +1.68 | 5 | 0.040 | 0.041 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_lejos | 65 | +0.191 | +0.146 | +1.67 | 4 | 0.034 | 0.039 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | emas_pendiente_poc | 114 | +0.151 | +0.107 | +1.59 | 4 | 0.057 | 0.038 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwap_ambos_contra | 98 | +0.160 | +0.113 | +1.59 | 5 | 0.057 | 0.044 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | emas_pendiente_poc | 163 | +0.126 | +0.082 | +1.52 | 5 | 0.063 | 0.036 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | todos | 163 | +0.126 | +0.082 | +1.52 | 5 | 0.063 | 0.036 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | emas_comprimidas | 163 | +0.126 | +0.082 | +1.52 | 5 | 0.063 | 0.036 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | emas_alineadas_poc | 163 | +0.126 | +0.082 | +1.52 | 5 | 0.063 | 0.036 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_hacia | 45 | +0.204 | +0.157 | +1.48 | 4 | 0.071 | 0.043 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapD_contra | 99 | +0.148 | +0.102 | +1.43 | 5 | 0.073 | 0.040 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_alineadas_poc | 111 | +0.129 | +0.083 | +1.38 | 4 | 0.087 | 0.043 | no |
| CAMP_EMA_CRUCE | P_obj_stop_fin_t | rebote_fuerte | 74 | +0.160 | +0.112 | +1.36 | 4 | 0.084 | 0.050 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_comprimidas | 155 | +0.118 | +0.072 | +1.27 | 4 | 0.099 | 0.042 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwap_ambos_hacia | 44 | +0.177 | +0.130 | +1.25 | 4 | 0.105 | 0.045 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | todos | 156 | +0.110 | +0.065 | +1.15 | 4 | 0.126 | 0.041 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | emas_pendiente_poc | 150 | +0.110 | +0.065 | +1.12 | 4 | 0.128 | 0.039 | no |
| CAMP_EMA20_50 | P_obj_stop_fin_t | vwapNY_contra | 80 | +0.140 | +0.097 | +1.12 | 5 | 0.134 | 0.035 | no |
| CAMP_EMA9_21 | P_obj_stop_fin_t | vwapNY_contra | 115 | +0.118 | +0.073 | +1.09 | 4 | 0.148 | 0.039 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| CAMP_EMA_CRUCE | vwapNY_lejos | +2.31 | +1.37 | `C3` | 0.25 | `CONDICIONAL_DECORR_C3` | +0.06 / +0.18 |
| CAMP_EMA20_50 | vwapD_contra | +1.87 | +0.93 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA_CRUCE | vwapD_contra | +1.86 | +0.92 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA_CRUCE | vwap_ambos_contra | +1.86 | +0.92 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| CAMP_EMA_CRUCE | vwapNY_contra | +1.79 | +0.85 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

