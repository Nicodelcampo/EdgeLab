# Auditoría de Rescate Histórico — Criterio Motor 2 Etapas + `U1-CRUZADO`

Fecha: `2026-12-07` | Script: `tools/auditar_corridas_historicas_2etapas.py`
Escaneadas **`263` corridas** de embudo (`estado.json`) → **`158` corridas únicas** (deduplicadas por `(experimento, sensor, ejecución)`) + módulos `edgelab/research/*.py` + `FACTORES.jsonl`.

---

## 1. Mapa por familia / indicador propio (`158` únicas)

| Familia / Raíz | Únicas | En Cartera v2/v3 | Llegaron a REP | **Tier 1A (Rescate REP)** | **Tier 1B (Tardías / DESC fuerte)** |
|---|---:|---:|---:|---:|---:|
| CVGAP / Corredor Vol Gaps | 16 | 3 | 10 | **1** | **4** |
| Estructura Intradía | 52 | 2 | 22 | **3** | **0** |
| LUX-IMB / Zonas U1 | 18 | 2 | 11 | **1** | **2** |
| ESPEJO | 23 | 0 | 16 | **1** | **1** |
| HFTZones / Barreras | 3 | 0 | 1 | **0** | **2** |
| Intento Fallido | 6 | 0 | 5 | **0** | **1** |
| aVolCluster / AVCL | 5 | 2 | 3 | **0** | **1** |
| Doble Retroceso | 10 | 1 | 10 | **0** | **0** |
| Segundo Intento | 10 | 0 | 3 | **0** | **0** |
| PreRange | 6 | 0 | 5 | **0** | **0** |
| Absorción / Clímax | 4 | 0 | 0 | **0** | **0** |
| BigTrap2 / BT2 | 3 | 2 | 1 | **0** | **0** |
| Picos Defendidos | 2 | 0 | 1 | **0** | **0** |

---

## 2. Tier 1A — Pasaron `DESC` y replicaron en `REP` fuera de Cartera v2/v3

| Rank | `CID` | Raíz (`exp`) | Sensor -> Ejec | Unit | Meseta / Resc. | `p_Simes` | `DESC -> REP` mejor celda | Fricc. | Score | Notas |
|---:|---|---|---|---|---|---:|---|---:|---:|---|
| 1 | `CVGAP2-ES` | CVGAP / Corredor Vol Gaps (`cvgap2`) | ES -> ES | R | 1/5 | 0.1778 | DESC +0.399 (n=31, lo=+0.166) -> REP +0.459 (n=14, lo=+0.052, p=0.0338, ret=115%) | 47.9x | **20.1** | NICO |
| 2 | `ZGAP-NQ` | LUX-IMB / Zonas U1 (`zonas_gaps`) | NQ -> NQ | pts | 0/3 | 0.3671 | DESC +37.161 (n=55, lo=+13.409) -> REP +29.704 (n=66, lo=+6.546, p=0.0231, ret=80%) | 106.8x | **10.3** | NICO, fam_con_ventana |
| 3 | `ORO-ALM-GC-R` | Estructura Intradía (`oro_almuerzo_ruptura`) | GC -> GC | R | 1/1 | 0.5925 | DESC +0.425 (n=54, lo=+0.143) -> REP +0.505 (n=18, lo=+0.008, p=0.0585, ret=119%) | 104.9x | **9.7** |  |
| 4 | `ORO-ALM-CFD-R` | Estructura Intradía (`oro_almuerzo_ruptura`) | DK:XAUUSD -> GC | R | 1/1 | 0.6474 | DESC +0.541 (n=35, lo=+0.198) -> REP +0.478 (n=21, lo=+0.064, p=0.0324, ret=88%) | 122.0x | **9.4** | fam_con_ventana |
| 5 | `ESPEJOPICOS2-GC` | ESPEJO (`espejo_picos2`) | GC -> GC | R | 0/1 | 0.7415 | DESC +0.691 (n=31, lo=+0.189) -> REP +0.789 (n=17, lo=+0.029, p=0.0371, ret=114%) | 17.9x | **8.6** | NICO, canasta_REF |
| 6 | `TORI-NQ-R` | Estructura Intradía (`tori_trend_toque3`) | NQ -> NQ | R | 0/2 | 0.1603 | DESC +0.537 (n=33, lo=+0.219) -> REP +0.445 (n=27, lo=+0.122, p=0.0080, ret=83%) | 8.4x | **6.8** |  |

---

## 3. Tier 1B — Detenidas tarde (`BLOQUEADA` / `SIN_REGLA_OPERABLE`) o ahogadas en `DESC` sin llegar a medir `REP`

Aquí aparecen las corridas de tus indicadores donde `DESC` mostró picos fuertes (`max_t` o `pistas sin nominación`) pero **el filtro de 1 etapa (`FDR q <= 0,10` / `sin_top5` / falla de grilla) las mató antes de probar `REP`** — exactamente lo que pasaba con `U1` antes de extraer `Top-K`:

| `CID` | Raíz (`exp`) | Sensor -> Ejec | Estado / Final | Evidencia `DESC` / Motivo |
|---|---|---|---|---|
| `CONF-CVR-NQ` | CVGAP / Corredor Vol Gaps (`confluencia_cvgap_racimos`) | NQ -> NQ | `PISTAS_VIVAS` | eval=45456, pistas_sin_nom=40, nulo_max=3.762294295061895 · _pistas a réplica: 0 de 20 confirmadas una por una (nivel 0.003607974489558189, p Simes 0.877240_ |
| `U1-ZONAS-ES-R` | LUX-IMB / Zonas U1 (`u1_zonas`) | ES -> ES | `SIN_REGLA_OPERABLE` | eval=268783, pistas_sin_nom=40, nulo_max=None · _ningún tope conserva el edge (la pérdida máxima no se puede acotar)_ |
| `CONF-CVR-ES` | CVGAP / Corredor Vol Gaps (`confluencia_cvgap_racimos`) | ES -> ES | `SIN_CANDIDATAS` | eval=46968, pistas_sin_nom=40, nulo_max=2.3436162779099456 · _pistas a réplica: 0 de 20 confirmadas una por una (nivel 0.003607974489558189, p Simes 0.999562_ |
| `CVGAP-CFD-NQ-R` | CVGAP / Corredor Vol Gaps (`corredor_vol_gaps`) | DK:USATECHIDXUSD -> NQ | `BLOQUEADA` | eval=71792, pistas_sin_nom=27, nulo_max=None · _la familia CORREDOR_VOL_GAPS_CFD_NQ ya tiene su única apertura del holdout (CVGAP-CFD-NQ)_ |
| `ESPEJO10TT-GC` | ESPEJO (`espejo_macro_tiempo`) | GC -> GC | `SIN_CANDIDATAS` | eval=5776, pistas_sin_nom=32, nulo_max=2.1073694105789933 · _ninguna pista nominada por FDR q 0.1 cumple la selección; nulo publicado ({'max': 2.10736941057_ |
| `HFT-GC-P10-VETO-R` | HFTZones / Barreras (`hft_gc_p10_veto`) | GC -> GC | `SIN_CANDIDATAS` | eval=4166, pistas_sin_nom=33, nulo_max=1.9851264241632454 · _ninguna pista nominada por FDR q 0.1 cumple la selección; nulo publicado ({'max': 1.98512642416_ |
| `CVGAP2-USA30` | CVGAP / Corredor Vol Gaps (`cvgap2`) | DK:USA30IDXUSD -> DK:USA30IDXUSD | `SIN_REGLA_OPERABLE` | eval=47280, pistas_sin_nom=12, nulo_max=None · _ningún tope conserva el edge (la pérdida máxima no se puede acotar)_ |
| `IFH-LUX-CFD-NQ-R` | Intento Fallido (`intento_fallido_hacia_lux`) | DK:USATECHIDXUSD -> NQ | `SIN_CANDIDATAS` | eval=1140, pistas_sin_nom=40, nulo_max=1.7421748479522443 · _ninguna pista nominada por FDR q 0.1 cumple la selección; nulo publicado ({'max': 1.74217484795_ |
| `HFT-GC-P10-CAPTP-R` | HFTZones / Barreras (`hft_gc_p10_captp`) | GC -> GC | `SIN_CANDIDATAS` | eval=4416, pistas_sin_nom=37, nulo_max=1.7204328250868604 · _ninguna pista nominada por FDR q 0.1 cumple la selección; nulo publicado ({'max': 1.72043282508_ |
| `IF-AVCL-NQ-R` | aVolCluster / AVCL (`intento_fallido_avcl`) | NQ -> NQ | `BLOQUEADA` | eval=None, pistas_sin_nom=None, nulo_max=None · _campaña: ['n_celdas_por_canal 1080 != 810 celdas que corre el experimento']_ |
| `U1-6B-FUT-GRILLA-C-R` | LUX-IMB / Zonas U1 (`u1_cfd`) | DK:GBPUSD -> 6B | `SIN_CANDIDATAS` | eval=65132, pistas_sin_nom=29, nulo_max=1.4144015275472577 · _ninguna pista nominada por FDR q 0.1 cumple la selección; nulo publicado ({'max': 1.41440152754_ |

---

## 4. Tier 2 — Oportunidades `Sensor ≠ Ejecución` (patrón `U1-CRUZADO`)

Corridas en **CFD** que mostraron señal en `REP` (`n_rescatables >= 1` o `p_Simes <= 0,45`) y no tienen aún versión cruzada promovida hacia futuro:

| Raíz (`exp`) | `CFD CID` | Sensor CFD | `p_Simes` CFD | Resc. | Mejor celda REP (`media`, `n`, `p`) | Futuro directo | En Cartera CFD? |
|---|---|---|---:|---:|---|---|---|

---

## 5. Tier 3 — Indicadores propios de Nico pre-embudo / sin corrida moderna en `R` (`49` módulos)

| Raíz | Módulo (`edgelab/research/`) | ¿Tuvo embudo en pts? |
|---|---|---|
| LUX-IMB / Zonas U1 | `edgelab.research.areas_expansion` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.areas_expansion_run` | No (exploratorio / pre-embudo) |
| aVolCluster / AVCL | `edgelab.research.avolclusterpoi_funnel` | No (exploratorio / pre-embudo) |
| HFTZones / Barreras | `edgelab.research.barreras_hft` | No (exploratorio / pre-embudo) |
| HFTZones / Barreras | `edgelab.research.barreras_hft_tramo` | No (exploratorio / pre-embudo) |
| DeltaSweep | `edgelab.research.deltasweep_nq` | No (exploratorio / pre-embudo) |
| DeltaSweep | `edgelab.research.deltasweep_pat` | No (exploratorio / pre-embudo) |
| DeltaSweep | `edgelab.research.deltasweep_seq` | No (exploratorio / pre-embudo) |
| Estructura Intradía | `edgelab.research.ema_zone_desc` | No (exploratorio / pre-embudo) |
| Estructura Intradía | `edgelab.research.ema_zones` | No (exploratorio / pre-embudo) |
| ESPEJO | `edgelab.research.espejo_macro_10t` | No (exploratorio / pre-embudo) |
| ESPEJO | `edgelab.research.espejo_nulo` | No (exploratorio / pre-embudo) |
| ESPEJO | `edgelab.research.espejo_regla` | Sí (solo pts) |
| LUX-IMB / Zonas U1 | `edgelab.research.expansion_zonas` | Sí (solo pts) |
| HFTZones / Barreras | `edgelab.research.hft2_rapido` | No (exploratorio / pre-embudo) |
| HFTZones / Barreras | `edgelab.research.hft_clusters_info` | No (exploratorio / pre-embudo) |
| HFTZones / Barreras | `edgelab.research.hft_contexto` | No (exploratorio / pre-embudo) |
| HFTZones / Barreras | `edgelab.research.hft_corridors` | No (exploratorio / pre-embudo) |
| HFTZones / Barreras | `edgelab.research.hft_rebotes` | No (exploratorio / pre-embudo) |
| HFTZones / Barreras | `edgelab.research.hft_ruptura` | No (exploratorio / pre-embudo) |
| Intento Fallido | `edgelab.research.intento_fallido` | No (exploratorio / pre-embudo) |
| Intento Fallido | `edgelab.research.intento_fallido_b80` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.lux_imb` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.lux_imb_series` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.luximb_amarilla` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.luximb_amarilla_ds` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.luximb_amarilla_r` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.luximb_amarilla_r2` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.luximb_amarilla_r3` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.luximb_ejecucion` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.luximb_grilla` | No (exploratorio / pre-embudo) |
| HFTZones / Barreras | `edgelab.research.luximb_hft` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.luximb_hvn` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.luximb_hvn2` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.luximb_reacciones` | No (exploratorio / pre-embudo) |
| Picos Defendidos | `edgelab.research.picos_defendidos_a5` | No (exploratorio / pre-embudo) |
| HFTZones / Barreras | `edgelab.research.prerange_hft` | No (exploratorio / pre-embudo) |
| PreRange | `edgelab.research.prerange_zonas_cortes` | No (exploratorio / pre-embudo) |
| TBZ | `edgelab.research.tbz_bands` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.u1_combo_e0` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.u1_cruzado` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.u1_cruzado_causal` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.u1_cruzado_papel` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.u1_indaga` | No (exploratorio / pre-embudo) |
| Violet Zones | `edgelab.research.violet_zones` | No (exploratorio / pre-embudo) |
| aVolCluster / AVCL | `edgelab.research.vtau_avcl` | No (exploratorio / pre-embudo) |
| CVGAP / Corredor Vol Gaps | `edgelab.research.vtau_cvgap` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.vtau_racimos` | No (exploratorio / pre-embudo) |
| LUX-IMB / Zonas U1 | `edgelab.research.zonas_gaps` | Sí (solo pts) |

---

## 6. Guardas `NO_REPETIR` relacionadas (`17` registros en `FACTORES.jsonl`)
- **`F-HFT-CLUSTERS-K4-INFO`** (2026-11-10): Rebote e imán en clusters de 4 zonas HFT (la definición frecuente y angosta) contra un nivel cualquiera — _Rebote: real − control −0,021 (IC90 −0,043 a +0,001, MDE 0,033, 9.752 eventos en NQ/ES/GC/YM); imán: −0,014 (IC90 −0,033 a +0,004, MDE 0,028). El desenlace real ≈ 0, lejo_
- **`F-HFT-RUPTURA-RASGOS-SIN-EFECTO`** (2026-11-10): Volumen del cluster, pendiente de EMA 9/21, expansión limpia de la salida, eficiencia y duración de la última pasada no discriminan ruptura en clusters HFT grandes — _Todos los estratos entre −0,01 y +0,05 de ruptura (n ≈ 1.060 por estrato). Picos sin tomar ≥ 1 → rebote (−0,075, canal opuesto, sin pre-registrar)._
- **`F-HFT-CONTEXTO-CLUSTERS-GRANDES`** (2026-11-10): El contexto de otros clusters grandes (obstáculo adelante, el más nuevo, huella) no modula el rebote D0; respaldo, confluencia y densidad no tienen población con clusters tan escasos — _0 de 3 probadas nominadas (diferencias −0,06…+0,04, MDE 0,11–0,16); respaldo ≥2 y confluencia: 0 eventos._
- **`F-REBOTE-NIVEL-SESION-B`** (2026-11-11): Primer regreso a un nivel de la sesión (cada 600 s, banda X/4): no rebota, y la distancia a zonas HFT (espacio × tiempo) no lo cambia — _Réplica abr–sep, 29.560 eventos en NQ/ES/RTY/YM/GC: rebote −0,007 (se ≈ 0,006, 2/5 bloques); previas «sin zonas» −0,017/−0,023/−0,005, ninguna nominada ni estable; calibr_
- **`F-HFT-RUPTURA-RETROCESO-CONTRA-SESION-D`** (2026-11-11): Retroceso contra la tendencia de la sesión que llega a un cluster HFT grande: lo atraviesa — _Réplica abr–sep (cortes de DESC congelados): −0,023, 2/5 bloques, p 0,73. En DESC era +0,082 elegida entre 68 celdas (p de selección 0,24)._
- **`F-OP1-FADE-NIVEL-LIMPIO`** (2026-11-11): Fade pasivo (orden límite) del primer regreso a un nivel de la sesión, aun lejos de zonas HFT — _Abr–sep, NQ/ES/RTY/YM/GC, fills tick a tick: R neto −0,101 (reloj, fill conservador, objetivo X; bruto ≈ −0,02), 0/5 bloques; las 12 variantes (reloj/pivote × fill × geom_
- **`F-OP2-CONTINUACION-CLUSTER`** (2026-11-11): Continuación a mercado en el primer regreso a un cluster HFT grande (stop X, objetivo X) en NQ/ES/RTY — _DESC + réplica, 5.927 operaciones: R neto −0,079 (bruto 0,000), 0/5 bloques en los dos períodos; real − control +0,09 también en R. La expectativa (≈ −0,08) estaba escrit_
- **`F-LUXIMB-HFT-ZONAS`** (2026-11-11): Impulsos del visor en NQ con n ≥ 1…12 zonas HFT en el 25 % inicial (fade hacia A) — _Exploración (11.188 eventos, 4.998 celdas): nada sobre el nulo de la búsqueda (mejor t 2,1 vs p95 3,7). Real − control (stop 0,35·D) +0,13…+0,29 en DESC y −0,09…−0,20 en _
- **`F-DELTASWEEP-PATRONES`** (2026-11-14): Patrones de 2–5 disparos DeltaSweep (tiempo entre disparos 10–300 s, dispersión en precio, escalera) como señal en NQ — _≈79.000 celdas: ninguna sobre el nulo de la búsqueda; en DESC el R neto empeora con más disparos (PERM, V3) y ni la dispersión ni el tiempo entre disparos ordenan el resu_
- **`F-KNN-VOTO-NO-TRANSFIERE`** (2026-11-16): Capa KNN por voto mayoritario de vecinos (≥ 50 % ganadores) sobre reglas propias — _PREAPERTURA-NQ: no toma nada (baja tasa de acierto); CVGAP-ES-C: tomadas +0,16 R vs salteadas +0,51 R en réplica._
- **`F-ATRAS-M1-V2V4-REFUTADA`** (2026-11-18): Reglas elegidas por el embudo en 14 meses de ticks (ago-25 → sep-26) no tenían ventaja en los años limpios anteriores: «atrás» sobre M1 real de futuros, calibrado contra ticks (corr 0,89–0,998) — _v2 (motor corregido por K40): canasta de 5 (CVGAP2-GC#11, COMEX, IF-LUX-NQ de la v4; CVGAP-ES-C, PREAPERTURA-NQ de la v2) −193 R en 1.453 sesiones, 1/8 años positivos → R_
- **`F-AUDITORIA-UNIDADES-Y-VIEJAS`** (2026-11-18): Errores de unidad y escala: medir en ATR módulos que arriesgan mucho menos que un ATR (diluye la señal 3–10×), comparar épocas con parámetros en puntos fijos y medir puntos/op entre años con precios distintos. EdgeReplica era ajuste; el corto de las 04:15 del oro tiene sesgo real no operable solo — _En R, A20/E/F/V con señal en NQ 2020–2025 (no en ES/YM salvo E débil; posible ajuste del vendedor); T pasa ES/YM. EdgeReplica NQ 2006–2022 +0,0002 ATR (potencia 1,0) cont_
