# Pre-registro: Frente Defensivo / No-Equity (`TOM_DURACION_4` + `PRE_FOMC_NO_EQUITY_6`, `DESC + REP`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF2/EF3 (medición en `DESC` y `REP` de `edgelab.holdout.a5_bloque`; `HOLDOUT`, `EMBARGO` y `TERMINAL >= 2026-10-01` 100% sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 `DESC+REP` sin tocar HOLDOUT/TERMINAL; §3 costos canónicos `edgelab.costos` con K33 declarado en `ZN/ZB/6B/SI/HG/CL`, más exceso de caja K66 `risk_free_dtb3_prev` en `IEF/TLT`; §4/#11 lectura en dos preguntas; §K68 `excluye` ventanas con empalme `roll_nt8`).
Antecedentes: `tools/antecedentes.py`: `F-FIN-DE-MES-TESOROS-TRES-SENALES` (flujo fin de mes en bonos/ETFs de duración), `F-PRE-FOMC-TRANSFER-CLASES` (deriva 24h pre-FOMC en 8 futuros fuera de índices, `N_eff=5,03`, placebo `p=0,002`), y `NO_REPETIR`: `F-TRANSFER-TESOROS-FIN-MES-OTRAS-CLASES`, `F-SUBASTAS-TESORO-CICLO`, `F-SUBASTA-TESORO-24H`, `F-FTQ-VIX-GC-HOLDOUT-NO`, `F-ANUNCIOS-MACRO-DIAS`.
Cambio respecto a falla previa: en cumplimiento de `F-TRANSFER-TESOROS-FIN-MES-OTRAS-CLASES` y `F-FTQ-VIX-GC-HOLDOUT-NO`, `TOM_DURACION_4` restringe el flujo de fin de mes estrictamente a activos de duración del Tesoro (`ZN`, `ZB`, `IEF`, `TLT`, pagando K66 exceso de caja), y `PRE_FOMC_NO_EQUITY_6` prueba la deriva pre-FOMC prespecificada en canasta multi-clase sin índices ni tasas (`6E, 6B, GC, SI, HG, CL`) donde el bruto supera ampliamente el costo base, evitando los contratos con fricción adversa excesiva (`ZN`, `ZB`, `NG`).
Potencia previa: cada canasta acumula ~`180` meses `DESC+REP` (`~180` eventos mensuales en `TOM_DURACION_4` y `~140` comunicados FOMC × `6` instrumentos = `~840` eventos en `PRE_FOMC_NO_EQUITY_6`), con `N_eff` esperado `~1,1` en duración y `~3,5+` en macro multi-clase (`potencia ~0,40–0,65` para `0,10–0,15 R/op`); el objetivo principal es la contribución marginal (`Δ Sharpe`, `Δ N_eff`, correlación cola 20% equity) como cobertura defensiva sobre el Núcleo 3P.

## Justificación económica y cómo podría refutarse

- **Justificación económica:**
  1. **`TOM_DURACION_4` (`ZN`, `ZB`, `IEF`, `TLT`):** extensión de duración obligatoria de fin de mes en carteras indexadas de renta fija (`Bloomberg US Aggregate`), comprando en `T-3` (últimos 3 días hábiles del mes) hasta el cierre de `T+1` (1er día hábil del mes siguiente). Cero correlación positiva con caídas bursátiles.
  2. **`PRE_FOMC_NO_EQUITY_6` (`6E, 6B, GC, SI, HG, CL`):** compresión de incertidumbre y cobertura previa al comunicado FOMC (`24h` hasta el día del comunicado `is_fomc_day`, entrada cierre sesión previa -> salida cierre sesión previa/comunicado causal M1), documentada en PR 205 con exceso sobre placebo `p = 0,002` y `N_eff = 5,03`.
- **Cómo podría refutarse:**
  - Si en `DESC` o `REP` alguna canasta rinde `R neto <= 0`, cae bajo costo `adverso`, no supera su placebo de momento (`B = 400`), o no mejora ni descorrelaciona (`corr cola 20% >= 0,25`) al Núcleo 3P.

## Reglas congeladas (`2` pruebas BH)

1. **`TOM_DURACION_4`:** canasta equiponderada de `ZN`, `ZB` (M1 NT8, costos canónicos `edgelab.costos` K33, excluyendo empalmes K68) + `IEF`, `TLT` (diario Yahoo `fabrica_primas_prop`, `5 bps` RT + exceso de caja K66 `risk_free_dtb3_prev`), entrada apertura `T-3` (ETFs cierre previo) a cierre `T+1`.
2. **`PRE_FOMC_NO_EQUITY_6`:** canasta equiponderada de `6E, 6B, GC, SI, HG, CL` (M1 NT8, costos canónicos `edgelab.costos` K33 donde corresponda, excluyendo empalmes K68), compra en cierre sesión `d-1` (apertura `18:00 ET` de la sesión `is_fomc_day`) y salida a las `13:55 ET` antes del comunicado (`14:00 ET`) de la sesión `is_fomc_day`.

K68: excluye — en `ZN, ZB, 6E, 6B, GC, SI, HG, CL` M1 NT8 se excluyen todas las ventanas con empalme de contrato vía `edgelab.metasimu.roll_nt8`.
Diagnóstico de mecanismo: no aplica búsqueda de grilla — se evalúan exactamente `2` canastas prespecificadas con parámetros congelados (`n_efectivo = 1` por prueba); se reporta `DESC`, `REP`, `DESC+REP` y contribución marginal sobre el Núcleo 3P.
Pregunta 1: serie neta mensual en `DESC`, `REP` y `DESC+REP` (`R neto/op`, `R/mes`, `Sharpe` con `IC90`, `p_boot`) con `BH (q = 0,10)` sobre `2` pruebas.
Pregunta 2: exceso frente a placebo de momento (`B = 400`, fechas aleatorias fuera de fin de mes / fuera de FOMC en `DESC+REP`) y correlación normal y en cola izquierda `20%` frente al Núcleo 3P.
Frecuencia: ~`1,0` evento/mes en `TOM_DURACION_4` (`~4` ops/mes entre los 4 vehículos) y ~`0,67` eventos FOMC/mes en `PRE_FOMC_NO_EQUITY_6` (`~4` ops/mes entre los 6 mercados); se reporta `R/mes`, `%` meses positivos y contribución marginal al Núcleo 3P.
