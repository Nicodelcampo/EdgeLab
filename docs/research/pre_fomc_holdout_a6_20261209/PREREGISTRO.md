# PRE_FOMC_HOLDOUT_A6: lectura informativa del HOLDOUT A5 de la deriva pre-FOMC (núcleo ES/NQ/YM) (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF4 (datos no usados: HOLDOUT A5 de `PRE_FOMC_LIMPIO_20Y`, 41 comunicados en 57 meses 2008–2026-09; TERMINAL sin
leer). Familia `PRE_FOMC_LIMPIO_20Y` (primera lectura; nunca abierta: `HOLDOUT_VENTANAS.jsonl`). Familia de la prueba en el contador:
`PRE_FOMC_HOLDOUT_A6` (padre `PRE_FOMC_LIMPIO_20Y`). **Pruebas: 1.**
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/pre_fomc_holdout_a6.py` (`potencia` ya corrida sólo sobre DESC+REP: `POTENCIA.json`; `leer` registra la apertura y
recién después calcula).
Autorización: HOLDOUT-A6 §A6-2 (lectura informativa sin potencia, firmada por Nico el 2026-12-09); pedido de Nico del 2026-12-09
(«evitando tener que ir a forward»), ítem 3 de `inventario_frecuencia_20261209/INVENTARIO.md`. Se lee sola, no combinada con
`FAM_EVENTOS_FOMC_DRIFT`: esa familia no tiene candidata en el libro y su runner no está revisado por K71. Queda sin abrir.
Cambio respecto a falla previa: primera lectura de datos no usados; lector con el roll ajustado (K68). Chequeo sólo de fechas: de los 165
comunicados, sólo uno (2012-09-13, en HOLDOUT) tiene un empalme de NT8 dentro de la tenencia. DESC+REP reproduce el original sin ajuste
(0,387) y da 0,397 con ajuste (el roll también entraba al vol20 del tamaño).

## Regla congelada
La del núcleo de `tools/pre_fomc_limpio_20261127.py`, sin cambios:
- Calendario de comunicados programados limpio (`build_clean_fomc_calendar`, sin reuniones de emergencia).
- Compra ES, NQ y YM al cierre de la vela 14:00 ET del día hábil previo al comunicado. Sale 5 minutos antes del comunicado (13:55 ET; 14:10
  antes de 2013; 12:25 los días con conferencia a las 12:30).
- Peso clip(0,10 / vol20, 0,25, 2); costo Mini canónico.
- Promedio de los 3 índices por evento; 0 los días sin evento; suma mensual.

El runner nuevo reutiliza `build_clean_fomc_calendar` y `_extract_cme_snaps` y sólo envuelve el lector M1 con
`roll_nt8.ajustar(…, "razon")`.

## Qué se lee
Pregunta 1: Sharpe anual de la serie mensual del núcleo en los 57 meses HOLDOUT A5 (no usados para elegir: `no_usados_para_elegir=True`),
contra cero, α 0,05 una cola, prueba única. Se publican el IC 90 %, el MDE, los meses y años positivos y el retorno por año.
Pregunta 2: no aplica en esta lectura. La deriva pre-FOMC es una prima de evento por exposición comprada; el placebo de días sin FOMC ya
se midió en DESC+REP (exceso +6,7 pb por evento, t 1,29). Por LECTURA-A1 no la mata.

## Potencia (POTENCIA.json, antes de leer)
Potencia previa: DESC+REP con el roll ajustado da Sharpe 0,397 (t 1,48, 168 meses, 102 eventos). Con 57 meses HOLDOUT el error estándar
del Sharpe es 0,46: potencia 0,22 con el efecto completo y 0,11 con la mitad; MDE al 80 % 1,14. Es una lectura **informativa (A6-2)**.

## Cómo se usa (decidido antes)
- Entra al libro de evidencia como `holdout` de la candidata `PRE_FOMC` (57 meses, h 0) y se regenera la posterior.
  - Sale el pendiente «HOLDOUT A5 (41 eventos)».
  - El tamaño en las vías A y D sigue a la posterior.
- La apertura de `PRE_FOMC_LIMPIO_20Y` se gasta. Sólo se relee por un error de integridad registrado (A6-1).

Antecedentes: «FOMC / deriva pre-anuncio» — `pre_fomc_limpio_20261127/RESULTADO.md` (DR 0,387, t 1,45; post-publicación 2015+ 0,23;
2022+ 0,93); `fabrica_primas_prop_v3_20261206` (FAM_EVENTOS_FOMC_DRIFT 0,45 en DESC); Lucca y Moench (2015).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §2 (A5), §3 (K68 roll NT8: corregido en el lector antes de leer; K34 costos
canónicos; K58 hora de Nueva York), §4, §11 (dos preguntas, K70).
Diagnóstico de mecanismo: no aplica — sin grilla. Calendario ex ante y salida fija antes del comunicado, sin perillas libres.
Frecuencia: 8 eventos por año (≈ 0,7 por mes). Es una prima de evento, no compite por frecuencia. Su papel es una pata descorrelacionada en
las vías A y D, comparada por retorno por mes y años positivos.

## Justificación económica
Antes del comunicado del FOMC los inversores con aversión a la incertidumbre reducen riesgo y exigen una prima. Esa prima se cobra en las
horas previas, cuando la incertidumbre se resuelve a favor de quien mantuvo la posición (Lucca y Moench 2015). Se mide después de su
publicación: la prima pudo achicarse por arbitraje.

## Cómo podría refutarse
Sharpe ≤ 0 en los 57 meses HOLDOUT. Junto con el 0,23 post-publicación, la posterior caería a ≈ 0 y PRE_FOMC saldría de las vías A y D.
