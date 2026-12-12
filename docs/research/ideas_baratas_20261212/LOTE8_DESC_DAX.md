# Lote 8 de la ronda 2: lectura DESC de las celdas DAX de ideas baratas T1 (Dukascopy, 2026-12-12)

Estado: PLAN DE CORRIDA, escrito y commiteado antes de correr. No agrega pruebas: las 5 celdas ya están contadas en `IDEAS_BARATAS_T1`
(40), cuyo pre-registro (`PREREGISTRO.md`, PR 224) fija las reglas, la puerta de costo y la decisión. Etapa EF2 (DESC de lo no mirado).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Rama `claude/generador-ronda2-20261211` (PR 211).

## Qué mide y qué no

- Celdas: `IBS__DAX` (lote A) y `ESTIRADO_REV__DAX`, `RACHA_REV__DAX`, `EXTREMO10_TEND__DAX`, `SHOCK_REV__DAX` (lote B, 5 sesiones).
  Son las únicas celdas de T1 sobre el DAX; ninguna se miró antes (el lote 6 sólo tenía futuros NT8).
- Datos: `nicolasbuttaro/edgelab-dukascopy-deuidxeur`, archivo `DEUIDXEUR_m1.parquet` (M1 bid/ask de Dukascopy, 2016 → 2026-09). Los
  archivos de ticks del mismo dataset no se leen.
- Sólo meses DESC de A5 hasta el 2026-09-30: los mismos tramos que el lote 6, filtrados en pyarrow por la marca de tiempo antes de pasar
  a pandas, con `assert` por sesión (fecha de Berlín en DESC y anterior al 2026-10-01).
- REP no se lee. La REP de la familia `IDEAS_BARATAS_T1` se leyó una vez en el lote 7 (celdas NT8); abrir ahora la REP del DAX después de
  ver su DESC sería una segunda lectura de REP de la misma familia. La confirmación de estas celdas es el forward.
- Script: `tools/kaggle_ideas_baratas_dax_desc_20261212.py`. Usa el cuerpo del lote 6 sin cambios (reglas, placebos, lectura por celda,
  semilla 20261212); sólo agrega el lector de Dukascopy y la sesión de Xetra. Test: `tests/research/test_kaggle_ideas_baratas_dax.py`.

## Cómo se implementa cada regla en el DAX (fijado antes de correr)

- Sesión: la de Xetra, 09:00 a 17:30 de Europe/Berlin (con el horario de verano), velas M1 que abren de 09:00 a 17:29. Precio: el medio
  entre bid y ask. Una sesión vale si tiene 400 velas o más de 510, la primera a las 09:05 o antes y la última a las 17:25 o después; las
  demás (feriados de Xetra, huecos del proveedor) no son sesiones. o es la apertura de las 09:00, c el cierre de las 17:30, h y l los
  extremos de la sesión. Sesiones contiguas: hasta 5 días corridos entre una y otra, como en el catálogo v1.
- K68: no aplica — el CFD de Dukascopy es continuo, sin contratos ni empalmes; ninguna ventana se excluye por empalme.
- ATR20 y condiciones del catálogo v1 (`lejos_media`, `racha_3`, `max_10`/`min_10`, `expansion_rango`) sobre esas sesiones, sin cambios.
- Lote B: entra a la apertura de Xetra (09:00) de la sesión d y sale al cierre de Xetra (17:30) de d+4, con el lado conocido al cierre de
  d-1; una posición por celda, sin superponer. Es el texto de la regla en `IDEAS_T1.json` («sale … 17:30 CET en DAX»).
- IBS: compra al precio de las 17:25 (cierre de la vela de 17:24) si el IBS de 09:00 a 17:25 es menor que 0,10; vende a las 17:25 del
  primer día con IBS mayor que 0,5; tope de 10 sesiones, el mismo que en los índices de EE. UU. del lote 6.
- Costo: 1,5 puntos ida y vuelta, el declarado en el pre-registro de T1 (`ideas_baratas_t1.SPOT_FRIC`, K33). Escenario adverso: 3 puntos,
  el doble, declarado acá. El spread medido (ask − bid) en las velas donde se opera se publica como descripción; si su mediana supera
  1,5 puntos, la celda se lee con la columna adversa y se dice.

## Regla de decisión (la del pre-registro, sin cambios)

- Cartera débil provisional con las medidas de DESC (`cartera_debil_uso.armar_cartera`, π de `presupuesto.prior`). Una celda DAX que
  opere entra al congelado conjunto del forward como celda de lectura sólo DESC, con su lector del forward (hoy no hay fuente de
  Dukascopy en el forward: sin ese lector no entra).
- `IBS__DAX` es la transferencia sin tocar de la regla de NQ (F-ATH-IBS-NQ-REPLICA) a Europa: cuenta como pata dependiente de la familia
  de IBS en índices y de Carril 2, no como evidencia nueva.
- Las 4 celdas del lote B entran con el mismo prior de regla (π 0,04). El lote 7 ya refutó el lote B contra su placebo de momento en
  las celdas NT8 (−0,038 R por operación); estas 4 no lo rescatan ni lo amplían: se publican con su placebo.

Justificación económica: IBS, provisión de liquidez al cierre tras una sesión vendedora (Connors; replicada en NQ y transferida a ES,
YM, RTY y EMD en el lote 7); lote B, reversión y tendencia corta de 5 sesiones (Nagel 2012; Jegadeesh 1990), las de `PREREGISTRO.md`.
Cómo podría refutarse: `IBS__DAX` no entra si su R neto por operación en DESC es ≤ 0 (la media a posteriori no pasa de cero con π 0,107);
el lote B DAX no aporta si su neto menos el placebo de momento es ≤ 0 en la media de las 4. Si las 5 quedan fuera de la cartera, el DAX
no suma ninguna pata nueva.
Antecedentes: `python tools/antecedentes.py "IBS DAX cierre Xetra reversion Europa"` — F-TR-NO-TRANSFIERE-EUROPA-B (T y R no transfieren
a índices europeos: por eso no va ninguna regla de apertura), F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO-B (Carril 2 transfiere fuera de EE. UU.
pero decae después de 2009), F-IBS-INDICES-TRANSFIERE-DESC y F-IBS-INDICES-TRANSFIERE-REP (IBS en ES, YM, RTY, EMD),
F-MOTOR-ESTADOS-EXTREMO-EXPANSION-REFUTADA (no filtrar IBS por expansión: no se filtra).
Potencia previa: la de `IDEAS_T1.json` (`presupuesto.potencia_lapiz`): β 0,169 en IBS y 0,067–0,089 en el lote B, con n de DESC
planeado de 51 a 584 por celda. Sin potencia de confirmación (MDE-A1: SOLO_VALOR_ESPERADO); decide el valor esperado en la cartera débil.
Diagnóstico de mecanismo: no aplica — no hay grilla; cada celda es una regla fija con tenencia fija. La sesión de Xetra, el costo y el
tope de IBS se fijaron arriba antes de correr; además se publica la tenencia de 1 sesión de las reglas del lote B (descriptiva).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle), §3 (costo declarado K33 y adverso), §4
(decisión por valor esperado sin confirmación), §10 (frecuencia por mes), §11 (dos preguntas).
Frecuencia: la planeada en T1, 3 por mes en IBS y entre 0,35 y 4 por mes en el lote B; ≈ 13 por mes sumando las 5 celdas.
Lectura en dos preguntas: ver `RESULTADO_LOTE8_DESC_DAX.md` (IBS gana en el DAX en DESC, +0,216 R/op, t 2,60; las otras 4 no; neto menos placebo −0,043 R por operación).
