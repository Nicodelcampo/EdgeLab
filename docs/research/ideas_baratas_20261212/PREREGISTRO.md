# Ideas baratas, tanda T1 — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 40 pruebas. Familia nueva `IDEAS_BARATAS_T1`. Etapa EF2 (lectura DESC de lo no mirado) y EF3 (REP de todo).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/ideas-baratas-relectura-20261212`, apilada sobre `claude/cartera-debil-integracion-20261212` (PR 221).
Pedido: Nico, 2026-12-12 — «Integralo y seguí iterando. Seguro hay materia prima o fuentes que si relees te sugiere que hacer». Las
decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11).
Definición congelada: `edgelab/generador_prior/ideas_baratas_t1.py` (VERSION `ideas_baratas_t1_20261212`), committeado con este
pre-registro; la lista y las cuentas en `IDEAS_T1.json` y `SHORTLIST.md`.

## Justificación económica
La cartera débil (PRs 219/221) rinde por cantidad de ideas reales que entran por tanda (≈ 0,18 R/mes por idea real) y las ideas falsas
cuestan poco por el freno por celda. Entonces conviene una tanda grande de ideas baratas, cada una con un mecanismo económico nombrado y
con fuente, y de familias poco correlacionadas. Las 40 celdas salen de seis mecanismos con prima publicada (lote A: flujo del fixing de
Tokio en días gotobi, prima de anuncios en temporada de resultados, pre-feriado, venta del rolo de los fondos índice de materias primas,
provisión de liquidez al cierre tras sesión vendedora [IBS], prima de liquidez con VIX alto, tendencia semanal diversificada) y de
cuatro reglas de 5 sesiones con antecedente académico de reversión y tendencia corta (lote B, prior de «regla»: π 0,04). Ninguna tiene
potencia para confirmarse con la REP disponible (β 0,07–0,27, MDE80 > 0,1 desvíos), así que la decisión es por valor esperado en la
cartera débil, no por confirmación.

## Regla (fijada en `edgelab/generador_prior/ideas_baratas_t1.py`)
- Cada celda: una regla fija (texto en `Idea.regla`), un mercado, una tenencia (1 sesión, 5 sesiones o 1 semana), sin perillas elegidas
  con datos. Umbrales tomados de la fuente o del catálogo v1 de condiciones (PR 216).
- Puerta de costo antes de medir: `presupuesto.evaluar` con bruto achicado (McLean-Pontiff, `bruto_esperado`) y costo canónico de
  `costos.py`; para lo que no tiene costo canónico se usan los spreads estimados de K33 dentro de `costos.estimados_permitidos(motivo)`
  (motivo `MOTIVO_K33` en el módulo: SI, HG, CL, NG, ZN, ZB, EMD, cruces del yen y DAX de Dukascopy). Pasan 40 de 77; las 37 que no
  pasan quedan declaradas y no se miden.
- Medición por celda: R neto por operación (R = ATR20 diario del mercado), fricción restada, sesiones con empalme de contrato excluidas
  (K68, `edgelab.metasimu.roll_nt8`). Salida por operación: (celda, día AAAAMMDD, x, fric) = `cartera_debil_uso.Medida`.
- Meses: sólo DESC y REP de `edgelab/holdout.py::a5_bloque`. Nunca HOLDOUT, EMBARGO ni TERMINAL (≥ 2026-10-01). El filtro por tramos se
  hace dentro de Kaggle con pyarrow antes de cargar en pandas (patrón de `tools/kaggle_catalogo_condiciones_20261212.py`, PR 216); a la
  nube de Duet sólo baja la tabla de operaciones DESC/REP. Las celdas marcadas `desc_ya_mirado` (GOTOBI__USDJPY, PRE_FERIADO__ES_RTY)
  se leen sólo en REP.
- Decisión: `cartera_debil_uso.elegibles` (todo salvo COSTO_ALTO con el costo medido) → `armar_cartera` con π de `presupuesto.prior`;
  sale a `CARTERA_DEBIL.json` del forward y el freno por celda decide en vivo.

## Cómo podría refutarse
- La tanda no sirve si en DESC+REP la media de R neto por operación de las 40 celdas, ponderada igual, es ≤ 0 con IC 95 % que excluye
  +0,02 R: el costo se come lo que hay y el volumen no compensa.
- Gotobi se cae si en REP su R neto por operación es ≤ 0 (≈ 45 meses REP de USDJPY desde 2003, ≈ 160–180 operaciones).
- El lote B se cae si sus 20 celdas no le ganan a sus placebos de momento (misma regla a fechas sorteadas con igual cantidad) en la media.
- La idea de «volumen barato» se cae si ninguna celda entra a la cartera (todas con E[μ | datos] ≤ 0).

Antecedentes: `python tools/antecedentes.py` con «gotobi yen fixing Tokio», «hora FX intradía Breedon Ranaldo», «temporada de resultados
earnings», «EIA crudo inventarios», «almacenamiento gas natural», «VIX alto gamma», «ruptura semanal tendencia multiactivo», «gap fade»,
«cierre extremo continuación», «NR7 compresión», «cobre China», «opex vencimiento», «pre feriado». Resultado: F15 gotobi APROBADA_V4 sin
REP (se lee); Breedon-Ranaldo, opex/60-40/eVRP, NR7/calendario como predictor, genéricas de sesión v3, gaps de índices, EIA y gas ya
medidos (no entran); pre-feriado PISTA (sólo REP); temporada de resultados, rolo GSCI/BCOM e IBS en DAX sin antecedente.
Cambio respecto a falla previa: F-PROCESO-GENERADOR-V3 y F-MULTIACTIVO-MECANISMOS midieron reglas genéricas de una sesión, sin
dirección y elegidas en grilla; acá cada celda es una sola regla fija con mecanismo nombrado, tenencia de 5 sesiones elegida por la
puerta de costo antes de mirar datos, prior de regla (π 0,04) y decisión por valor esperado con freno, no por confirmación. Gotobi no es
Breedon-Ranaldo (F-FX-MACRO-FIX-20Y): es el fixing de Tokio en días 5/10 con la regla congelada de la fábrica y fricción corregida.
Potencia previa: `presupuesto.potencia_lapiz(n_desc, n_rep, bruto_achicado, sd=1, competidoras=1, mde_max=None)` por celda (en
`IDEAS_T1.json`): β 0,07–0,27; MDE80 > 0,1 desvíos en las 40 → SOLO_VALOR_ESPERADO (MDE-A1): no se pide confirmación, sólo que no sea
COSTO_ALTO con el costo medido.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC y REP, filtro dentro de Kaggle), §3 (fricción canónica, K33 declarado,
K68 empalmes), §4 (decisión por valor esperado sin confirmación: cartera débil), §10 (frecuencia por mes), §11 (dos preguntas).
K68: excluye — las sesiones (o ventanas de 5 sesiones) con empalme de contrato no se operan; el lector es el de PR 216 con `roll_nt8`.
Diagnóstico de mecanismo: no aplica — no hay grilla; cada celda es una regla con umbrales de la fuente o del catálogo v1. Lo que podría
mover el resultado es el costo estimado (K33) y la tenencia; las dos se fijaron antes de medir y se reportan por celda.
Frecuencia: ≈ 85 eventos por mes sumando las 40 celdas (de 0,35 a 4/mes por celda). No más porque las mismas reglas con tenencia de una
sesión no pagan el costo (ver SHORTLIST). Se compara en R neto por mes contra la misma regla con tenencia de 1 sesión (descriptivo).
Pregunta 1: ¿gana? R neto por operación y por mes de cada celda en DESC (lo no mirado) y en REP por separado, contra cero; familia
IDEAS_BARATAS_T1 de 40 con BH q 0,10 descriptiva (la decisión es la cartera débil, que usa DESC+REP y el forward como meses no usados).
Pregunta 2: ¿de dónde? placebos de dirección (signo invertido) y de momento (misma regla en fechas sorteadas del mismo mercado, misma
cantidad y lado), y exposición equivalente (largo o corto pasivo de la misma duración). Reportado por celda; no mata, describe.
