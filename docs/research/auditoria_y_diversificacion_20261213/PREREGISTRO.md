# Pre-registro: diversificación ortogonal multi-activo y mayor frecuencia (`DESC + REP`, `14` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-13
Etapa del embudo: EF2/EF3 (medición en `DESC` y `REP` de `edgelab.holdout.a5_bloque`; `HOLDOUT`, `EMBARGO` y `TERMINAL >= 2026-10-01` 100% sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 sólo DESC/REP sin tocar HOLDOUT/TERMINAL; §3 costos canónicos `edgelab.costos` y K33 declarado para `ZN`/`ZB` dentro de `costos.estimados_permitidos`, más spread real `ask-bid` medido en M1 Dukascopy; §4/#11 dos preguntas + `K61` rezago causal en VIX; §K68 `excluye` ventanas de empalme `roll_nt8`).
Antecedentes: `tools/antecedentes.py`: `F-FIN-DE-MES-TESOROS-TRES-SENALES` (flujo fin de mes en bonos `ZN`/`ZB`), `F-COMPRESION-VOL-CRECE` y `F-GLOBAL-VOLCOMP-M1DK-B` (compresión de VIX aplicada a índices internacionales M1 con spread real y corrección K61), `F-PRIMAS-CANASTA-HOLDOUT-A6` y `F-FABRICA-FRECUENTE-PROP-V4`, y `NO_REPETIR`: `F-TRANSFER-TESOROS-FIN-MES-OTRAS-CLASES`, `F-FLUJOS-INST-20Y`, `F-CRASH-VIX-INVERTIDA-REFUTADO`, `F-FILTROS-CONTEXTO-SIN-FILTRO`, `F-FABRICA-PRIMAS-PROP-V3`, `F-MOTOR-SWING-PROP`, `F-TEMPORADA-RESULTADOS-VARIANTES-NO`.
Cambio respecto a falla previa: en cumplimiento de `NO_REPETIR`, `TOM_TESOROS` se limita estrictamente a futuros de bonos del Tesoro (`ZN`, `ZB`, prohibido transferirlo a renta variable/metales/FX por `F-TRANSFER-TESOROS-FIN-MES-OTRAS-CLASES`); `FTQ_VIX` es una regla activa de cobertura en `ZN/ZB/GC` durante picos agudos de VIX (no un filtro de crash en equity ni un filtro sobre T/RQ5); `VOLCOMP_GLOBAL_M1` usa M1 pre-subasta Dukascopy con spread real `ask - bid` (`0,9–2,5 bps`) y rezago estricto K61 (`vix_close` de fecha calendario `<= d - 1`), y `TT_GLOBAL_M1` evalúa la variante semanal `Turnaround Tuesday` en M1 internacional real (aumentando frecuencia ortogonal).
Potencia previa: cada celda dispone de ~120 a ~240 meses acumulados entre `DESC` y `REP` (`~150–380` ops por celda en `VOLCOMP` y `TT`, `~140` ops en `TOM_TESOROS`, `~45–65` episodios en `FTQ_VIX`); en canasta por familia la potencia supera `0,75–0,85` para `0,15 R`, y el foco es suma marginal en `Sharpe`, `N_eff`, reducción de `MDD` de cola izquierda y `ops/mes` de la super-cartera.

## Justificación económica y cómo podría refutarse

- **Justificación económica:**
  1. **`TOM_TESOROS` (`ZN`, `ZB`):** rebalanceo obligatorio de extensión de duración de índices de renta fija a fin de mes (`T-3` apertura a `T+1` cierre NY). Cero correlación con acciones.
  2. **`FTQ_VIX_BONOS_ORO` (`ZN`, `ZB`, `GC`):** prima de *Flight-to-Quality* (flujo hacia activos refugio cuando `VIX[d-1] > 1,20 × SMA20(VIX)[d-1]` y `VIX[d-1] >= 20`, tenencia `5` sesiones) con correlación esperada negativa/nula en crisis bursátiles.
  3. **`VOLCOMP_GLOBAL_M1` (`DEUIDXEUR`, `FRAIDXEUR`, `GBRIDXGBP`, `JPNIDXJPY`, `AUSIDXAUD`):** compresión de volatilidad implícita global (`z-score 6d(VIX) < -1,0`, rezago causal `K61`) seguida de deriva alcista de `3` sesiones, medida con spread real `ask - bid`.
  4. **`TT_GLOBAL_M1` (`DEUIDXEUR`, `FRAIDXEUR`, `JPNIDXJPY`, `AUSIDXAUD`):** variante semanal de reversión de liquidez (`Turnaround Tuesday`: si el lunes cae `< -0,25 × ATR20`, compra `5 min` antes del cierre local hasta primera sesión positiva o tope `4` días) en M1 con spread real `ask - bid`, sumando frecuencia semanal al bloque `IBS_US` (`~8` ops/mes adicionales).
- **Cómo podría refutarse:**
  - Cualquier familia o celda con `R neto <= 0` en `DESC` o `REP`, que se anule con costo adverso (`adverso` / `2x spread`), que pierda contra su placebo de momento (`p > 0,10`), o que no sume mejora marginal en la super-cartera (`\Delta Sharpe <= 0` y correlación cola `> 0,30`).

## Reglas congeladas (`14` pruebas)

1. `TOM_TESOROS`: `ZN`, `ZB` (`2` pruebas), spread estimado K33 declarado para `ZN`/`ZB` dentro de `costos.estimados_permitidos`.
2. `FTQ_VIX`: `ZN`, `ZB`, `GC` (`3` pruebas).
3. `VOLCOMP_GLOBAL_M1`: `DEUIDXEUR`, `FRAIDXEUR`, `GBRIDXGBP`, `JPNIDXJPY`, `AUSIDXAUD` (`5` pruebas).
4. `TT_GLOBAL_M1`: `DEUIDXEUR`, `FRAIDXEUR`, `JPNIDXJPY`, `AUSIDXAUD` (`4` pruebas).

K68: excluye — las ventanas que cruzan un empalme de contrato en futuros NT8 (`edgelab.metasimu.roll_nt8`) no se operan; lectura directa de `edgelab.research.m1_intradia.leer_m1nt8`.
Diagnóstico de mecanismo: no aplica búsqueda de grilla — se evalúan `14` celdas fijas con umbrales heredados/pre-fijados (`n_efectivo = 1` por celda); se reportan `DESC`, `REP`, `DESC+REP` y contribución marginal (`\Delta Sharpe`, `\Delta N_eff`, `\Delta ops/mes`) sobre la super-cartera.
Pregunta 1: serie neta en `DESC` y `REP` por separado y conjunto (`R/op`, `R/mes`, `Sharpe` con `IC90`, `t`, `p_boot`) pagando `Benjamini-Hochberg (q = 0,10)` sobre `14` pruebas.
Pregunta 2: exceso frente a placebo de momento (`B = 400`) y comparación contra exposición pasiva equivalente; correlación normal y en el peor `20%` de meses equity US.
Frecuencia: esperamos `~2–3` ops/mes de `TOM_TESOROS`, `~0,5–1` ops/mes episódicas de `FTQ_VIX`, `~10–14` ops/mes de `VOLCOMP_GLOBAL_M1` y `~6–8` ops/mes de `TT_GLOBAL_M1` (`~20–25` ops/mes nuevas potenciales).
