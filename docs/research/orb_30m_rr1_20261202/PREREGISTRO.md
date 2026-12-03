# Pre-registro — ORB-30M-RR1 Apertura NY 30m, Cuerpo M5, SL Opuesto vs 125 % y RR 1:1 (2026-12-02)

Estado: preregistrado
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — aplican K1–K56 (causalidad K48, potencia K49, K32 pre-registro antes de P&L, K33 costos estimados declarados en CL, custodia A5 estricta < 2025-08-01).
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Protocolo: `EF2` / A5 estricto (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT >= 2025-08-01` sellado e intocable).

Antecedentes: `tools/antecedentes.py` (`ORB_VARIANTES`, `ORB_RR_MENOR`, `ORB-V2-MC`, `ORB-V3-MEC`, `F-ORB5-BRUTO-ESTABLE`, `F-ORB-EMA20-NQ-STOP-OPUESTO`, `F-REELS-20261108`, `F-STOP-GRANDE-FRENTE-A-FRICCION`).

Cambio respecto a falla previa:
1. Contra `F-ORB5-BRUTO-ESTABLE`, `F-ORB-EMA20-NQ-STOP-OPUESTO` y `F-REELS-20261108` (`[NO_REPETIR]`): no se opera rango de 5m ni pullback EMA20. El rango inicial es de **30 minutos** tras la apertura regular de Nueva York (`09:30–10:00 America/New_York`, adaptado automáticamente al cambio de horario DST vía `minuto_ny`), la entrada exige **vela de 5m cerrada con cuerpo del lado externo** (`C > OR30_Hi` y `C > O`, o espejo corto), el stop es el lado opuesto del rango 30m (`SL100`) o un `25 %` más allá (`SL125`), el target es fijo `1:1` y el tamaño de contrato se normaliza en `R` al riesgo inicial constante (`rg = |ref - stop|`).
2. Se mide explícitamente frente a `OR30_CTRL_OPUESTO` (misma vela, mismo riesgo, dirección contraria).

Potencia previa: Evaluación agregada sobre 5 futuros M1NT8 (`NQ, ES, YM, GC, CL`, 2008–2025-07; `conteo = 30` celdas totales <= 500 de K4). Se declara spread estimado 1 tick para `CL` (K33). Criterio mínimo: `n >= 30`, fricción `<= 0,08 R`, superación de `OR30_CTRL_OPUESTO` y p95 del nulo de búsqueda.

Diagnóstico de mecanismo: `tablas.py explorar` compara `OR30_SL100_RR1` vs `OR30_SL125_RR1` frente a `OR30_CTRL_OPUESTO` y filtros de amplitud del rango (`rango_chico`, `rango_medio`, `rango_grande`, `cuerpo_fuerte` + VWAP), evaluando en `edgelab.metasimu.confianza_v3` (`M = 30`) en `DESC`.

- **Justificación económica:** El rango de 30 minutos tras la apertura cash de Nueva York (`09:30–10:00 NY`) es lo bastante amplio para absorber el barrido inicial sin disparar fricción excesiva; exigir cierre de cuerpo de 5m fuera del rango reduce trampas de mecha, y dar un margen extra del `25 %` al stop (`SL125`) prueba si evitar barridos justo detrás del rango mejora la razón ganancia/riesgo `1:1` a riesgo monetario constante por operación.
- **Cómo podría refutarse:** (a) Si el RR `1:1` sobre `09:30–10:00 NY` no supera `50 %` de acierto ni a `OR30_CTRL_OPUESTO` en `DESC` (`<= 2018`); (b) si el `SL125` no mejora el bruto ni el neto respecto a `SL100` o cae por fricción en estrés `2x`.

## Definiciones a explorar (`30` celdas totales)
1. `OR30_SL100_RR1` (SL opuesto del rango 30m NY Open, target `1:1`, riesgo constante en R).
2. `OR30_SL125_RR1` (SL `25 %` más allá del extremo opuesto del rango 30m, target `1:1`, riesgo constante en R).
3. `OR30_CTRL_OPUESTO` (control pareado opuesto).
