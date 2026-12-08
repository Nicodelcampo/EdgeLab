# Pre-registro — U1-CRUZADO trasladado a US500 → ES y USA30 → YM (TERMINAL sellado, e-proceso)

Estado: VIGENTE — pre-registro escrito y committeado antes de cualquier corrida de esta regla sobre estos pares. Decisión de correrlo:
`docs/DECISIONES_20261208.md` (Nico delegó «Decidí todo» y pidió decidir con razonamiento qué re-correr).

North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Etapa EF5 (confirmación de un mecanismo
trasladado, regla congelada, sobre datos del TERMINAL sellado).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0 (estado, factores, linajes), §1 (antes de diseñar), §2 (datos, holdout sellado A4,
ventanas consumidas), §3 (medición en R, unidades y escala K35–K39), §5 (conteo global K32, potencia K27).
Antecedentes: «U1-CRUZADO traslado sensor CFD US500 ES USA30 YM» — familias parecidas: CARTERA_20261116, U1_ZONAS_GRILLA_YM,
CORREDOR_VOL_GAPS_CFD_ES; NO_REPETIR: F-REELS-20261116-NO, F-PREAPERTURA-INTENTO0, F-AUDITORIA-UNIDADES-Y-VIEJAS,
F-ESCALONADAS-M1-SIN-SENAL; código: `edgelab/research/u1_cruzado_traslado.py` (reutiliza `u1_cruzado`, `u1_cruzado_papel`, `u1_indaga`,
`u1_oro.escala_por_mes`). Antecedentes propios de U1: `MEDIR_EN_R_20261102.md` (U1-ES-GRILLA −0,06 / −0,12 R y U1-YM-GRILLA +0,01 /
−0,10 R operadas EN EL PROPIO CFD; U1-CRUZADO −0,06 / +0,015 R en desarrollo y réplica), `F-U1-CRUZADO-HOLDOUT-20261206` (terminal NQ:
79 ops, +0,089 R/op, p 0,02).
Potencia previa: u1c_terminal_ops.csv (las 79 operaciones de U1-CRUZADO en el terminal, como efecto de referencia): 38,2 ops/mes, R/op
+0,089, sd 0,50, n para decidir 198, 5,2 meses → OK | lectura de N 150 con la mitad del efecto: potencia 0,287 (NO se abre como lectura
fija). Por eso la decisión es un e-proceso secuencial (válido mirando en cualquier momento) y no una lectura a N fijo.
Diagnóstico de mecanismo: no aplica — regla congelada sin grilla ni perillas; la única transformación es la escala de precio, fijada
antes y de forma causal (rango M1 del mes anterior del sensor / 6,25).
Cambio respecto a falla previa: las fallas U1-ES-GRILLA / U1-YM-GRILLA eran celdas ELEGIDAS en grilla y operadas en el propio CFD (spread
de CFD). Acá no se elige nada: es la regla de U1-CRUZADO tal cual, con señal en el CFD y ejecución en el FUTURO, que es exactamente el
rasgo que distingue a U1-CRUZADO de las variantes que fallaron. Los factores NO_REPETIR listados por `antecedentes.py` son de otras
familias (reels, preapertura, unidades, escalonadas) y no aplican al mecanismo.

## Hipótesis y mecanismo

- **Justificación económica:** el CFD de Dukascopy refleja flujo minorista y arma zonas de desequilibrio (LUX-IMB) que el futuro todavía
  no ajustó. Cuando el precio vuelve al 75 % de un área con N ≥ 3 zonas y A/H ≥ 8, el futuro tiende a completar el regreso al borde lejano.
  Si el mecanismo es del par CFD-futuro y no del Nasdaq, debería aparecer en S&P y Dow.
- **Cómo podría refutarse:** e-proceso con evidencia a favor del nulo (futilidad), o R medio ≤ 0 en el par al llegar al N de decisión
  (198 operaciones por par). Si los dos pares fallan, también pierde credibilidad el resultado terminal de U1-CRUZADO en NQ (que pudo ser
  suerte: 1 de ≈ 30 selecciones del método dio positiva).

## Regla (congelada)

- Señal: `u1_cruzado_traslado.senales` = `u1_indaga.disparos` con la celda de U1-CRUZADO (N ≥ 3, x = 0,25 → regreso al 75 %, A/H ≥ 8).
  W = 40 y G = 1 pts de USATECH, multiplicados por (rango M1 mediano del mes anterior del sensor) / 6,25. Octubre de 2026 usa el rango de
  septiembre medido en desarrollo (`u1_oro.RANGO_M1_202609`: US500 1,25 → factor 0,20; USA30 9,01 → 1,44). Zonas por mes.
- Ejecución: `u1_cruzado.operar` con la base trasladada al futuro, E1A/T3/S3, tope 3× la distancia al objetivo, fricción canónica de ES
  y YM (`edgelab/costos.py`).
- Pares: **P1** `DK:USA500IDXUSD` → `ES`; **P2** `DK:USA30IDXUSD` → `YM`.

## Datos y ventana

- Dataset sellado `nicolasbuttaro/edgelab-holdout-sellado`, sesiones desde la del 2026-10-01 hasta el último día sellado; sin desarrollo.
- Ventanas del TERMINAL ya leídas sobre ES/YM por otras familias U1 (U1_ES_GRILLA, U1_ZONAS_ES, U1_YM_GRILLA; CFD operado en el CFD o
  zonas sobre el futuro). Esas lecturas no eligieron nada de esta regla: los parámetros vienen congelados de U1-CRUZADO (2026-11-02).
  Esta es una familia nueva (`U1_CRUZADO_TRASLADO_ES`, `U1_CRUZADO_TRASLADO_YM`) con linaje U1-CRUZADO.

## Pruebas (k = 2, BH q 0,10 dentro de la familia del traslado)

1. **P1 ES:** R medio neto > 0, unilateral (bootstrap por sesión y sign-flip de sesiones).
2. **P2 YM:** ídem.

- **Decisión principal:** e-proceso `MonitorCandidato` por par sobre R por operación (cotas en R de la regla: pérdida máxima −1 R por el
  stop, ganancia máxima por el tope 3× → +3 R; cotas [−1,2; +3,2] por fricción y deslizamiento de stop). Confirma con e ≥ 20 (α 0,05
  dividido en 2 pares); futilidad: R acumulado ≤ 0 al llegar a 198 operaciones del par.
- **Esta primera lectura** (hasta el último día sellado) es intermedia: se reportan R medio, p, e y la curva. No decide salvo que el
  e-proceso cruce.
- **Diagnóstico declarado (no es prueba, no entra a BH):** la misma regla escalada sobre USATECH → NQ en el mismo terminal, para medir
  cuánto cambia U1-CRUZADO por la escala y la partición por mes (sus datos ya se leyeron con la regla original).

## Qué NO se hace

- No se ajusta la escala, la celda ni la ejecución después de ver resultados. Ningún par malo se reemplaza por otro.
- No se abre ningún HOLDOUT A5 (U1-CRUZADO no tiene datos de ticks de CFD antes de 2023; A5 no aplica).
- No se toca el tamaño de U1-CRUZADO por este resultado sin una decisión de Nico.
