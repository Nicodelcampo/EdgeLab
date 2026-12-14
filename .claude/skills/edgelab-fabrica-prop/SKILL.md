---
name: edgelab-fabrica-prop
description: >-
  Mapa técnico y empírico de FABRICA_PRIMAS_PROP (V1–V5) y CARTERA_MAESTRA_PROP para cuentas FTMO
  y Lucid. Incluye patas confirmadas, reglas descartadas, criterios ortogonales contra Carril2_Sell16
  y lecciones verificadas sobre frecuencia, RR negativo y Q_DLL. Activar al diseñar estrategias para props.
---

# EdgeLab — Fábrica de Primas Ortogonales para Props (`V1–V5`)

## 1. Arquitectura de Evaluación y Módulos Clave
- Núcleo base V1: `edgelab/fabrica_primas_prop.py` (`generar_todas_familias_dr`, `tamizar_y_empaquetar_prop`, `aplicar_posiciones_y_costos_d1`, `_cme_fric_pct_df`).
- Tamiz ortogonal endurecido (`V3+`): `edgelab/fabrica_primas_prop_v3.py::tamizar_v3_ortogonal(..., max_corr_normal_desc=0.30)`.
  Exige en `DESC`: `Sh > 0,15`, `Sh_2x > 0`, `|corr_cola_izq_5%| <= 0,25` y `|corr_normal_DESC| <= 0,30` contra `Carril2_Sell16`.
- Evaluador Prop (`FTMO Swing 100K` + `Lucid 50K/150K` K28): `tools/censo_prop_swing_intradia.py` + `tools/cartera_lucid.py` + `tools/cartera_operativa_20261127.py`.

## 2. Patas Confirmadas y Métricas en `DESC+REP` (`2011–2026-09`)
- **Base (`2020–2026-09`):** `Carril2_Sell16`, `Global_VolComp_M1DK`, `RP_Canasta_InvVol`, `CME_Div10`.
- **V1 (`CONFIRMA`, `CARTERA_MAESTRA_V1`):**
  - `FAM_CALENDARIO_FLUJOS` (`C1_ALTA`): `DR Sh = 1.043` (`t = 3.53`, `corr = 0.04`).
  - `CARTERA_MAESTRA_V1` (`Base_10x`): `Sh vivo = 0.816`, FTMO `sd_750` `Q_DLL = 0.252`, `EV = $332/m`.
- **V2 (`CONFIRMA`, `N_eff = 4.56`):**
  - `FAM_ESTAC_METALES_ENERGIA` (`C1_ALTA`): `DR Sh = 0.892` (`t = 3.02`, `2x = 0.763`, `corr = 0.0748`).
  - `FAM_CREDITO_FTQ_ROTACION` (`C2_MEDIA`): `DR Sh = 0.557` (`t = 1.89`, `2x = 0.344`, `corr = 0.0345`).
  - `FAM_GLOBAL_DUAL_MOM` (`C2_MEDIA`): `DR Sh = 0.574` — pasó cola `5%` (`0.1094`) pero trae `corr = 0.5114` con `Carril2_Sell16` (sube `Q_DLL` de `0.252` a `0.322`).
- **V4 (`CONFIRMA`, `N_eff = 4.57`):**
  - `FAM_BONOS_METALES_MOM_ACTIVO` (`C1_ALTA`, `{TLT, IEF, GLD, DBC, HYG, LQD}` rotado cada `3d` sobre `SHY` en exceso de caja): **`93.0%` días activos**, `DR Sh = 0.798` (`t = 2.7`), `2x = 0.738`, `corr = 0.058`.
  - `CARTERA_MAESTRA_V4` (`Base_10x`): `Sh vivo = 0.823`, mejor FTMO `EV = $600/m` (`sd_1250`), `FTMO sd_750 P(cob) = 0.525` (`Q_DLL = 0.340`).

## 3. Lecciones Empíricas y Frentes Descartados (`NO_REPETIR` / Refutados)
1. **Estrategias muy esparsas inflan `Q_DLL` en FTMO:** `FAM_EVENTOS_FOMC_DRIFT` (`V3 C1_ALTA`, `DR Sh = 0.446`, `~16 días/año`) escalada por `1/std(full)` en `recentrar_serie` disparó `Q_DLL` a `0.500`. Acotar riesgo por volatilidad activa si se reintenta.
2. **Intradía M1 frecuente en futuros CME NO-equity pierde contra fricción real K34/K33:** en `V4`, `FAM_INTRA_ON_FADE_RRNEG` (`SL=1.5*ATR / TP=0.75*ATR`, `86%` días), `FAM_INTRA_LONDON_FIX_FX` (`63.6%` días) y `FAM_INTRA_NOISE_BAND_NO_EQ` (`98.2%` días) cayeron a `DR Sh` entre `-1.136` y `-2.246`. El intradía M1 ganador sigue concentrado en índices US RTH (`DIVERSIFICADA10` en `NQ/ES`).
3. **Desmediado directo `pos - E_causal[pos]` (`V5`) no captura timing puro:** sobre `995` estrategias `D1` (`100%` días activos), mantuvo exposición inversa en los días sin señal y perdió en ambos universos (`ALL DR Sh = -0.27`, `NO_EQ DR Sh = -0.397`).
4. **Rotación frecuente ganadora:** frecuencia media-alta (`1–3d`) en activos líquidos macro/tasas/commodities/ETFs globales en exceso sobre `SHY` (`K66`) y paridad `1/vol` sí supera `2x` costos con correlación `< 0.10`.
