# Pre-registro: ibs_global_sectores_20261214 (`IBS_GLOBAL_SECTORES_20261214`, `3` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF2/EF3 (`DESC` primero; lectura única congelada en `REP` SÓLO para pruebas que superen `BH q=0,10` + placebo `p<0,05` en `DESC`; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 spread real medido M1 Dukascopy + K66 exceso de caja `risk_free_dtb3_prev` + fricción `2 bps` base / `5 bps` adverso en ETFs; §4/#11 lectura en dos preguntas).
Antecedentes: `PISTA_VIVA`: `F-IBS-U20-YM-DESC`, `F-IBS-DAX-DESC`, `F-IBS-INDICES-TRANSFIERE-DESC`; `NO_REPETIR`: `F-DIV-ORT-NO-REPETIR-20261213`, `F-MESETAS-DECORRELACIONADAS-NO-RINDEN`.
Cambio respecto a falla previa: Se evita por completo `VOLCOMP` / `Turnaround Tuesday` / `FTQ_VIX` (`F-DIV-ORT-NO-REPETIR-20261213`) y grilla de variantes (`F-MESETAS-DECORRELACIONADAS-NO-RINDEN`). Se toma **una sola regla congelada** (`IBS <= 0,20 -> salida primer cierre IBS > 0,50`) heredada de `F-IBS-U20-YM-DESC` sin tocar parámetros y se la expande a 17 activos líquidos independientes + 1 pata Market-Neutral: (1) `IBS_U20_INTL6_M1` (6 índices Dukascopy M1 `DEUIDXEUR, FRAIDXEUR, GBRIDXGBP, JPNIDXJPY, AUSIDXAUD, HKGIDXHKD` con spread real ask-bid `1x`/`2x`), (2) `IBS_U20_SECTORES_11ETF` (11 ETFs sectoriales y globales `XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, EFA, EEM` en `DESC` con exceso K66 `DTB3` y costo `2/5 bps`), y (3) `XS_SECTOR_IBS_MN_9ETF` (spread dollar-neutral largo top-2 menor IBS `<= 0,30` vs corto top-2 mayor IBS `>= 0,70` entre los 9 sectores S&P, retención 1 sesión).
Potencia previa: En `DESC` (`2016–2026` M1 Dukascopy ~`75` meses, `2006–2026` ETFs ~`140` meses), `IBS_U20_INTL6_M1` genera ~`15–20 ops/mes`, `IBS_U20_SECTORES_11ETF` ~`25–35 ops/mes` y `XS_SECTOR_IBS_MN_9ETF` ~`6–12 pares/mes` (~`800–4.000` ops totales en `DESC`), potencia >`0,90` para detectar `Sharpe >= 0,70`.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** La presión vendedora intradía hasta el cierre al contado (`IBS <= 0,20`) genera inventario en creadores de mercado y liquidez que revierte hacia el equilibrio en los 1–3 días siguientes (`IBS > 0,50`). Al expandir la misma regla sin re-optimizar a 6 bolsas internacionales en horario local y 11 ETFs sectoriales/globales (y su spread neutral entre sectores ganadores y rezagados del día), se multiplica la frecuencia operativa y el `N_eff`.
- **Cómo podría refutarse:** Si en `DESC` las canastas no superan `BH (q = 0,10)`, pierden bajo spread `2x` / `5 bps + K66`, o no superan el placebo de momento permutado (`B = 400`, `p < 0,05`), quedan descartadas sin abrir `REP` ni `HOLDOUT`.

K68: no aplica — ETFs al contado con exceso de caja K66 (`DTB3`) e índices CFD Dukascopy M1 al contado sin salto de roll CME.
Diagnóstico de mecanismo: no aplica — 3 pruebas prespecificadas sobre regla congelada `IBS U20`, sin grilla.
Pregunta 1: Serie neta mensual en `DESC` (`base` / `adverso` con K66 en ETFs y spread real `1x`/`2x` en M1 Dukascopy) tras corrección BH (`q = 0,10`) sobre 3 pruebas; lectura única congelada en `REP` únicamente para las ganadoras.
Pregunta 2: Exceso frente a placebo de momento/cross-sectional (`B = 400`, `p < 0,05`) y correlación mensual contra `IBS_ES_YM` y `CRIPTO_COMBO` en `DESC`.
Frecuencia: Alta frecuencia multi-activo (`15–35+ ops/mes` en canastas `IBS_U20` y `6–12 pares/mes` en `XS_SECTOR_IBS_MN_9ETF`); el reporte declarará `ops/mes`, `R/op`, `R/mes`, `t`, `IC90`, `MDD`, episodios y desglose por activo.
