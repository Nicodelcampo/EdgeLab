# Mini-Builder Kaggle — MNQ (1h, solo DESC)

- Barras DESC: `2422` | Fricción: `0.9` | Nulos: `5` | Tiempo: `203.8 s`
- Combinaciones Fase 1 evaluadas: `6930` | Sobrevivientes filtro (`lift >= 2.0x`, `ops/mes >= 2.0`): `304`

## Top mecanismos (Fase 1 GPU + Fase 2 CPU Numba)
| Firma | t_real | ops/mes | rho_canasta | t_max_nulo | Lift vs max | Estado | F2 SL/TP PnL (trades) | F2 Trail PnL (trades) |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| `CTX_COMP_ATR_BAJA(atr_corto=10,atr_largo=63,umbral=0.75)|GAT_TSMOM_MULTI_HORIZONTE_SHORT(horizontes=10-21-42-63)|SAL_SEMANAL_VIERNES(dia_salida=viernes)` | +4.45 | 27.8 | +0.00 | +0.24 | **17.81x** | `CANDIDATO_F1` | +1072.25 (30) | +2341.95 (31) |
| `CTX_COMP_ATR_BAJA(atr_corto=10,atr_largo=63,umbral=0.75)|GAT_TSMOM_MULTI_HORIZONTE_SHORT(horizontes=21-63-126)|SAL_SEMANAL_VIERNES(dia_salida=viernes)` | +3.89 | 34.5 | +0.00 | +0.10 | **15.57x** | `CANDIDATO_F1` | +907.64 (38) | +733.20 (38) |
| `CTX_TENDENCIA_LARGA_SMA(ventana_sma=126)|GAT_TSMOM_MULTI_HORIZONTE_SHORT(horizontes=10-21-42-63)|SAL_HORIZONTE_EOD(hora_cierre=16:45)` | +3.84 | 24.0 | +0.00 | -0.13 | **15.34x** | `CANDIDATO_F1` | +1049.23 (30) | +1352.88 (36) |
| `CTX_TENDENCIA_LARGA_SMA(ventana_sma=126)|GAT_TSMOM_MULTI_HORIZONTE_SHORT(horizontes=10-21-42-63)|SAL_HORIZONTE_EOD(hora_cierre=15:55)` | +3.67 | 24.0 | +0.00 | -0.07 | **14.69x** | `CANDIDATO_F1` | +1049.23 (30) | +1352.88 (36) |
| `CTX_COMP_ATR_BAJA(atr_corto=10,atr_largo=63,umbral=0.85)|GAT_TSMOM_MULTI_HORIZONTE_SHORT(horizontes=21-63-126)|SAL_SEMANAL_VIERNES(dia_salida=viernes)` | +3.97 | 56.0 | +0.00 | +0.42 | **9.50x** | `CANDIDATO_F1` | +664.19 (53) | -604.45 (50) |
| `CTX_CALENDARIO_TOM_MACRO(dias_fin_mes=3)|GAT_IBS_EXTREMO_LONG(ibs_max=0.25)|SAL_HORIZONTE_FIJO_N_BARRAS(barras=24)` | +3.25 | 13.1 | +0.00 | +0.37 | **8.85x** | `CANDIDATO_F1` | +1322.32 (22) | +8135.45 (20) |
| `CTX_TENDENCIA_LARGA_SMA(ventana_sma=63)|GAT_RETROCESO_HACIA_VWAP_LONG(desvio_vwap_atr=1.0)|SAL_HORIZONTE_FIJO_N_BARRAS(barras=24)` | +2.14 | 8.9 | +0.00 | -0.44 | **8.56x** | `CANDIDATO_F1` | -194.98 (28) | -598.17 (25) |
| `CTX_EFICIENCIA_FLUJO_VOL(ratio_vol_min=1.2,ventana_ef=14)|GAT_BANDA_RUIDO_MOMENTUM_LONG(k_sigma=1.0)|SAL_HORIZONTE_FIJO_N_BARRAS(barras=4)` | +2.10 | 10.5 | +0.00 | -0.09 | **8.41x** | `CANDIDATO_F1` | +544.86 (33) | +4131.00 (33) |
| `CTX_COMP_ATR_BAJA(atr_corto=10,atr_largo=63,umbral=0.85)|GAT_RUPTURA_RANGO_SHORT(lookback_barras=12)|SAL_SEMANAL_VIERNES(dia_salida=viernes)` | +2.07 | 7.4 | +0.00 | +0.10 | **8.26x** | `CANDIDATO_F1` | +349.69 (26) | +721.45 (26) |
| `CTX_COMP_ATR_BAJA(atr_corto=10,atr_largo=63,umbral=0.75)|GAT_RUPTURA_RANGO_SHORT(lookback_barras=12)|SAL_SEMANAL_VIERNES(dia_salida=viernes)` | +2.04 | 4.4 | +0.00 | -0.47 | **8.16x** | `CANDIDATO_F1` | +374.31 (17) | +175.03 (17) |
| `CTX_TENDENCIA_LARGA_SMA(ventana_sma=252)|GAT_RETROCESO_HACIA_VWAP_LONG(desvio_vwap_atr=1.0)|SAL_HORIZONTE_FIJO_N_BARRAS(barras=8)` | +1.91 | 16.5 | +0.00 | -1.08 | **7.63x** | `CANDIDATO_F1` | -1321.86 (34) | -490.20 (33) |
| `CTX_COMP_ATR_BAJA(atr_corto=10,atr_largo=50,umbral=0.85)|GAT_RUPTURA_RANGO_SHORT(lookback_barras=12)|SAL_SEMANAL_VIERNES(dia_salida=viernes)` | +2.28 | 7.6 | +0.00 | +0.30 | **7.62x** | `CANDIDATO_F1` | +803.25 (27) | +195.57 (27) |
| `CTX_EFICIENCIA_FLUJO_VOL(ratio_vol_min=1.2,ventana_ef=14)|GAT_BANDA_RUIDO_MOMENTUM_LONG(k_sigma=1.5)|SAL_HORIZONTE_FIJO_N_BARRAS(barras=4)` | +1.90 | 5.3 | +0.00 | -0.24 | **7.61x** | `CANDIDATO_F1` | +584.28 (21) | +3885.13 (21) |
| `CTX_EFICIENCIA_FLUJO_VOL(ratio_vol_min=1.0,ventana_ef=14)|GAT_IBS_EXTREMO_LONG(ibs_max=0.15)|SAL_HORIZONTE_EOD(hora_cierre=15:55)` | +1.89 | 15.3 | +0.00 | +0.16 | **7.58x** | `CANDIDATO_F1` | +229.39 (47) | +6995.72 (47) |
| `CTX_CALENDARIO_TOM_MACRO(dias_fin_mes=2)|GAT_RUPTURA_RANGO_LONG(lookback_barras=12)|SAL_OVERNIGHT_APERTURA(hora_salida=09:30)` | +1.78 | 2.4 | +0.00 | +0.04 | **7.12x** | `CANDIDATO_F1` | +863.85 (4) | +2456.73 (4) |
| `CTX_EFICIENCIA_FLUJO_VOL(ratio_vol_min=1.0,ventana_ef=14)|GAT_BANDA_RUIDO_MOMENTUM_LONG(k_sigma=1.5)|SAL_HORIZONTE_FIJO_N_BARRAS(barras=4)` | +1.74 | 9.4 | +0.00 | -0.04 | **6.97x** | `CANDIDATO_F1` | +151.91 (38) | +3499.03 (36) |
| `CTX_CALENDARIO_TOM_MACRO(dias_fin_mes=3)|GAT_RUPTURA_RANGO_LONG(lookback_barras=12)|SAL_OVERNIGHT_APERTURA(hora_salida=09:30)` | +1.75 | 5.8 | +0.00 | +0.26 | **6.84x** | `CANDIDATO_F1` | +1279.36 (10) | +3434.98 (9) |
| `CTX_CALENDARIO_TOM_MACRO(dias_fin_mes=2)|GAT_IBS_EXTREMO_LONG(ibs_max=0.25)|SAL_HORIZONTE_FIJO_N_BARRAS(barras=4)` | +1.70 | 8.5 | +0.00 | +0.16 | **6.80x** | `CANDIDATO_F1` | +1788.81 (15) | +8612.78 (14) |
| `CTX_REGIMEN_CALMA_HMM(percentil_calma_max=0.8,ventana_vol=21)|GAT_RETROCESO_HACIA_VWAP_LONG(desvio_vwap_atr=1.5)|SAL_HORIZONTE_FIJO_N_BARRAS(barras=8)` | +1.68 | 14.7 | +0.00 | -0.02 | **6.72x** | `CANDIDATO_F1` | -442.11 (38) | -260.72 (40) |
| `CTX_EFICIENCIA_FLUJO_VOL(ratio_vol_min=1.0,ventana_ef=14)|GAT_REBALANCEO_TOM_LONG(dias_antes_cierre_mes=3)|SAL_HORIZONTE_FIJO_N_BARRAS(barras=4)` | +2.33 | 18.2 | +0.00 | +0.35 | **6.66x** | `CANDIDATO_F1` | +1286.39 (18) | +7884.20 (17) |
