# Exploración — edgelab.research.orb_v2_multiclase (NO confirma nada)

Generado por `edgelab/research/analizar_tabla.py`. Una celda por debajo del percentil 95 del nulo de la búsqueda no se distingue
del azar; las de fricción > 0.08 R no son elegibles. Lo que se congele se prueba en datos no mirados (`congelar`).

## todos — 98999 eventos, 58 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.79, p95 2.86.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| V5_ORB30_GAP | P_obj_stop_fin_t | vwap_ambos_hacia | 58 | +0.048 | -0.022 | -0.22 | 2 | 0.600 | 0.056 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_contra | 142 | +0.048 | -0.030 | -0.42 | 3 | 0.669 | 0.069 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_lejos_hacia | 181 | +0.048 | -0.027 | -0.43 | 2 | 0.680 | 0.064 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_lejos_hacia | 1483 | +0.044 | -0.016 | -0.82 | 1 | 0.814 | 0.050 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwap_ambos_contra | 59 | -0.031 | -0.090 | -0.83 | 2 | 0.810 | 0.045 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_contra | 82 | -0.048 | -0.097 | -1.04 | 2 | 0.862 | 0.035 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapD_hacia | 194 | +0.003 | -0.064 | -1.18 | 1 | 0.900 | 0.053 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_lejos_hacia | 677 | +0.027 | -0.037 | -1.25 | 1 | 0.906 | 0.051 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_hacia | 146 | -0.033 | -0.094 | -1.37 | 2 | 0.926 | 0.051 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapD_hacia | 392 | +0.016 | -0.057 | -1.41 | 1 | 0.924 | 0.060 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwap_ambos_hacia | 337 | +0.003 | -0.069 | -1.63 | 1 | 0.953 | 0.062 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_hacia | 897 | +0.019 | -0.056 | -2.09 | 1 | 0.986 | 0.062 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapNY_lejos_hacia | 4033 | +0.031 | -0.030 | -2.32 | 1 | 0.997 | 0.049 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_lejos_hacia | 1945 | +0.009 | -0.053 | -2.94 | 0 | 1.000 | 0.048 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_lejos | 3957 | +0.028 | -0.028 | -2.94 | 0 | 0.999 | 0.043 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_contra | 3997 | +0.028 | -0.028 | -2.98 | 0 | 1.000 | 0.043 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwap_ambos_contra | 3986 | +0.028 | -0.028 | -2.99 | 0 | 1.000 | 0.043 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_contra | 3987 | +0.028 | -0.028 | -2.99 | 0 | 1.000 | 0.043 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | todos | 4000 | +0.028 | -0.029 | -3.00 | 0 | 0.999 | 0.043 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_lejos | 3933 | +0.026 | -0.031 | -3.22 | 0 | 1.000 | 0.043 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_hacia | 1940 | -0.011 | -0.083 | -3.96 | 0 | 1.000 | 0.062 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | todos | 2022 | -0.012 | -0.084 | -4.07 | 0 | 1.000 | 0.061 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwap_ambos_hacia | 1857 | -0.016 | -0.088 | -4.10 | 0 | 1.000 | 0.061 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_hacia | 1880 | -0.017 | -0.088 | -4.11 | 0 | 1.000 | 0.061 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_lejos_hacia | 1622 | -0.021 | -0.095 | -4.18 | 0 | 1.000 | 0.064 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| V5_ORB30_GAP | vwap_ambos_hacia | -0.22 | -1.22 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V6_ORB30_FADE | vwapD_contra | -0.42 | -1.42 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | vwapNY_lejos_hacia | -0.43 | -1.43 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V1_ORB5_ATR | vwapD_lejos_hacia | -0.82 | -1.82 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V6_ORB30_FADE | vwap_ambos_contra | -0.83 | -1.83 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:6B/DESC — 11973 eventos, 53 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.75, p95 2.97.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_hacia | 57 | +0.118 | +0.073 | +0.58 | 3 | 0.282 | 0.044 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_lejos | 38 | +0.102 | +0.059 | +0.39 | 3 | 0.348 | 0.044 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | todos | 60 | +0.088 | +0.044 | +0.36 | 2 | 0.362 | 0.044 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_lejos_hacia | 36 | +0.088 | +0.045 | +0.29 | 2 | 0.403 | 0.044 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapNY_lejos_hacia | 658 | +0.055 | +0.008 | +0.29 | 3 | 0.407 | 0.046 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_lejos | 48 | +0.058 | +0.014 | +0.12 | 2 | 0.445 | 0.044 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_lejos_hacia | 48 | +0.058 | +0.014 | +0.12 | 2 | 0.445 | 0.044 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwap_ambos_hacia | 52 | +0.060 | +0.015 | +0.12 | 4 | 0.452 | 0.044 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_hacia | 52 | +0.060 | +0.015 | +0.12 | 4 | 0.452 | 0.044 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_lejos_hacia | 197 | +0.051 | +0.004 | +0.07 | 1 | 0.462 | 0.047 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_hacia | 77 | +0.019 | -0.038 | -0.39 | 2 | 0.651 | 0.056 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_contra | 665 | +0.025 | -0.019 | -0.98 | 0 | 0.843 | 0.042 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwap_ambos_contra | 665 | +0.025 | -0.019 | -0.98 | 0 | 0.843 | 0.042 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_lejos | 666 | +0.025 | -0.019 | -0.99 | 1 | 0.835 | 0.042 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_lejos_hacia | 90 | -0.033 | -0.079 | -1.00 | 1 | 0.839 | 0.045 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_lejos | 955 | +0.022 | -0.025 | -1.02 | 3 | 0.864 | 0.047 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwap_ambos_hacia | 425 | +0.011 | -0.036 | -1.02 | 2 | 0.849 | 0.046 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_lejos_hacia | 306 | +0.003 | -0.043 | -1.02 | 2 | 0.842 | 0.044 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_contra | 667 | +0.024 | -0.021 | -1.05 | 1 | 0.851 | 0.042 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwap_ambos_hacia | 918 | +0.020 | -0.027 | -1.11 | 1 | 0.870 | 0.047 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | todos | 669 | +0.023 | -0.022 | -1.12 | 0 | 0.873 | 0.042 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_lejos | 659 | +0.022 | -0.023 | -1.15 | 0 | 0.874 | 0.042 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_hacia | 34 | -0.122 | -0.169 | -1.20 | 1 | 0.873 | 0.050 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_hacia | 1122 | +0.020 | -0.027 | -1.22 | 2 | 0.889 | 0.046 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_hacia | 527 | +0.001 | -0.045 | -1.40 | 1 | 0.916 | 0.045 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| V6_ORB30_FADE | vwapNY_hacia | +0.58 | -0.40 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V6_ORB30_FADE | vwapD_lejos | +0.39 | -0.60 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V6_ORB30_FADE | todos | +0.36 | -0.62 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V6_ORB30_FADE | vwapD_lejos_hacia | +0.29 | -0.70 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V1_ORB5_ATR | vwapNY_lejos_hacia | +0.28 | -0.70 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:6E/DESC — 12703 eventos, 53 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.81, p95 2.92.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_lejos_hacia | 94 | +0.258 | +0.223 | +2.49 | 3 | 0.007 | 0.034 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_lejos_hacia | 202 | +0.139 | +0.107 | +1.83 | 4 | 0.036 | 0.032 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwap_ambos_hacia | 951 | +0.032 | +0.000 | +0.00 | 2 | 0.490 | 0.032 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_lejos | 889 | +0.030 | -0.005 | -0.17 | 2 | 0.572 | 0.034 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_hacia | 1206 | +0.027 | -0.005 | -0.23 | 2 | 0.609 | 0.032 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapNY_lejos_hacia | 611 | +0.021 | -0.010 | -0.31 | 2 | 0.618 | 0.030 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_lejos | 276 | +0.020 | -0.019 | -0.37 | 1 | 0.647 | 0.038 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_hacia | 606 | +0.020 | -0.013 | -0.42 | 3 | 0.670 | 0.034 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_lejos | 1421 | +0.026 | -0.009 | -0.47 | 2 | 0.656 | 0.035 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | todos | 70 | -0.029 | -0.061 | -0.57 | 3 | 0.718 | 0.033 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapD_lejos | 310 | +0.012 | -0.027 | -0.58 | 2 | 0.702 | 0.037 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwap_ambos_hacia | 474 | +0.011 | -0.022 | -0.62 | 2 | 0.724 | 0.034 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_lejos_hacia | 302 | +0.000 | -0.032 | -0.68 | 1 | 0.748 | 0.031 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_lejos | 61 | -0.054 | -0.086 | -0.72 | 2 | 0.759 | 0.033 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_lejos_hacia | 61 | -0.054 | -0.086 | -0.72 | 2 | 0.759 | 0.033 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_contra | 1602 | +0.022 | -0.013 | -0.73 | 2 | 0.773 | 0.035 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwap_ambos_contra | 1596 | +0.021 | -0.014 | -0.75 | 2 | 0.775 | 0.035 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_hacia | 66 | -0.058 | -0.090 | -0.81 | 3 | 0.774 | 0.032 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapD_lejos | 1479 | +0.020 | -0.016 | -0.83 | 2 | 0.801 | 0.035 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwap_ambos_contra | 342 | -0.000 | -0.039 | -0.85 | 3 | 0.813 | 0.037 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_contra | 344 | -0.002 | -0.041 | -0.89 | 3 | 0.818 | 0.037 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | todos | 1650 | +0.019 | -0.016 | -0.90 | 2 | 0.828 | 0.035 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapD_contra | 1630 | +0.019 | -0.016 | -0.90 | 2 | 0.807 | 0.035 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_hacia | 48 | -0.078 | -0.113 | -0.94 | 2 | 0.820 | 0.035 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_lejos_hacia | 37 | -0.104 | -0.136 | -0.94 | 1 | 0.812 | 0.031 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| V2_NOISE_STRUCT | vwapD_lejos_hacia | +2.49 | +1.50 | `C2` | 0.60 | `EXPANSION_C2` | +0.19 / +0.31 |
| V1_ORB5_ATR | vwapD_lejos_hacia | +1.83 | +0.85 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V1_ORB5_ATR | vwap_ambos_hacia | +0.00 | -0.98 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V2_NOISE_STRUCT | vwapD_lejos | -0.17 | -1.16 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V1_ORB5_ATR | vwapD_hacia | -0.23 | -1.21 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:CL/DESC — 11937 eventos, 51 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.76, p95 2.71.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_lejos | 1513 | +0.050 | +0.022 | +1.29 | 3 | 0.106 | 0.027 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_lejos | 457 | +0.050 | +0.025 | +1.05 | 3 | 0.154 | 0.023 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_contra | 461 | +0.049 | +0.024 | +1.00 | 3 | 0.156 | 0.023 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | todos | 461 | +0.049 | +0.024 | +1.00 | 3 | 0.156 | 0.023 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwap_ambos_contra | 461 | +0.049 | +0.024 | +1.00 | 3 | 0.156 | 0.023 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_contra | 461 | +0.049 | +0.024 | +1.00 | 3 | 0.156 | 0.023 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapD_contra | 1651 | +0.042 | +0.014 | +0.83 | 3 | 0.206 | 0.027 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapD_lejos | 1477 | +0.042 | +0.014 | +0.82 | 3 | 0.197 | 0.027 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_lejos | 457 | +0.044 | +0.020 | +0.82 | 3 | 0.195 | 0.023 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwap_ambos_contra | 1650 | +0.041 | +0.013 | +0.81 | 3 | 0.217 | 0.027 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | todos | 1669 | +0.041 | +0.013 | +0.79 | 3 | 0.215 | 0.027 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_contra | 1668 | +0.040 | +0.012 | +0.76 | 3 | 0.223 | 0.027 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapD_contra | 521 | +0.056 | +0.027 | +0.75 | 2 | 0.227 | 0.028 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwap_ambos_contra | 956 | +0.039 | +0.012 | +0.53 | 3 | 0.304 | 0.026 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_contra | 1082 | +0.039 | +0.011 | +0.52 | 3 | 0.301 | 0.026 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | todos | 575 | +0.046 | +0.017 | +0.50 | 2 | 0.310 | 0.029 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_lejos | 360 | +0.050 | +0.021 | +0.49 | 3 | 0.311 | 0.028 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwap_ambos_contra | 453 | +0.046 | +0.017 | +0.44 | 3 | 0.342 | 0.028 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_contra | 460 | +0.044 | +0.015 | +0.39 | 2 | 0.350 | 0.029 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwap_ambos_hacia | 754 | +0.034 | +0.009 | +0.34 | 2 | 0.369 | 0.025 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_hacia | 115 | +0.054 | +0.026 | +0.34 | 3 | 0.380 | 0.028 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_hacia | 994 | +0.030 | +0.004 | +0.18 | 4 | 0.417 | 0.025 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapD_lejos | 385 | +0.030 | +0.001 | +0.03 | 2 | 0.458 | 0.029 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_contra | 1172 | +0.027 | -0.000 | -0.01 | 3 | 0.499 | 0.026 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_lejos | 809 | +0.022 | -0.005 | -0.19 | 2 | 0.578 | 0.026 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| V5_ORB30_GAP | vwapNY_lejos | +1.29 | +0.31 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V3_DUAL_THRUST_EOD | vwapD_lejos | +1.05 | +0.07 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V3_DUAL_THRUST_EOD | vwapD_contra | +1.00 | +0.02 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V3_DUAL_THRUST_EOD | todos | +1.00 | +0.02 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V3_DUAL_THRUST_EOD | vwap_ambos_contra | +1.00 | +0.02 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:HG/DESC — 9205 eventos, 54 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.72, p95 2.84.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_lejos_hacia | 40 | +0.050 | -0.018 | -0.14 | 2 | 0.565 | 0.070 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapD_hacia | 101 | +0.042 | -0.025 | -0.35 | 2 | 0.636 | 0.070 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwap_ambos_hacia | 92 | +0.026 | -0.042 | -0.58 | 1 | 0.721 | 0.070 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_lejos_hacia | 395 | +0.039 | -0.020 | -0.67 | 1 | 0.757 | 0.060 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_lejos_hacia | 208 | +0.029 | -0.034 | -0.77 | 1 | 0.762 | 0.063 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapD_hacia | 55 | -0.009 | -0.074 | -0.87 | 2 | 0.810 | 0.067 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_hacia | 120 | +0.007 | -0.062 | -1.02 | 2 | 0.855 | 0.069 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapNY_lejos_hacia | 554 | +0.034 | -0.026 | -1.02 | 1 | 0.847 | 0.061 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_lejos_hacia | 144 | -0.006 | -0.066 | -1.28 | 0 | 0.892 | 0.060 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_lejos | 560 | +0.022 | -0.038 | -1.37 | 1 | 0.915 | 0.061 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_lejos_hacia | 249 | -0.003 | -0.063 | -1.56 | 1 | 0.943 | 0.061 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_lejos | 250 | -0.004 | -0.064 | -1.58 | 1 | 0.943 | 0.061 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_lejos_hacia | 308 | -0.006 | -0.067 | -1.81 | 0 | 0.963 | 0.062 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_lejos | 308 | -0.006 | -0.067 | -1.81 | 0 | 0.963 | 0.062 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_lejos | 480 | +0.005 | -0.054 | -1.82 | 1 | 0.969 | 0.059 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | todos | 376 | -0.002 | -0.063 | -1.88 | 0 | 0.977 | 0.062 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapNY_lejos | 1359 | +0.026 | -0.034 | -1.91 | 2 | 0.976 | 0.060 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_hacia | 363 | -0.004 | -0.065 | -1.95 | 0 | 0.979 | 0.062 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwap_ambos_hacia | 363 | -0.004 | -0.065 | -1.95 | 0 | 0.979 | 0.062 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_hacia | 369 | -0.012 | -0.073 | -2.20 | 0 | 0.984 | 0.062 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_lejos | 1170 | +0.016 | -0.043 | -2.29 | 1 | 0.989 | 0.059 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwap_ambos_contra | 615 | -0.003 | -0.064 | -2.45 | 1 | 0.991 | 0.061 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_contra | 683 | -0.001 | -0.063 | -2.52 | 1 | 0.994 | 0.061 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_contra | 680 | -0.007 | -0.068 | -2.77 | 1 | 0.995 | 0.062 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_contra | 278 | -0.043 | -0.103 | -3.26 | 0 | 0.999 | 0.056 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| V4_DRIVE30_NEUTRO | vwapNY_lejos_hacia | -0.14 | -1.13 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | vwapD_hacia | -0.35 | -1.33 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | vwap_ambos_hacia | -0.58 | -1.57 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V1_ORB5_ATR | vwapD_lejos_hacia | -0.67 | -1.66 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V2_NOISE_STRUCT | vwapNY_lejos_hacia | -0.77 | -1.76 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:NG/DESC — 11833 eventos, 52 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.77, p95 2.79.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_contra | 30 | +0.140 | +0.086 | +0.67 | 3 | 0.279 | 0.060 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_lejos_hacia | 38 | +0.072 | +0.000 | +0.00 | 3 | 0.492 | 0.065 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_lejos | 429 | +0.052 | -0.010 | -0.29 | 1 | 0.614 | 0.060 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_lejos_hacia | 56 | -0.009 | -0.047 | -0.55 | 3 | 0.708 | 0.035 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwap_ambos_hacia | 34 | -0.030 | -0.103 | -0.76 | 2 | 0.759 | 0.069 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_hacia | 151 | +0.019 | -0.043 | -0.77 | 1 | 0.780 | 0.060 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapD_hacia | 37 | -0.032 | -0.105 | -0.77 | 2 | 0.781 | 0.069 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapD_lejos | 1439 | +0.041 | -0.013 | -0.84 | 3 | 0.801 | 0.053 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwap_ambos_contra | 1606 | +0.041 | -0.013 | -0.88 | 1 | 0.812 | 0.053 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_lejos | 1493 | +0.040 | -0.014 | -0.89 | 2 | 0.810 | 0.053 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapD_contra | 1608 | +0.040 | -0.014 | -0.92 | 1 | 0.828 | 0.053 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_contra | 1619 | +0.040 | -0.014 | -0.94 | 1 | 0.814 | 0.052 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_lejos_hacia | 238 | +0.002 | -0.049 | -0.96 | 1 | 0.833 | 0.048 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | todos | 1621 | +0.039 | -0.015 | -0.99 | 1 | 0.829 | 0.052 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_lejos | 739 | +0.024 | -0.028 | -1.10 | 2 | 0.863 | 0.049 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapNY_lejos_hacia | 525 | +0.014 | -0.037 | -1.13 | 1 | 0.859 | 0.050 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_contra | 404 | +0.020 | -0.029 | -1.20 | 1 | 0.883 | 0.045 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_contra | 404 | +0.020 | -0.029 | -1.20 | 1 | 0.883 | 0.045 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | todos | 404 | +0.020 | -0.029 | -1.20 | 1 | 0.883 | 0.045 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwap_ambos_contra | 404 | +0.020 | -0.029 | -1.20 | 1 | 0.883 | 0.045 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_lejos | 403 | +0.019 | -0.029 | -1.22 | 1 | 0.887 | 0.045 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_lejos | 400 | +0.018 | -0.030 | -1.27 | 1 | 0.901 | 0.045 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwap_ambos_contra | 541 | +0.012 | -0.049 | -1.62 | 0 | 0.946 | 0.058 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_contra | 544 | +0.012 | -0.050 | -1.63 | 0 | 0.947 | 0.058 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapD_contra | 658 | +0.016 | -0.045 | -1.65 | 0 | 0.954 | 0.058 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| V6_ORB30_FADE | vwapD_contra | +0.67 | -0.31 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | vwapNY_lejos_hacia | +0.00 | -0.98 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | vwapNY_lejos | -0.29 | -1.27 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V1_ORB5_ATR | vwapD_lejos_hacia | -0.55 | -1.53 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | vwap_ambos_hacia | -0.76 | -1.75 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:RTY/DESC — 5606 eventos, 42 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.52, p95 2.68.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_hacia | 192 | +0.059 | +0.040 | +0.84 | 3 | 0.193 | 0.017 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | todos | 440 | +0.053 | +0.031 | +0.84 | 2 | 0.202 | 0.019 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapD_contra | 427 | +0.051 | +0.029 | +0.78 | 2 | 0.218 | 0.019 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_contra | 416 | +0.044 | +0.022 | +0.59 | 2 | 0.283 | 0.019 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwap_ambos_contra | 406 | +0.043 | +0.021 | +0.56 | 2 | 0.272 | 0.019 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_hacia | 90 | +0.040 | +0.020 | +0.29 | 4 | 0.391 | 0.016 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapNY_contra | 1557 | +0.021 | +0.001 | +0.03 | 2 | 0.501 | 0.018 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | todos | 1557 | +0.021 | +0.001 | +0.03 | 2 | 0.501 | 0.018 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapNY_lejos | 1555 | +0.021 | +0.000 | +0.02 | 2 | 0.490 | 0.018 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_lejos | 435 | +0.022 | +0.000 | +0.01 | 2 | 0.490 | 0.018 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_contra | 182 | +0.020 | -0.001 | -0.03 | 3 | 0.507 | 0.019 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_contra | 182 | +0.020 | -0.001 | -0.03 | 3 | 0.507 | 0.019 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwap_ambos_contra | 182 | +0.020 | -0.001 | -0.03 | 3 | 0.507 | 0.019 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_lejos | 182 | +0.020 | -0.001 | -0.03 | 3 | 0.507 | 0.019 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | todos | 182 | +0.020 | -0.001 | -0.03 | 3 | 0.507 | 0.019 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_lejos | 181 | +0.017 | -0.004 | -0.09 | 3 | 0.521 | 0.019 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapD_lejos | 313 | +0.016 | -0.006 | -0.13 | 2 | 0.541 | 0.019 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_lejos | 966 | +0.017 | -0.004 | -0.16 | 2 | 0.565 | 0.018 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_contra | 1365 | +0.015 | -0.005 | -0.26 | 1 | 0.615 | 0.018 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwap_ambos_contra | 1365 | +0.015 | -0.005 | -0.26 | 1 | 0.615 | 0.018 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_lejos | 289 | -0.009 | -0.031 | -0.69 | 1 | 0.750 | 0.020 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_lejos | 604 | +0.001 | -0.020 | -0.77 | 1 | 0.787 | 0.018 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapNY_contra | 604 | +0.001 | -0.020 | -0.77 | 1 | 0.787 | 0.018 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | todos | 604 | +0.001 | -0.020 | -0.77 | 1 | 0.787 | 0.018 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwap_ambos_contra | 603 | -0.001 | -0.021 | -0.84 | 1 | 0.795 | 0.018 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| V1_ORB5_ATR | vwapD_hacia | +0.84 | -0.11 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | todos | +0.84 | -0.12 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | vwapD_contra | +0.78 | -0.18 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | vwapNY_contra | +0.59 | -0.37 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | vwap_ambos_contra | +0.56 | -0.40 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:SI/DESC — 12093 eventos, 53 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.80, p95 2.77.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapD_hacia | 69 | +0.138 | +0.061 | +0.68 | 3 | 0.249 | 0.062 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwap_ambos_hacia | 61 | +0.125 | +0.047 | +0.52 | 3 | 0.317 | 0.062 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_lejos | 470 | +0.069 | +0.006 | +0.21 | 4 | 0.441 | 0.055 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapD_contra | 483 | +0.064 | +0.000 | +0.01 | 4 | 0.489 | 0.055 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | todos | 483 | +0.064 | +0.000 | +0.01 | 4 | 0.489 | 0.055 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_contra | 478 | +0.062 | -0.001 | -0.04 | 4 | 0.522 | 0.055 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwap_ambos_contra | 478 | +0.062 | -0.001 | -0.04 | 4 | 0.522 | 0.055 | no |
| V3_DUAL_THRUST_EOD | P_obj_stop_fin_t | vwapNY_lejos | 468 | +0.060 | -0.003 | -0.10 | 3 | 0.543 | 0.055 | no |
| V5_ORB30_GAP | P_obj_stop_fin_t | vwapD_hacia | 30 | +0.006 | -0.065 | -0.51 | 3 | 0.703 | 0.058 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_hacia | 303 | +0.041 | -0.028 | -0.59 | 1 | 0.722 | 0.060 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwap_ambos_hacia | 302 | +0.039 | -0.030 | -0.64 | 1 | 0.739 | 0.060 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | todos | 312 | +0.035 | -0.034 | -0.73 | 2 | 0.767 | 0.059 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_hacia | 306 | +0.030 | -0.039 | -0.84 | 1 | 0.795 | 0.060 | no |
| V4_DRIVE30_NEUTRO | P_obj_stop_fin_t | vwapNY_hacia | 122 | +0.021 | -0.056 | -0.88 | 2 | 0.801 | 0.068 | no |
| V1_ORB5_ATR | P_obj_stop_fin_t | vwapD_lejos_hacia | 234 | +0.024 | -0.048 | -1.10 | 2 | 0.868 | 0.060 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwap_ambos_contra | 957 | +0.036 | -0.029 | -1.18 | 0 | 0.876 | 0.056 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_lejos_hacia | 269 | +0.004 | -0.064 | -1.32 | 1 | 0.911 | 0.059 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapNY_lejos | 269 | +0.004 | -0.064 | -1.32 | 1 | 0.911 | 0.059 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_lejos | 845 | +0.029 | -0.037 | -1.37 | 1 | 0.906 | 0.056 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_lejos_hacia | 232 | -0.006 | -0.075 | -1.46 | 2 | 0.920 | 0.059 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapD_lejos_hacia | 113 | -0.022 | -0.094 | -1.50 | 1 | 0.926 | 0.061 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_contra | 1052 | +0.029 | -0.036 | -1.53 | 0 | 0.947 | 0.056 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwapNY_lejos_hacia | 224 | -0.011 | -0.079 | -1.58 | 1 | 0.948 | 0.058 | no |
| V6_ORB30_FADE | P_obj_stop_fin_t | vwapD_lejos | 234 | -0.013 | -0.081 | -1.60 | 2 | 0.940 | 0.059 | no |
| V2_NOISE_STRUCT | P_obj_stop_fin_t | vwap_ambos_hacia | 464 | +0.014 | -0.054 | -1.61 | 0 | 0.952 | 0.058 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| V4_DRIVE30_NEUTRO | vwapD_hacia | +0.68 | -0.31 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V4_DRIVE30_NEUTRO | vwap_ambos_hacia | +0.52 | -0.47 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V3_DUAL_THRUST_EOD | vwapD_lejos | +0.21 | -0.78 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V3_DUAL_THRUST_EOD | vwapD_contra | +0.01 | -0.98 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| V3_DUAL_THRUST_EOD | todos | +0.01 | -0.98 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:ZB/DESC — 10140 eventos, 52 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.70, p95 2.82.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|

## M1NT8:ZN/DESC — 13509 eventos, 53 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.86, p95 2.86.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|

