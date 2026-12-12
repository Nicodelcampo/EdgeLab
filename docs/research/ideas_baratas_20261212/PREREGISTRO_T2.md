# Ideas baratas, tanda T2 — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 72 pruebas. Familia nueva `IDEAS_BARATAS_T2`. Etapa EF2 (DESC) y EF3 (REP).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/ideas-baratas-relectura-20261212` (PR 224), después de la tanda 1 (PREREGISTRO.md, 40 pruebas).
Pedido: Nico, 2026-12-12 — «Integralo y seguí iterando. Seguro hay materia prima o fuentes que si relees te sugiere que hacer». Las
decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11).
Definición congelada: `edgelab/generador_prior/ideas_baratas_t2.py` (VERSION `ideas_baratas_t2_20261212`), committeado con este
pre-registro; la lista y las cuentas en `IDEAS_T2.json` y `SHORTLIST_T2.md`.

## Justificación económica
La cartera débil rinde por cantidad de ideas reales por tanda; la tanda 1 dejó 40 celdas y la meta del hilo de la cartera es ~84. La
tanda 1 también mostró que la fricción, no la falta de ideas, es lo que limita: con una sesión casi nada paga el costo, con 5 sesiones
pasan metales, crudo, yen y DAX. Las reglas de reversión de un precio estirado (Nagel 2012; Jegadeesh 1990; Lo y MacKinlay 1990), de
liquidación tras un día de shock (Campbell, Grossman y Wang 1993) y de tendencia corta por flujos lentos (Moskowitz, Ooi y Pedersen 2012;
Lou, Polk y Skouras 2019, para el movimiento nocturno) tienen horizontes de días en la literatura, así que la tenencia de 3 a 10 sesiones
es la escala natural del mecanismo y no sólo un truco de costo. Prior de «regla» (π 0,04): el libro ya mostró que estas condiciones con
una sesión no tienen dirección (F-PROCESO-GENERADOR-V3).

## Regla (fijada en `edgelab/generador_prior/ideas_baratas_t2.py`)
- 7 reglas del catálogo v1 (PR 216) con sentido fijado antes de medir: ESTIRADO_REV (lejos_media), RACHA_REV (racha_3), EXTREMO10_TEND
  (max_10/min_10), SHOCK_REV (expansion_rango), CIERRE_EXTREMO_CONT (cierre_extremo), GAP_CONT (gap_grande) y FUERA_RANGO_CONT
  (abre_fuera_rango). Tenencias 3, 5 y 10 sesiones; una posición por mercado, regla y tenencia, sin superponer.
- Mercados: GC, SI, CL (NT8 M1), USDJPY (Dukascopy), EURJPY, AUDJPY, GBPJPY (copia HF del PR 214), DAX y CAC 40 (Dukascopy; el CAC
  espera que su dataset exista). Las reglas de apertura no van en DAX ni CAC (F-TR-NO-TRANSFIERE-EUROPA-B, GAP_RTH/GAP_CONTINUACION).
- Las cuatro primeras reglas con 5 sesiones ya están en la tanda 1 (lote B) y no se repiten; en el CAC sí van las tres tenencias.
- Puerta de costo antes de medir, igual que la tanda 1 (`presupuesto.evaluar`, bruto achicado, costo canónico o K33 declarado con
  `costos.estimados_permitidos(MOTIVO_K33)`; CAC: 1,5 puntos ida y vuelta declarados). Pasan 72 de 145; el resto no se mide.
- Medición y decisión idénticas a la tanda 1: R neto por operación (R = ATR20), sesiones o ventanas con empalme excluidas (K68), salida
  `cartera_debil_uso.Medida`, sólo meses DESC y REP de `a5_bloque` filtrados dentro de Kaggle; nunca HOLDOUT, EMBARGO ni TERMINAL.
  Decisión por `cartera_debil_uso.armar_cartera` (filtro |ρ| ≤ 0,5) y freno por celda en el forward.

## Cómo podría refutarse
- Si la media de R neto por operación de las 72, ponderada igual, es ≤ 0 en DESC+REP con IC 95 % que excluye +0,02 R.
- Si las tenencias de 10 sesiones no superan a las de 3 en R neto por mes en la media (el supuesto de efecto constante en desvíos del
  horizonte es falso y la ganancia de costo es sólo aparente).
- Si las 72 no le ganan en la media a su placebo de momento (misma regla y tenencia en fechas sorteadas del mismo mercado).

Antecedentes: `python tools/antecedentes.py "tenencia de varios días reversión y tendencia corta oro plata crudo yen DAX CAC"`, «cierre en
extremo del rango reversión día siguiente commodities» y «abre fuera de rango reversión gap metales energía divisas». Resultado:
F-VOLUMEN-REVERSION-DIARIA (reversión de un día tras volumen alto) y F-REELS-20261108 (continuación de gap grande intradía) NO_REPETIR;
F-TR-NO-TRANSFIERE-EUROPA-B NO_REPETIR (ruptura de apertura en Europa: por eso no van aperturas en DAX/CAC); F-DIA-TENDENCIA-CLASES-
NUEVAS-NULAS NO_REPETIR (ubicación del cierre previo como predictor de día de tendencia); plantillas SQX de reversión y TSMOM en S&P
(F-SQX-TSMOM-SP-D1, F-SQX-REVERSION-SP-H4) NO_REPETIR; F-HUIDA-CONTINUACION y F-TURTLES-ORO-VIERNES PISTA_VIVA en oro.
Cambio respecto a falla previa: lo descartado midió reglas de una sesión o intradía (reversión de un día, gap intradía, día de tendencia)
o plantillas en el S&P; acá cada celda es una regla fija con tenencia de 3 a 10 sesiones elegida antes de mirar datos por la puerta de
costo, en metales, crudo, yen y Europa (sin aperturas en índices), con prior de regla y decisión por valor esperado con freno, no por
confirmación. No se reproponen las reglas de F-REELS tal cual: GAP_CONT entra a las 09:30 NY y sostiene días, sin VWAP ni EMA.
Potencia previa: `presupuesto.potencia_lapiz(n_desc, n_rep, bruto_achicado, sd=1, competidoras=3, mde_max=None)` por celda con los meses
con datos de cada mercado (en `IDEAS_T2.json`): β 0,02–0,03; ninguna confirmable → SOLO_VALOR_ESPERADO (MDE-A1).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC y REP, filtro dentro de Kaggle), §3 (fricción canónica, K33 declarado,
K68 empalmes), §4 (valor esperado sin confirmación: cartera débil), §10 (frecuencia por mes), §11 (dos preguntas).
K68: excluye — las ventanas de tenencia con empalme de contrato no se operan; el lector es el de PR 216 con `roll_nt8`.
Diagnóstico de mecanismo: la única perilla es la tenencia (3, 5, 10), fijada antes de medir y contada entera (las 3 compiten); se lee
con `edgelab.research.diagnostico_grilla` por par regla × mercado: operaciones por tenencia, número efectivo de variantes (≈ 1 por par
si ρ entre tenencias es alto) y si la curva por tenencia es suave o un pico aislado.
Frecuencia: ≈ 148 eventos por mes sumando las 72 celdas (0,35 a 4 por celda; las de 10 sesiones ≤ 2,1). No más porque con una sesión
no pagan el costo; se compara en R neto por mes contra la misma regla con la tenencia más corta que pasa la puerta.
Pregunta 1: ¿gana? R neto por operación y por mes de cada celda en DESC y en REP por separado, contra cero; familia IDEAS_BARATAS_T2 de
72 con BH q 0,10 descriptiva (la decisión es la cartera débil, con el forward como meses no usados).
Pregunta 2: ¿de dónde? placebos de dirección (signo invertido) y de momento (misma regla y tenencia en fechas sorteadas del mismo
mercado, misma cantidad y lado), y exposición equivalente (posición pasiva de la misma duración). Reportado por celda; no mata.
